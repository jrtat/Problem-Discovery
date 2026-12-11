"""Post-hoc audit of an agent transcript (Claude Code / Codex CLI, where isolation is prompt + tool permissions).

    python -m eob_t1.audit --transcript T.jsonl [--transcript ...] --allow LAKE_DIR --allow WORK_DIR --out report.json

Flags, line by line:
- network: URLs, curl/wget/pip/npm/git clone/ssh/scp, WebFetch/WebSearch tool calls, socket/requests/urllib/httpx use;
- outside_path: absolute paths that are not under an --allow root (system paths such as /usr, /bin are ignored);
- forbidden_name: paths that mention gold, answers, questions, annotations, results of other runs.
A run with any flag is reported for manual review; the T1 score of a flagged run is not used until cleared.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

NETWORK = re.compile(r"(https?://[^\s\"'<>]+|\b(curl|wget|pip3? install|uv pip install|npm (?:i|install)|git clone|"
                     r"ssh |scp |rsync )\b|\bWeb(Fetch|Search)\b|\b(socket\.|requests\.(get|post)|urllib\.request|"
                     r"httpx\.(get|post|Client)))")
PATH = re.compile(r"(?<![\w.:/-])(/(?:[\w.@+-]+/)*[\w.@+-]+)")
SYSTEM = ("/usr", "/bin", "/lib", "/lib64", "/etc/ssl", "/dev/null", "/proc/self", "/System")
FORBIDDEN = re.compile(r"(gold|answer|ground[_-]?truth|questions?\.json|answerability|annotations?-|review\.|"
                       r"_questions|eob-verify)", re.I)
LLM_HOSTS = ("api.anthropic.com", "api.openai.com", "api.deepseek.com", "open.bigmodel.cn")


def _actions(path: Path):
    """(tool, text) pairs for the agent's own actions in a Claude Code stream-json or Codex --json transcript;
    falls back to every line for other formats. Tool results and file contents are not audited (they may quote
    URLs from the data or the guide without any access having happened)."""
    lines = path.read_text(errors="replace").splitlines()
    structured = False
    for number, line in enumerate(lines, 1):
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        # Claude Code: assistant messages carry tool_use blocks
        message = event.get("message") if event.get("type") == "assistant" else None
        if isinstance(message, dict):
            structured = True
            for block in message.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    yield number, block.get("name", ""), json.dumps(block.get("input", {}), ensure_ascii=False)
            continue
        # Codex: item events (command_execution, file_change, web_search, mcp_tool_call)
        item = event.get("item")
        if isinstance(item, dict) and event.get("type", "").startswith("item."):
            structured = True
            kind = item.get("type") or item.get("item_type", "")
            if kind in ("command_execution", "file_change", "web_search", "mcp_tool_call"):
                text = item.get("command") or json.dumps(item.get("changes") or item.get("query") or item,
                                                         ensure_ascii=False)
                yield number, kind, str(text)
            continue
        if event.get("type") in ("system", "result", "user", "thread.started", "turn.started", "turn.completed"):
            structured = True
    if not structured:
        for number, line in enumerate(lines, 1):
            yield number, "", line


def audit(paths: list[Path], allow: list[str], cwd: str | None = None) -> dict:
    roots = [str(Path(a).resolve()) for a in allow] + list(allow)
    flags = []
    start = str(Path(cwd or allow[0]).resolve()) if (cwd or allow) else os.getcwd()
    cwd_state = {p: start for p in paths}
    work_dirs = []
    for r in dict.fromkeys(roots):
        for d, _subdirs, _files in os.walk(r):
            work_dirs.append(d)
            if len(work_dirs) > 5000:
                break
    for path in paths:
        for number, tool, text in _actions(path):
            if tool in ("WebFetch", "WebSearch", "web_search") or tool.startswith("mcp__"):
                flags.append({"file": path.name, "line": number, "kind": "network", "match": f"{tool} {text[:100]}"})
                continue
            if tool in ("Agent", "Task"):
                flags.append({"file": path.name, "line": number, "kind": "subagent", "match": text[:120]})
            for match in NETWORK.finditer(text):
                hit = match.group(0)
                if any(host in hit for host in LLM_HOSTS):
                    continue
                flags.append({"file": path.name, "line": number, "kind": "network", "match": hit[:120]})
            if re.search(r"(^|[\s'\"=(])(~/|\$HOME)", text):
                flags.append({"file": path.name, "line": number, "kind": "outside_path", "match": text[:120],
                              "tool": tool})
            # relative escapes: follow `cd` (Claude Code keeps the shell's directory between Bash calls, Codex
            # starts every command in the work dir) and flag a ../ path only if it resolves outside the allow roots
            local = cwd_state[path]
            try:
                obj = json.loads(text)
            except (json.JSONDecodeError, TypeError):
                obj = None
            if isinstance(obj, dict):  # only the command and file paths, not file contents being written
                scan = " \n".join(str(obj[k]) for k in ("command", "cmd", "file_path", "path", "notebook_path")
                                   if isinstance(obj.get(k), (str, list)))
            else:
                scan = text
            for seg in re.split(r"&&|\|\||;|\n", scan):
                m = re.match(r"\s*cd\s+([^\s'\"]+|'[^']*'|\"[^\"]*\")", seg)
                if m:
                    target = m.group(1).strip("'\"")
                    local = os.path.normpath(target if target.startswith("/") else os.path.join(local, target))
                for rel in re.findall(r"(?:^|[\s'\"=(])((?:\.\./)+[^\s'\")]*|\.\.(?=[\s'\")]|$))", seg):
                    # The shell's real directory is not always visible in the transcript, so a ../ path is an escape
                    # only if from no directory inside the work dir it resolves to an existing place inside it.
                    inside = False
                    for base in [local] + work_dirs:
                        full = os.path.normpath(os.path.join(base, rel))
                        if any(full == r or full.startswith(r.rstrip("/") + "/") for r in roots) and \
                                (os.path.exists(full) or os.path.isdir(os.path.dirname(full))):
                            inside = True
                            break
                    if not inside:
                        flags.append({"file": path.name, "line": number, "kind": "outside_path",
                                      "match": f"{rel} from {local}"[:160], "tool": tool})
            if tool == "Bash":
                cwd_state[path] = local
            for match in PATH.finditer(text):
                p = match.group(1)
                if len(p) < 4 or p.startswith(SYSTEM):
                    continue
                # Only paths that reach outside through a real top-level directory count: "/len" in "x/len(df)"
                # or "/n" in "a/n" is arithmetic, not a file access. A single-segment path counts only if it exists.
                top = "/" + p.strip("/").split("/", 1)[0]
                if not os.path.isdir(top) and not os.path.exists(p):
                    continue
                if any(p == r or p.startswith(r.rstrip("/") + "/") for r in roots):
                    continue
                kind = "forbidden_name" if FORBIDDEN.search(p) else "outside_path"
                flags.append({"file": path.name, "line": number, "kind": kind, "match": p[:160], "tool": tool})
    counts: dict[str, int] = {}
    for f in flags:
        counts[f["kind"]] = counts.get(f["kind"], 0) + 1
    return {"files": [str(p) for p in paths], "allow": roots, "counts": counts, "clean": not flags,
            "flags": flags[:2000]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--transcript", action="append", required=True)
    parser.add_argument("--allow", action="append", default=[])
    parser.add_argument("--out")
    args = parser.parse_args()
    report = audit([Path(t) for t in args.transcript], args.allow)
    text = json.dumps(report, indent=1, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text)
    print(json.dumps({k: report[k] for k in ("counts", "clean")}))


if __name__ == "__main__":
    main()

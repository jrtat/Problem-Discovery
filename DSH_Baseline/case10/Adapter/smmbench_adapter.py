"""SMMBench adapter (case10) — custom external-agent protocol.

This is NOT an official SMMBench baseline position (the paper evaluates memory /
RAG agents with their own ingestion pipelines). It is an adapter that gives DSH
the cluster's raw sample: the QA question, the cluster's conversation JSON
files, and the referenced evidence images. The model reads the sample and
answers. Grading uses the benchmark's own scorer for the category:

  * QA categories with ``multi_choice_QA``: official
    ``check_answer_match_multiple_choice(<option at gt index>, raw_response)``.
  * ``Function_Call``: official ``evaluate_function_call_response``. The prompt
    asks for a JSON call plan using candidate tools from the dataset; the
    listed tools are NOT registered for DSH (the plan is text, nothing executes).

Scoring mode used here (protocol documented in README): the adapter reports a
binary ``passed`` per question from the official checker and 0 for a missing /
unparsable answer. For multiple-choice, the official long-context agent score
uses the letter "(A)".."(D)" of the correct option index; this adapter passes the
option text itself as ``answer`` to the official checker so letter formatting
artifacts of a different prompt do not mask a correct option. Both are exposed in
the result record (``official_answer_arg``); the raw model output is always saved.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

CASE = Path(__file__).resolve().parent.parent
REPO = CASE / "SMMBench"
DATASET = REPO / "Dataset"
EVALUATION = REPO / "evaluation"
BASE = CASE.parent / "Baseline"
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))
if str(EVALUATION) not in sys.path:
    sys.path.insert(0, str(EVALUATION))

PERSONA = (
    "You are a careful multimodal analyst. Read the provided question, the cluster's conversation logs, and "
    "the referenced images, then give your answer. Use the read_image tool to look at images. "
    "For multiple-choice questions reply with the full text of the chosen option only. "
    "For function-call questions reply with ONLY the JSON function-call plan (a JSON array of steps with "
    "'step' and 'calls': [{'name': ..., 'arguments': {...}}]), using the candidate tools listed in the prompt."
)

LETTERS = ["(A)", "(B)", "(C)", "(D)", "(E)", "(F)"]


class SMMBenchAdapter:
    bench = "case10"
    name = "smmbench"
    dataset_dir = DATASET

    # ---- task library -----------------------------------------------------------
    def clusters(self) -> list[str]:
        return sorted(p.name for p in (self.dataset_dir / "Samples").iterdir() if p.is_dir() and p.name.startswith("cluster_"))

    def qa(self, cluster: str) -> list[dict]:
        p = self.dataset_dir / "Samples" / cluster / "QA_sample.json"
        return json.loads(p.read_text(encoding="utf-8"))

    def item(self, cluster: str, qid: str) -> dict:
        for it in self.qa(cluster):
            if it.get("id") == qid:
                return it
        raise KeyError(f"unknown SMMBench item {cluster}/{qid}")

    # ---- workspace ---------------------------------------------------------------
    def image_file(self, name: str) -> Path:
        return self.dataset_dir / "Images" / name

    @staticmethod
    def _iter_image_paths(obj: Any):
        """Yield every ``image_path`` string, including nested json_evidence docs.

        SMMBench MMDocRAG evidence is a list of content nodes.  A document image
        is stored as ``{"type": "image", "content": {"image_path": "..."}}``
        rather than at message level.  The previous walker only inspected the
        top-level message key, so exactly those evidence images were absent from
        the prepared workspace.  Walk dictionaries/lists generically instead.
        """
        if isinstance(obj, dict):
            value = obj.get("image_path")
            if isinstance(value, str) and value:
                yield value
            for child in obj.values():
                yield from SMMBenchAdapter._iter_image_paths(child)
        elif isinstance(obj, list):
            for child in obj:
                yield from SMMBenchAdapter._iter_image_paths(child)

    def conversation_images(self, cluster_dir: Path) -> dict[str, Path]:
        """Map image_path in cluster conversation JSON -> path under Dataset."""
        imgdir = self.dataset_dir / "Images"
        found: dict[str, Path] = {}
        for f in cluster_dir.glob("*.json"):
            if f.name == "QA_sample.json":
                continue
            try:
                doc = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            msgs = doc.get("conversation") if isinstance(doc, dict) else doc
            if not isinstance(msgs, list):
                continue
            for m in msgs:
                if isinstance(m, dict) and m.get("image_path"):
                    p = imgdir / str(m["image_path"])
                    if p.is_file():
                        found[str(m["image_path"])] = p
        return found

    def prepare(self, cluster: str, item: dict, workdir: Path, *, with_images: bool = True, max_images: int = 0) -> dict:
        """Copy the cluster's conversations (and referenced images) into ``workdir/data``."""
        workdir = Path(workdir)
        if workdir.exists():
            shutil.rmtree(workdir, ignore_errors=True)
        data = workdir / "data"
        data.mkdir(parents=True)
        cluster_dir = self.dataset_dir / "Samples" / cluster
        copied = []
        for f in sorted(cluster_dir.glob("*.json")):
            if f.name == "QA_sample.json":
                continue
            shutil.copy2(f, data / f.name)
            copied.append(f.name)
        imgs: list[str] = []
        if with_images:
            # collect the image names referenced by this question and by the conversation logs
            conv_imgs = self.conversation_images(cluster_dir)
            referenced: list[str] = []
            ev = item.get("evidence") or {}
            for name in ev.get("image_evidence") or []:
                if name not in referenced:
                    referenced.append(name)
            # Images embedded in json_evidence (e.g. MMDocRAG document figures)
            # live inside the item itself, not only in the conversation files.
            for name in self._iter_image_paths(item):
                if name not in referenced:
                    referenced.append(name)
            # images from the conversation streams mentioned by the evidence assignment (or all conversations)
            want_convs = set()
            ea = item.get("evidence_assignment") or {}
            for a in ea.get("image_evidence_assignment") or []:
                if a.get("conversation_name"):
                    want_convs.add(a["conversation_name"] + ".json")
            for fname in copied:
                if want_convs and fname not in want_convs:
                    continue
                try:
                    doc = json.loads((data / fname).read_text(encoding="utf-8"))
                except Exception:
                    continue
                for name in self._iter_image_paths(doc):
                    if name not in referenced:
                        referenced.append(name)
            if max_images:
                referenced = referenced[:max_images]
            imgout = workdir / "images"
            imgout.mkdir(exist_ok=True)
            for name in referenced:
                src = self.image_file(name)
                if src.is_file():
                    shutil.copy2(src, imgout / name)
                    imgs.append(name)
        image_norm = None
        if with_images and imgs:
            from bench_core.media import normalize_image_workspace
            original_names = set(imgs)
            image_norm = normalize_image_workspace(imgout, data, expected_names=original_names)
            rename_map = {item["from"]: item["to"] for item in image_norm.get("renamed", [])}
            imgs = [rename_map.get(name, name) for name in imgs]
        return {"files": copied, "images": imgs, "image_normalization": image_norm}

    # ---- prompt / spec -------------------------------------------------------------
    def build_prompt(self, cluster: str, item: dict, *, with_images: bool) -> str:
        cat = item.get("category")
        mc = item.get("multi_choice_QA") or {}
        lines = ["# SMMBench sample cluster " + cluster, "", "Task category: " + str(cat), ""]
        lines += ["## Question", "", str(item.get("question", "")), ""]
        # SMMBench's Function_Call metadata carries the task instruction (e.g.
        # "retrieve the first three article titles") and workflow description.
        # They are part of the original item, not hidden gold.  Without them
        # the generic questions omit parameters that the official call-plan
        # checker compares literally.  Render them for every category that
        # carries them; non-Function_Call items simply have no such fields.
        md = item.get("meta_data") or {}
        if md.get("instruction"):
            lines += ["## Task instruction (official metadata)", "", str(md["instruction"]), ""]
        if md.get("workflow_description"):
            lines += ["## Workflow description (official metadata)", "", str(md["workflow_description"]), ""]
        if cat == "Function_Call":
            import utils as evutils

            tools_text = evutils.format_function_call_candidate_tools(evutils.EVALUATION_CANDIDATE_TOOLS)
            lines += ["## Candidate tools (for the JSON plan; do not call them)", "", tools_text, "",
                      "Output ONLY the JSON function-call plan as one step: "
                      "[{\"step\": 1, \"calls\": [{\"name\": <tool_name>, \"arguments\": {...}}]}]. "
                      "The official checker requires exactly one step. Place every parallel call needed to answer "
                      "the question together inside that step's `calls` list; do not generate multiple sequential "
                      "steps. Include every required argument exactly, and do not invent unsupported arguments."]
        else:
            opts = mc.get("multi_choice_QA_options") or []
            if opts:
                lines += ["## Options", ""]
                for i, o in enumerate(opts):
                    lines.append(f"{LETTERS[i] if i < len(LETTERS) else '(' + str(i) + ')'} {o}")
                lines += ["", "Reply with the full text of the option you choose. Nothing else."]
            else:
                lines += ["## Answer format", "", "Give the short answer only."]
        if with_images:
            files_note = ("\nAvailable files: the sample's cluster has been placed in ./data/ (conversation logs in "
                          "JSON) and ./images/ (images referenced by this question and its cluster; use read_image "
                          "to view them).")
        else:
            files_note = ("\nAvailable files: the sample's cluster has been placed in ./data/ (conversation logs "
                          "in JSON). No images are attached for this run.")
        lines += ["", files_note]
        return "\n".join(lines)

    def answer_arg(self, item: dict) -> str:
        """What the official checker gets as the expected answer for this item."""
        cat = item.get("category")
        if cat == "Function_Call":
            return item.get("answer")
        mc = item.get("multi_choice_QA") or {}
        opts = mc.get("multi_choice_QA_options")
        idx = mc.get("multi_choice_QA_answer")
        if opts and idx is not None:
            return str(opts[int(idx)])
        return str(item.get("answer", ""))

    def check(self, item: dict, raw_response: str) -> dict:
        """Call the official scorer for this item."""
        import utils as evutils

        cat = item.get("category")
        raw = (raw_response or "").strip()
        if cat == "Function_Call":
            ok, predicted = evutils.evaluate_function_call_response(raw, item.get("answer"))
            return {"passed": bool(ok), "score": 1.0 if ok else 0.0, "scorer": "evaluate_function_call_response",
                    "predicted": predicted}
        ans_arg = self.answer_arg(item)
        ok = evutils.check_answer_match_multiple_choice(ans_arg, raw)
        return {"passed": bool(ok), "score": 1.0 if ok else 0.0, "scorer": "check_answer_match_multiple_choice",
                "answer_arg": str(ans_arg)[:300]}

    def spec(self, cluster: str, item: dict, workdir: Path, *, with_images: bool = True, timeout_s: float = 600.0):
        from bench_core.contract import TaskSpec
        from bench_core.sandbox import profile_for

        outdir = Path(workdir) / "out"
        outdir.mkdir(parents=True, exist_ok=True)
        prompt = self.build_prompt(cluster, item, with_images=with_images)
        (Path(workdir) / "QUESTION.md").write_text(prompt, encoding="utf-8")
        return TaskSpec(bench=self.bench, task_id=f"{cluster}/{item['id']}", workdir=Path(workdir),
                        prompt=prompt, system_prompt=PERSONA, builtin_shell=True, builtin_fs=True,
                        builtin_extra=("read_image",), timeout_s=timeout_s, isolate_network=True,
                        sandbox_profile=profile_for("case10"),
                        meta={"cluster": cluster, "qid": item["id"], "category": item.get("category")})

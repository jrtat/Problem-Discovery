"""Real smoke of bench_core.runtime drivers (not part of unit tests; needs a live model)."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from bench_core.contract import TaskSpec, ToolSpec
from bench_core.runtime import run_oneshot, SessionDriver

ROOT = Path(tempfile.mkdtemp(prefix="bench_runtime_", dir=str(BASE / "tests")))


def main():
    # ---- oneshot, builtin fs + shell allowed
    work = ROOT / "oneshot" / "work"
    work.mkdir(parents=True)
    (work / "data.txt").write_text("alpha=41\nbeta=1\n", encoding="utf-8")
    spec = TaskSpec(bench="probe", task_id="o1", workdir=work,
                    prompt="Read data.txt in the working directory, compute alpha+beta, and reply with only the number.",
                    system_prompt="You are a calculation probe. Reply with only the requested value.",
                    builtin_shell=True, builtin_fs=True)
    out = run_oneshot(spec, ROOT / "oneshot")
    print("ONESHOT exit", out.exit_code, "final:", repr(out.final_text), "steps", out.steps, "tools", [(t.name, t.status) for t in out.tool_calls], "reason", out.reason)
    print("  error:", out.error, "duration", out.duration_s)

    # ---- session driver with a bridge tool and concludeTurn on the second call
    calls = {"n": 0}

    def answer(args):
        calls["n"] += 1
        return {"content": "RECORDED: " + str(args.get("value")), "conclude_turn": True}

    tools = [
        ToolSpec("record_answer", "Record the final answer for grading.", {
            "type": "object", "properties": {"value": {"type": "string", "description": "Final answer text"}},
            "required": ["value"]}, answer),
    ]
    work2 = ROOT / "session" / "work"
    work2.mkdir(parents=True)
    spec2 = TaskSpec(bench="probe", task_id="s1", workdir=work2,
                     system_prompt="You are a customer-service probe. Use tools when needed and keep replies short.",
                     prompt="", tools=tools)
    sd = SessionDriver(spec2, ROOT / "session")
    try:
        sd.start()
        o1 = sd.send("Call record_answer with value 'hello-42'. After the tool returns, reply DONE.")
        print("SESSION turn1:", repr(o1.final_text), "steps", o1.steps, "reason", o1.reason, "tools", [(t.name, t.status, t.result) for t in o1.tool_calls])
        o2 = sd.send("Reply with exactly the value I asked you to record earlier.")
        print("SESSION turn2:", repr(o2.final_text), "steps", o2.steps, "tools", [(t.name, t.status) for t in o2.tool_calls])
        print("  same session events:", len(o1.events), len(o2.events), "bridge calls", calls["n"])
        print("  system texts:", [repr(s[:120]) for s in sd.system_texts()])
        print("  user texts:", [repr(s[:80]) for s in sd.user_texts()])
        print("  header tools:", [t["name"] for t in sd.request_header().get("tools", [])])
    finally:
        sd.close()
    print("ROOT", ROOT)


if __name__ == "__main__":
    main()

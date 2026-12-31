"""eob-t1 command line.

  python -m eob_t1 run --method ogda --model deepseek --dataset fdabench --unit superstore --lake LAKE --out OUT
  python -m eob_t1 selftest [--backend B] [--llm-host HOST]
  python -m eob_t1 stub [--port 18080]
  python -m eob_t1 info
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import models
from .methods.agent_cli import AgentCLI
from .methods.base import RunSpec
from .sandbox import detect_backend, isolation_strength, landlock_abi

METHODS = {"ogda": lambda: __import__("eob_t1.methods.ogda", fromlist=["OGDA"]).OGDA(),
           "auto_ontology": lambda: __import__("eob_t1.methods.auto_ontology",
                                               fromlist=["AutoOntology"]).AutoOntology(),
           "claude": lambda: AgentCLI("claude"), "codex": lambda: AgentCLI("codex")}


def cmd_run(args) -> int:
    options = json.loads(args.options) if args.options else {}
    spec = RunSpec(method=args.method, model=args.model, dataset=args.dataset, unit=args.unit,
                   lake=Path(args.lake).resolve(), out=Path(args.out).resolve(), budget=args.budget, options=options)
    stub = None
    if args.model == "stub" and not args.no_stub_server:
        from .stub_llm import serve
        stub = serve(18080, str(spec.out / "stub-requests.jsonl"))
    try:
        result = METHODS[args.method]().execute(spec)
    finally:
        if stub:
            stub.shutdown()
    print(json.dumps({"status": result.status, "detail": result.detail[-800:], "seconds": result.seconds,
                      "usage": result.usage, "convert": result.convert}, indent=1, ensure_ascii=False))
    return 0 if result.status in ("ok", "skipped", "no_output", "invalid", "format_error", "timeout") else 1


def cmd_info(_args) -> int:
    backend = detect_backend()
    info = {"platform": sys.platform, "landlock_abi": landlock_abi(), "backend": backend,
            "strength": isolation_strength(backend),
            "models": {name: {k: v for k, v in models.family(name).items() if k != "llm_hosts"}
                       for name in models.load()["families"]}}
    print(json.dumps(info, indent=1))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="eob-t1")
    sub = parser.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run")
    run.add_argument("--method", required=True, choices=sorted(METHODS))
    run.add_argument("--model", required=True, choices=sorted(models.load()["families"]))
    run.add_argument("--dataset", required=True)
    run.add_argument("--unit", required=True)
    run.add_argument("--lake", required=True)
    run.add_argument("--out", required=True)
    run.add_argument("--budget", type=int, help="token cap for construction")
    run.add_argument("--options", help="JSON of method options, e.g. {\"max_passes\": 2}")
    run.add_argument("--no-stub-server", action="store_true")
    st = sub.add_parser("selftest")
    st.add_argument("--backend")
    st.add_argument("--llm-host", default="api.deepseek.com")
    st.add_argument("--out")
    sb = sub.add_parser("stub")
    sb.add_argument("--port", type=int, default=18080)
    sub.add_parser("info")
    args = parser.parse_args(argv)
    if args.cmd == "run":
        return cmd_run(args)
    if args.cmd == "info":
        return cmd_info(args)
    if args.cmd == "selftest":
        from .sandbox import selftest
        sys.argv = ["selftest"] + (["--backend", args.backend] if args.backend else []) + \
                   ["--llm-host", args.llm_host] + (["--out", args.out] if args.out else [])
        selftest.main()
        return 0
    if args.cmd == "stub":
        from . import stub_llm
        sys.argv = ["stub", "--port", str(args.port)]
        stub_llm.main()
    return 0

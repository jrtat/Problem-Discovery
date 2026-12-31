"""KC user simulator runner (case9) — official Orchestrator + DSH-backed agent.

    kcb-venv-python case9/utils/run.py --task region1 --run-id pilot
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
BASE = CASE.parent / "Baseline"
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(CASE / "Adapter"))

from bench_core import budgets, preflight, scoring  # noqa: E402
from bench_core.patches import DEFAULT_PROVIDER  # noqa: E402
from bench_core.runtime import SessionDriver  # noqa: E402
from kc_adapter import KCAdapter, load_kc_env  # noqa: E402


def make_user(task, domain: str, model: str, *, api_key: str, base_url: str):
    """Official KC ``UserSimulator`` bound to an OpenAI-compatible endpoint via litellm."""
    from kc.user.user_simulator import UserSimulator

    guidelines = None
    override = getattr(task, "simulation_guidelines_override", None)
    if override:
        p = Path(os.environ["TAU2_DATA_DIR"]) / "user_simulator" / override
        if p.exists():
            guidelines = p.read_text(encoding="utf-8")
    return UserSimulator(tools=None, instructions=task.user_scenario, llm="openai/" + model,
                         llm_args={"temperature": 0.0, "api_key": api_key, "api_base": base_url,
                                   "extra_headers": dict(DEFAULT_PROVIDER.headers or {})},
                         simulation_guidelines=guidelines)


class EarlyEnd(BaseException):
    """Raised from the bridge handler? Not used: tool runs happen inside DSH; this is a safety net."""


def run_one(adapter: KCAdapter, task, run_root: Path, args, *, api_key: str, base_url: str, judge_key: str,
            judge_url: str) -> dict:
    tdir = run_root / task.id
    tdir.mkdir(parents=True, exist_ok=True)
    if args.resume and (tdir / "result.json").exists() and not args.force:
        prev = json.loads((tdir / "result.json").read_text(encoding="utf-8"))
        if prev.get("termination_reason"):
            return prev
    t0 = time.time()
    work = tdir / "work"
    work.mkdir(parents=True, exist_ok=True)
    from kc.orchestrator.orchestrator import Orchestrator

    env = adapter.environment()
    trace: list[dict] = []
    stats: dict = {"turns": []}
    driver = SessionDriver(adapter.build_turn_spec(task.id, work, timeout_s=args.timeout), tdir,
                           start_attempts=3, initialize_timeout_s=120.0)
    rec: dict = {"task_id": task.id, "domain": adapter.domain, "run_dir": str(tdir)}
    try:
        spec_tools = adapter.tool_specs(env, trace)
        driver.spec.tools = spec_tools
        driver.spec.system_prompt = adapter.system_prompt(env)
        driver.start()
        agent = adapter.make_agent(driver, env, trace, stats=stats)
        user = make_user(task, adapter.domain, args.user_model, api_key=api_key, base_url=base_url)
        orch = Orchestrator(domain=adapter.domain, agent=agent, user=user, environment=env, task=task,
                            max_steps=args.max_steps, max_errors=args.max_errors, seed=adapter.seed,
                            solo_mode=False, validate_communication=False)
        sim = orch.run()
        # A5: put the real DSH tool calls / KC environment results into the official
        # KC trajectory (simulation.messages) that the evaluator and saved
        # kc_simulation.json use. The KC step loop already finished; no tool is re-run.
        raw_message_count = len(sim.messages)
        try:
            traj_tools = adapter.augment_simulation_messages(sim, stats.get("turns", []))
        except Exception as exc:
            traj_tools = {"error": f"{type(exc).__name__}: {exc}"}
            sim.messages = sim.messages[:raw_message_count]
        # ---- artifacts ------------------------------------------------------------
        rec.update({
            "session_id": driver.session_id, "termination_reason": sim.termination_reason,
            "kc_messages": len(sim.messages), "kc_steps": orch.step_count,
            "kc_visible_messages_before_augmentation": raw_message_count,
            "simulation_tools": traj_tools,
            "dsh_agent_calls": stats.get("calls", 0), "dsh_turns": stats.get("turns", []),
            "trace_tool_calls": len(trace), "status": "completed",
            "system_prompt_match": (driver.system_texts()[:1] == [adapter.system_prompt(env)]),
            "user_injections": [u for u in driver.user_texts() if u != next((t["kc_in"] for t in stats.get("turns", []) if t["kc_in"]), None)][:3],
            "start_attempts": list(getattr(driver, "start_report", [])),
            "timeout_s": args.timeout, "timeout_source": args.timeout_source,
            "model": DEFAULT_PROVIDER.model, "user_model": args.user_model,
            "judge_model": None if args.no_judge else args.judge_model,
            "environment": args.environment,
        })
        (tdir / "kc_simulation.json").write_text(sim.model_dump_json(indent=1), encoding="utf-8")
        (tdir / "dsh_turns.json").write_text(json.dumps(stats.get("turns", []), ensure_ascii=False, indent=1), encoding="utf-8")
        (tdir / "tool_trace.json").write_text(json.dumps(trace, ensure_ascii=False, indent=1), encoding="utf-8")
        driver.close()
        # ---- official judge -------------------------------------------------------------
        grade = {"score": None, "status": "not_graded"}
        if not args.no_judge and sim.termination_reason in ("user_stop", "agent_stop"):
            grade = judge_simulation(sim, task, adapter.domain, args.judge_model, judge_key, judge_url)
        elif not args.no_judge:
            grade = {"score": 0.0, "status": "graded", "detail": f"terminated prematurely: {sim.termination_reason}"}
        rec["grade"] = grade
    except Exception as exc:
        import traceback

        rec.update({"status": "error", "error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-3000:],
                    "grade": {"score": None, "status": "error", "detail": f"{type(exc).__name__}: {exc}"}})
        try:
            driver.close()
        except Exception:
            pass
    rec["wall_s"] = round(time.time() - t0, 1)
    (tdir / "result.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    grade = rec.get("grade") or {}
    err = rec.get("error") or rec.get("run_error")
    score = grade.get("score")
    if isinstance(score, (int, float)) and not isinstance(score, bool):
        status, rec_score, ekind = "ok", float(score), None
    elif "timed out" in str(err).lower():
        status, rec_score, ekind = "timeout", None, "timeout"
    elif rec.get("status") == "error" or rec.get("status") != "completed":
        status = ("infra_error" if any(x in str(err) for x in
                  ("SessionDriverStartError", "initialize timed out", "DSH SDK start failed"))
                  else "model_error")
        rec_score, ekind = None, "agent_error"
    else:
        status, rec_score, ekind = "skipped", None, None
    scoring.upsert_record(run_root, scoring.make_record(
        task.id, status=status, score=rec_score, error=err, error_kind=ekind,
        duration_s=rec.get("wall_s"), timeout_s=args.timeout, timeout_source=args.timeout_source,
        model=DEFAULT_PROVIDER.model, user_model=args.user_model,
        judge_model=None if args.no_judge else args.judge_model,
        environment=args.environment, groups={"domain": str(adapter.domain)},
        start_attempts=rec.get("start_attempts"),
    ))
    return rec


def judge_simulation(sim, task, domain: str, judge_model: str, api_key: str, base_url: str) -> dict:
    """Official evaluate_simulation -> NL assertions judge. The judge model is routed through litellm."""
    from kc.evaluator.evaluator import evaluate_simulation, EvaluationType
    import kc.evaluator.evaluator_nl_assertions as evnl
    from kc.utils import llm_utils
    from kc.data_model.message import AssistantMessage

    model = "openai/" + judge_model
    orig_generate = llm_utils.generate

    def routed_generate(*a, **kw):
        kw.setdefault("api_key", api_key)
        kw.setdefault("api_base", base_url)
        headers = dict(DEFAULT_PROVIDER.headers or {})
        headers.update(kw.get("extra_headers") or {})
        kw.setdefault("extra_headers", headers)
        return orig_generate(*a, **kw)

    llm_utils.generate = routed_generate
    evnl.generate = routed_generate
    old_model = evnl.DEFAULT_LLM_NL_ASSERTIONS
    evnl.DEFAULT_LLM_NL_ASSERTIONS = model
    try:
        reward = evaluate_simulation(simulation=sim, task=task, evaluation_type=EvaluationType.NL_ASSERTIONS,
                                     solo_mode=False, domain=domain)
    finally:
        evnl.DEFAULT_LLM_NL_ASSERTIONS = old_model
        llm_utils.generate = orig_generate
        evnl.generate = orig_generate
    return {"score": float(reward.reward or 0.0), "status": "graded", "judge_model": judge_model,
            "reward_info": reward.model_dump(mode="json")}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="KC-Bench adapter runner (case9)")
    ap.add_argument("--domain", default="region", choices=["region", "retail", "personalAssistant"])
    ap.add_argument("--task", action="append", default=None)
    ap.add_argument("--run-id", default="pilot")
    ap.add_argument("--max-steps", type=int, default=30)
    ap.add_argument("--max-errors", type=int, default=10)
    ap.add_argument("--user-model", default=None, help="default: unified free multimodal model")
    ap.add_argument("--judge-model", default=None, help="default: unified free multimodal model")
    ap.add_argument("--timeout", type=float, default=None, help=budgets.help_text("case9"))
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--resume", action="store_true", default=True)
    args = ap.parse_args(argv)
    try:
        args.environment = preflight.check("case9")
    except preflight.PreflightError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    budget = budgets.resolve_timeout("case9", args.timeout)
    args.timeout, args.timeout_source = budget.seconds, budget.source
    args.user_model = args.user_model or DEFAULT_PROVIDER.model
    args.judge_model = args.judge_model or DEFAULT_PROVIDER.model

    adapter = KCAdapter(domain=args.domain)
    from bench_core.runtime import credential_refs

    refs = credential_refs()
    api_key = os.environ.get(DEFAULT_PROVIDER.api_key_env) or refs.get(DEFAULT_PROVIDER.api_key_env, "")
    base_url = DEFAULT_PROVIDER.base_url
    if not api_key:
        print(f"missing {DEFAULT_PROVIDER.api_key_env}", file=sys.stderr)
        return 2
    # All KC calls (DSH agent through SessionDriver, user simulator and judge
    # through LiteLLM) share one local gateway and one rolling usage ledger.
    gateway = os.environ.get("BENCH_RATE_GATEWAY", "").strip().rstrip("/")
    if gateway:
        base_url = gateway
        api_key = "local-gateway-only"
    # Keys are passed explicitly to litellm via api_key=/api_base= args in
    # make_user / judge_simulation; do NOT write them into the parent process
    # environment (it is inherited by child processes).
    tasks = adapter.tasks(args.task) if args.task else adapter.tasks()[:1]
    run_root = HERE / "runs" / args.run_id
    run_root.mkdir(parents=True, exist_ok=True)
    results = []
    for task in tasks:
        try:
            rec = run_one(adapter, task, run_root, args, api_key=api_key, base_url=base_url,
                          judge_key=api_key, judge_url=base_url)
        except Exception as exc:
            rec = {"task_id": task.id, "domain": adapter.domain, "status": "error",
                   "error": f"{type(exc).__name__}: {exc}",
                   "grade": {"score": None, "status": "error", "detail": f"{type(exc).__name__}: {exc}"}}
            scoring.upsert_record(run_root, scoring.make_record(
                task.id, status="infra_error", error=rec["error"], error_kind="runner_exception",
                timeout_s=args.timeout, timeout_source=args.timeout_source,
                model=DEFAULT_PROVIDER.model, user_model=args.user_model,
                judge_model=None if args.no_judge else args.judge_model,
                environment=args.environment, groups={"domain": str(adapter.domain)}))
        results.append(rec)
        g = rec.get("grade", {})
        print(f"  [{args.domain}/{task.id}] reason={rec.get('termination_reason')} score={g.get('score')} "
              f"rounds={rec.get('dsh_agent_calls')} tools={rec.get('trace_tool_calls')} "
              f"kc_msgs={rec.get('kc_messages')} sysmatch={rec.get('system_prompt_match')} "
              f"secs={rec.get('wall_s')} err={rec.get('error')}", flush=True)
    summary = scoring.rebuild_summary(run_root, scope=f"case9 KC-Bench {args.domain}", expected_total=len(tasks),
                                      extra={"bench": "case9", "domain": args.domain,
                                             "timeout_s": args.timeout, "timeout_source": args.timeout_source,
                                             "user_model": args.user_model,
                                             "judge_model": None if args.no_judge else args.judge_model,
                                             "environment": args.environment})
    print("summary:", {k: v for k, v in summary.items() if k != "records"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

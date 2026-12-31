"""OGDA (HKUST-KnowComp, ogda-ossie-adapted): `ogda build` on one lake unit, then convert its Ossie documents.

Isolation: OGDA runs agent code in a worker process; with OGDA_SANDBOX=eob (patches/ogda-eob-sandbox.patch) the
worker is started through the eob-t1 sandbox layer (read: runtime + lake copy + artifacts; write: worker scratch;
network: deny). The OGDA host process itself is fixed code: it reads the lake, writes the run directory and calls
the model API. Construction is task-blind: no question or answer file is passed or present on the host.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import yaml

from .. import models
from ..convert.ossie_to_eob import convert
from .agent_cli import run_cli, valid, validate
from .base import SRC, Method, RunResult, RunSpec


class OGDA(Method):
    name = "ogda"

    def run(self, spec: RunSpec) -> RunResult:
        fam = models.family(spec.model)
        python = spec.home / "envs" / "ogda" / "bin" / "python"
        if not python.exists():
            return RunResult("failed", f"OGDA env missing: run scripts/bootstrap.sh (expected {python})")
        raw, scratch = spec.out / "raw", spec.out / "scratch"
        raw.mkdir(parents=True, exist_ok=True)
        options = spec.options
        config = {
            "llm": {"model": fam.get("ogda_model", fam["model"]), "base_url": fam["base_url"],
                    "api_key_env": fam["api_key_env"],
                    # 0 = no per-call output cap, max_tokens not sent (user decision 2026-11-19; needs
                    # patches/ogda-no-output-cap.patch). OGDA's own 8192 cut off reasoning-model answers.
                    "max_output_tokens": int(options.get("max_output_tokens", fam.get("ogda_max_output_tokens", 0))),
                    "timeout_seconds": int(options.get("timeout_seconds", 300)),
                    # models.yaml no_stop: the endpoint rejects `stop` (patches/ogda-gpt-responses.patch)
                    **({"send_stop": False} if fam.get("no_stop") else {})},
            "construction": {"max_tokens": int(spec.budget or 2_000_000),
                             **({"files_per_visit": int(options["files_per_visit"])} if "files_per_visit" in options else {}),
                             "max_passes": int(options.get("max_passes", 20)),
                             "agent": {"max_steps": int(options.get("max_steps", 20)),
                                       "cell_timeout_seconds": int(options.get("cell_timeout", 60)),
                                       "memory_mb": int(options.get("memory_mb", 4096))}},
        }
        cfg = spec.out / "ogda-config.yaml"
        cfg.write_text(yaml.safe_dump(config, sort_keys=False))
        env = dict(os.environ)
        env.update({"OGDA_SANDBOX": "eob", "PYTHONPATH": str(SRC), "PYTHONDONTWRITEBYTECODE": "1"})
        if spec.model == "stub":
            env.setdefault("EOB_STUB_KEY", "stub")
        command = [str(python), "-m", "ogda", "build", "--config", str(cfg), "--lake", str(spec.unit_lake),
                   "--lake-id", spec.unit, "--output", str(raw), "--scratch", str(scratch)]
        if "max_passes" in options:
            command += ["--max-passes", str(options["max_passes"])]
        with open(raw / "stdout.log", "w") as out, open(raw / "stderr.log", "w") as err:  # timeout: kill the group
            code, timed_out = run_cli(command, spec.home / "vendor" / "ogda", env, out, err,
                                      int(options.get("timeout", 6 * 3600)))
        done = subprocess.CompletedProcess(command, code)
        summary_path = raw / "construction-summary.json"
        summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
        store = raw / "ontology"
        documents = [store / f"{k}.yaml" for k in ("semantic_model", "ontology", "mapping")]
        if timed_out:
            if all(p.exists() for p in documents):
                report = convert(*documents, spec.out / "eob", spec.prefix, spec.dataset, spec.unit,
                                 f"ogda:{fam['model']}", vendor="OGDA")
                report["check_eob"], report["ossie"] = validate(spec, spec.out / "eob")
                status = "ok" if valid(report["check_eob"], report["ossie"]) else "format_error"
                return RunResult(status, f"timeout_ckpt; {report['check_eob']}",
                                 usage=summary.get("llm_usage", {}), convert=report)
            return RunResult("timeout", "wall-clock limit reached", usage=summary.get("llm_usage", {}))
        if done.returncode == 0 and not all(p.exists() for p in documents):
            return RunResult("no_output", f"ogda finished without an ontology (stop_reason={summary.get('stop_reason')})",
                             usage=summary.get("llm_usage", {}))
        if done.returncode != 0:
            tail = (raw / "stderr.log").read_text()[-1500:]
            return RunResult("failed", f"ogda build exit {done.returncode}: {tail}", usage=summary.get("llm_usage", {}))
        report = convert(*documents, spec.out / "eob", spec.prefix, spec.dataset, spec.unit,
                         f"ogda:{fam['model']}", vendor="OGDA")
        report["check_eob"], report["ossie"] = validate(spec, spec.out / "eob")
        status = "ok" if valid(report["check_eob"], report["ossie"]) else "format_error"
        return RunResult(status, f"{summary.get('stop_reason') or ''}; {report['check_eob']}",
                         usage=summary.get("llm_usage", {}), convert=report)

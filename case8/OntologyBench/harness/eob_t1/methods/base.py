"""Common run contract for every T1 method.

A run builds one ontology for one lake unit with one model family and leaves in `out`:
  eob/<unit>.semantic_model.yaml, .ontology.yaml, .mapping.yaml   converted three-layer result
  raw/                                                             the method's own output and logs
  run.json                                                         spec, timings, token usage, sandbox, status
"""
from __future__ import annotations

import json
import os
import platform
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .. import models
from ..sandbox import detect_backend, isolation_strength

SRC = Path(__file__).resolve().parents[2]


@dataclass
class RunSpec:
    method: str
    model: str
    dataset: str
    unit: str
    lake: Path  # lake root; the unit's files are in lake/<dataset>/<unit>/
    out: Path
    budget: int | None = None  # total LLM token cap for construction
    home: Path = field(default_factory=lambda: Path(os.environ.get("EOB_T1_HOME", SRC / ".home")))
    options: dict = field(default_factory=dict)

    @property
    def unit_lake(self) -> Path:
        return self.lake / self.dataset / self.unit

    @property
    def prefix(self) -> str:
        return self.unit


@dataclass
class RunResult:
    status: str  # ok | failed | skipped | not_implemented
    detail: str = ""
    usage: dict = field(default_factory=dict)
    seconds: float = 0.0
    convert: dict = field(default_factory=dict)


class Method:
    name = "base"
    datasets: set[str] | None = None  # None: all datasets

    def supports(self, spec: RunSpec) -> str | None:
        """None if the method can run this spec, otherwise the reason."""
        if self.datasets is not None and spec.dataset not in self.datasets:
            return f"{self.name} does not run {spec.dataset}"
        return None

    def run(self, spec: RunSpec) -> RunResult:
        raise NotImplementedError

    def execute(self, spec: RunSpec) -> RunResult:
        spec.out.mkdir(parents=True, exist_ok=True)
        fam = models.family(spec.model)
        backend = detect_backend()
        record = {"spec": {k: str(v) for k, v in asdict(spec).items()}, "host": platform.node(),
                  "model": {k: fam[k] for k in ("name", "model", "base_url", "api_key_env")},
                  "sandbox": {"backend": backend, "strength": isolation_strength(backend)},
                  "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
        reason = self.supports(spec)
        if reason:
            result = RunResult("skipped", reason)
        elif not fam["key_present"] and spec.method not in ("claude", "codex"):
            result = RunResult("skipped", f"{fam.get('base_url_env', 'base_url')} or {fam['api_key_env']} is not set")
        elif not spec.unit_lake.is_dir():
            result = RunResult("failed", f"lake unit not found: {spec.unit_lake}")
        else:
            started = time.monotonic()
            try:
                result = self.run(spec)
            except Exception as error:  # noqa: BLE001
                result = RunResult("failed", f"{type(error).__name__}: {error}")
            result.seconds = round(time.monotonic() - started, 1)
        record["result"] = asdict(result)
        if (spec.out / "cli-info.json").exists():  # claude / codex: unified trajectory + token scheme
            try:
                from ..trajectory import write as write_trajectory
                cli = json.loads((spec.out / "cli-info.json").read_text()).get("cli")
                record["usage_norm"] = write_trajectory(spec.out, cli, result.seconds)
            except Exception as error:  # noqa: BLE001
                record["usage_norm"] = {"error": f"{type(error).__name__}: {error}"}
        (spec.out / "run.json").write_text(json.dumps(record, indent=1, ensure_ascii=False))
        return result

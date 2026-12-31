# -*- coding: utf-8 -*-
"""Fast, non-destructive environment preflight before a benchmark run.

Checks the current interpreter's required modules, required executables/files
and prints copy-pasteable fixes.  Never installs anything and never prints
credential values (only variable names in guidance).
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
BENCH = BASE.parent
KCB_PYTHON = r"C:\Users\jrtat\kcb-venv\Scripts\python.exe"
NYUCTF_PYTHON = r"C:\Users\jrtat\.conda\envs\nyuctf\python.exe"
SDK_SRC = Path(r"C:\JRTAT\Application\DSH\deepseek-harness\python\sdk\src")


class PreflightError(RuntimeError):
    def __init__(self, case: str, problems: list[str], report: dict):
        self.case, self.problems, self.report = case, problems, report
        super().__init__(f"[{case}] preflight failed:\n" + "\n".join("  - " + p for p in problems))


# case -> required Python modules (import names)
REQUIRED_MODULES = {
    "case1": ("yaml", "requests"),
    "case3": ("yaml", "requests"),
    "case4": ("yaml", "requests"),
    "case5": ("yaml", "requests"),
    "case11": ("yaml", "requests"),
    "case14": ("yaml", "requests"),
    "case7": ("yaml", "requests"),
    "case8": ("yaml", "requests"),
    "case9": ("yaml", "requests", "openai", "litellm", "pydantic"),
    "case10": ("yaml", "requests", "openai", "PIL"),
    "case12": ("yaml", "requests", "cv2", "fuzzywuzzy", "jsonlines", "PIL", "numpy"),
}
DOCKER_CASES = {"case1", "case3", "case7", "case8", "case10", "case12"}
INTERPRETER_HINTS = {
    "case3": f"use {NYUCTF_PYTHON} (nyuctf Python 3.11)",
    "case9": f"use {KCB_PYTHON} (kcb-venv) or utils/run_kcb.cmd",
    "case10": f"use {KCB_PYTHON} (kcb-venv) or utils/run_kcb.cmd",
    "case12": "use the host Anaconda Python with grading requirements installed",
}


def _module_version(name: str) -> str | None:
    try:
        import importlib.metadata as md
        for dist in (name,):
            try:
                return md.version(dist)
            except Exception:
                pass
    except Exception:
        pass
    return None


def environment(case: str) -> dict:
    mods = {}
    for m in REQUIRED_MODULES.get(case, ()):
        mods[m] = {"present": importlib.util.find_spec(m) is not None, "version": _module_version(m)}
    return {
        "case": case,
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "required_modules": mods,
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def check(case: str, *, add_paths: list[str] | None = None) -> dict:
    """Return a report; raise PreflightError if a hard prerequisite is missing."""
    if add_paths:
        for p in add_paths:
            if str(p) not in sys.path:
                sys.path.insert(0, str(p))
    problems: list[str] = []
    report = environment(case)
    for m, info in report["required_modules"].items():
        if not info["present"]:
            hint = INTERPRETER_HINTS.get(case, "")
            problems.append(f"Python module {m!r} missing in {sys.executable}; {hint}".strip())
    # Credential presence only (name + boolean; never read the value into report).
    try:
        from .patches import DEFAULT_PROVIDER
        from .runtime import credential_refs
        key_name = DEFAULT_PROVIDER.api_key_env
        present = bool(os.environ.get(key_name) or credential_refs().get(key_name))
        report["credential_env"] = key_name
        report["credential_present"] = present
        if not present:
            problems.append(f"model credential {key_name} is not set in env or DSH credential store")
    except Exception as exc:
        problems.append(f"cannot check model credential store: {type(exc).__name__}: {exc}")
    if case in DOCKER_CASES and not shutil.which("docker"):
        problems.append("docker executable not found on PATH")
    if case == "case3":
        tools = BENCH / "case3" / "Adapter" / "tools"
        ghidra = tools / "ghidra_11.0.1_PUBLIC" / "support" / ("analyzeHeadless.bat" if os.name == "nt" else "analyzeHeadless")
        jdk = tools / "jdk-17" / "bin" / ("java.exe" if os.name == "nt" else "java")
        if not ghidra.is_file():
            problems.append(f"adapter Ghidra missing: {ghidra}")
        if not jdk.is_file():
            problems.append(f"adapter portable JDK missing: {jdk}")
        if not shutil.which("docker-compose"):
            # `docker compose` plugin may exist even without standalone binary.
            import subprocess
            p = subprocess.run(["docker", "compose", "version"], capture_output=True, text=True)
            if p.returncode != 0:
                problems.append("neither standalone docker-compose nor `docker compose` works")
        if Path(sys.executable).resolve() != Path(NYUCTF_PYTHON).resolve():
            problems.append(
                f"case3 requires the nyuctf Python 3.11 interpreter ({NYUCTF_PYTHON}); "
                f"current is {sys.executable}")
    if case == "case9":
        if not (SDK_SRC / "deepseek_harness").is_dir():
            problems.append(f"DSH Python SDK source missing: {SDK_SRC}")
        if Path(sys.executable).resolve() != Path(KCB_PYTHON).resolve():
            report.setdefault("warnings", []).append(
                f"case9 normally uses kcb-venv Python ({KCB_PYTHON}); current interpreter {sys.executable}")
    if case == "case10":
        if Path(sys.executable).resolve() != Path(KCB_PYTHON).resolve():
            report.setdefault("warnings", []).append(
                f"case10 normally uses kcb-venv Python ({KCB_PYTHON}); current interpreter {sys.executable}")
    report["problems"] = problems
    report["ok"] = not problems
    if problems:
        raise PreflightError(case, problems, report)
    return report


__all__ = ["PreflightError", "check", "environment", "KCB_PYTHON", "NYUCTF_PYTHON"]

# -*- coding: utf-8 -*-
"""Unit tests for bench_core.container (no Docker daemon needed; I/O is faked)."""
from __future__ import annotations

import json
import subprocess
import types

import pytest

import bench_core.container as C


class _R:
    def __init__(self, rc=0, out="", err=""):
        self.returncode, self.stdout, self.stderr = rc, out, err


def _paths(tmp_path):
    p = types.SimpleNamespace(root=tmp_path, work=tmp_path / "work", home=tmp_path / "home",
                              logs=tmp_path / "logs", artifacts=tmp_path / "artifacts")
    for d in (p.home, p.logs, p.artifacts):
        d.mkdir(parents=True, exist_ok=True)
    return p


def _provider():
    return types.SimpleNamespace(provider="ark-agent-plan", api_key_env="ARK_AGENT_PLAN_API_KEY")


def _work(tmp_path):
    w = tmp_path / "work"
    w.mkdir(exist_ok=True)
    return w


def _patch(p):
    f = p.artifacts / "patch.yml"
    f.write_text("- id: x\n", encoding="utf-8")
    return f


def test_create_args_mounts_only_work_and_passes_key_only_by_name(tmp_path):
    w = _work(tmp_path)
    args = C.create_args("dsh-bench-test", w, "do it", _provider())
    assert args[:2] == ["docker", "create"]
    mounts = [i for i, a in enumerate(args) if a == "--mount"]
    assert len(mounts) == 1
    mount = args[mounts[0] + 1]
    assert "type=bind" in mount
    assert "target=/workspace" in mount
    assert str(w.resolve()) in mount
    assert "readonly" not in mount
    assert "--rm" not in args
    assert "ARK_AGENT_PLAN_API_KEY" in args
    assert args[-1] == "do it" and args[-2] == "--json"
    assert "/dsh/artifacts/patch.yml" in args
    assert "DSH_HOME=/dsh/home" in args
    assert C.IMAGE in args
    flat = " ".join(args)
    assert "--volume" not in args and "-v" not in args
    assert "--env-file" not in args
    for forbidden in ("gold", ".dsh", "session"):
        assert forbidden.lower() not in flat.lower()


def test_run_container_copies_only_sessions_then_removes(monkeypatch, tmp_path):
    calls = []
    p = _paths(tmp_path)
    w = _work(tmp_path)
    patch = _patch(p)

    def fake_run(argv, env=None, timeout=None):
        calls.append(list(argv))
        return _R()

    class Proc:
        def wait(self, timeout=None):
            return 0

    monkeypatch.setattr(C, "_run", fake_run)
    popens = []
    monkeypatch.setattr(C.subprocess, "Popen", lambda *a, **k: (popens.append(a[0]), Proc())[1])
    code, timed_out = C.run_container(p, w, patch, "hi", 30, _provider(), env={"PATH": "x"})
    assert code == 0 and timed_out is False
    assert any(c[:3] == ["docker", "start", "-a"] for c in popens)
    assert calls[-1][:3] == ["docker", "rm", "-f"]
    cps = [c for c in calls if c[:2] == ["docker", "cp"] and ":/dsh/" in c[-2]]
    assert len(cps) == 1
    assert cps[0][-2].endswith(":/dsh/home/sessions")
    assert not any(":/dsh/home" == c[-2][-11:] or ":/dsh/home/." in c[-2] for c in cps)
    assert not any(":/dsh/artifacts" in c[-2] or "attachments" in c[-2] for c in cps)
    assert p.evidence["sessions"] == "ok"
    assert json.loads((p.artifacts / "evidence_capture.json").read_text(encoding="utf-8"))["sessions"] == "ok"
    names = {c[c.index("--name") + 1] for c in calls if "--name" in c}
    assert len(names) == 1 and next(iter(names)).startswith("dsh-bench-")


def test_run_container_timeout_graceful_stop_copies_sessions_and_removes(monkeypatch, tmp_path):
    calls = []
    p = _paths(tmp_path)
    w = _work(tmp_path)
    patch = _patch(p)

    def fake_run(argv, env=None, timeout=None):
        calls.append(list(argv))
        return _R()

    class Proc:
        returncode = None

        def wait(self, timeout=None):
            raise subprocess.TimeoutExpired("docker start -a", timeout or 0)

    proc = Proc()
    monkeypatch.setattr(C, "_run", fake_run)
    monkeypatch.setattr(C.subprocess, "Popen", lambda *a, **k: proc)
    code, timed_out = C.run_container(p, w, patch, "hi", 0.01, _provider())
    assert timed_out is True
    assert any(c[:3] == ["docker", "stop", "--time"] for c in calls)
    assert any(c[:2] == ["docker", "kill"] for c in calls)
    assert calls[-1][:3] == ["docker", "rm", "-f"]
    assert any(c[:2] == ["docker", "cp"] and c[-2].endswith(":/dsh/home/sessions") for c in calls)
    assert not any(c[:2] == ["docker", "cp"] and c[-2].endswith(":/dsh/home/.") for c in calls)


def test_run_container_removes_after_copy_error_and_create_failure(monkeypatch, tmp_path):
    p = _paths(tmp_path)
    w = _work(tmp_path)
    patch = _patch(p)
    calls = []

    def failing_cp(argv, env=None, timeout=None):
        calls.append(list(argv))
        return _R(rc=1, err="boom") if argv[1] == "cp" else _R()

    monkeypatch.setattr(C, "_run", failing_cp)
    with pytest.raises(RuntimeError, match="docker cp patch failed"):
        C.run_container(p, w, patch, "hi", 10, _provider())
    assert calls[-1][:3] == ["docker", "rm", "-f"]

    calls.clear()

    def failing_create(argv, env=None, timeout=None):
        calls.append(list(argv))
        if argv[:2] == ["docker", "create"]:
            return _R(rc=1, err="no daemon")
        return _R()

    monkeypatch.setattr(C, "_run", failing_create)
    with pytest.raises(RuntimeError, match="docker create failed"):
        C.run_container(p, w, patch, "hi", 10, _provider())
    assert not any(c[:3] == ["docker", "rm", "-f"] for c in calls)


def test_cleanup_stale_only_removes_our_labelled_stopped_containers(monkeypatch):
    calls = []

    def fake_run(argv, env=None, timeout=None):
        calls.append(list(argv))
        if argv[:2] == ["docker", "ps"]:
            return _R(out="id-1\nid-2\n")
        return _R()

    monkeypatch.setattr(C, "_run", fake_run)
    C.cleanup_stale()
    ps_calls = [c for c in calls if c[:2] == ["docker", "ps"]]
    assert len(ps_calls) == 6  # 3 statuses x (agent containers + relay sidecars)
    for c in ps_calls:
        assert ("label=bench.kind=dsh-bench-sandbox" in c
                or "label=bench.kind=dsh-bench-relay" in c)
        assert any(x.startswith("status=") for x in c)
    removals = [c for c in calls if c[:3] == ["docker", "rm", "-f"]]
    assert removals == [["docker", "rm", "-f", "id-1"], ["docker", "rm", "-f", "id-2"]] * 6


def test_create_args_isolated_network_attaches_only_given_network(tmp_path):
    w = _work(tmp_path)
    args = C.create_args("dsh-bench-test", w, "do it", _provider(), network="dsh-net-abc")
    i = args.index("--network")
    assert args[i + 1] == "dsh-net-abc"
    assert args.count("--network") == 1
    assert args.count("--mount") == 1
    assert "type=bind,source=" in args[args.index("--mount") + 1]
    assert args[-2] == "--json"


def test_ensure_image_skips_build_when_present_and_reports_failure(monkeypatch):
    calls = []
    monkeypatch.setattr(C, "_run", lambda *a, **k: (calls.append(a[0]), _R())[1])
    C.ensure_image()
    assert calls == [["docker", "image", "inspect", C.IMAGE]]
    calls.clear()

    class BadBuild:
        returncode = 1
        stdout = ""
        stderr = "build failed"

    monkeypatch.setattr(C, "_run", lambda *a, **k: _R(rc=1))
    monkeypatch.setattr(C.subprocess, "run", lambda *a, **k: BadBuild())
    with pytest.raises(RuntimeError, match="building sandbox image failed: build failed"):
        C.ensure_image()

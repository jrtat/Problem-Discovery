# -*- coding: utf-8 -*-
"""Unit tests for the read-only local-file sandbox profile (no Docker)."""
from __future__ import annotations

import json
import types

import pytest

import bench_core.container as C
from bench_core.contract import SandboxProfile
from bench_core.sandbox import profile_for, sandbox_system_note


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
    (w / "out").mkdir(parents=True)
    (w / "predictions").mkdir()
    (w / "input.txt").write_text("secret", encoding="utf-8")
    return w


def test_sandbox_create_args_hard_mounts_and_limits(tmp_path):
    w = _work(tmp_path)
    home = tmp_path / "home"
    home.mkdir()
    patch = tmp_path / "patch.yml"
    patch.write_text("- id: x\n", encoding="utf-8")
    prof = SandboxProfile(name="test_v1", writable_paths=("out",), scratch_size="512m",
                          pids_limit=128, memory="2g", cpus="2", user="1000:1000")
    args = C.create_args("dsh-bench-test", w, "do it", _provider(), sandbox=prof,
                         patch_path=patch, home_dir=home)
    flat = " ".join(args)
    assert args[:2] == ["docker", "create"]
    assert "--read-only" in args
    assert "--cap-drop" in args and "ALL" in args
    assert "--security-opt" in args and "no-new-privileges:true" in args
    assert "--user" in args and "1000:1000" in args
    assert "--pids-limit" in args and "128" in args
    assert "--memory" in args and "2g" in args
    assert "--cpus" in args and "2" in args
    mounts = [args[i + 1] for i, a in enumerate(args) if a == "--mount"]
    ws = [m for m in mounts if "target=/workspace," in m or m.endswith("target=/workspace")]
    assert len(ws) == 1 and "readonly" in ws[0] and str(w.resolve()) in ws[0]
    out = [m for m in mounts if "target=/workspace/out" in m]
    assert len(out) == 1 and "readonly" not in out[0] and str((w / "out").resolve()) in out[0]
    patchm = [m for m in mounts if "target=/dsh/artifacts/patch.yml" in m]
    assert len(patchm) == 1 and "readonly" in patchm[0] and str(patch.resolve()) in patchm[0]
    homem = [m for m in mounts if m.endswith("target=/dsh/home")]
    assert not homem  # hardened default uses a tmpfs owned by uid1000
    tmp = [args[i + 1] for i, a in enumerate(args) if a == "--tmpfs"]
    assert any("/tmp:rw" in x and "size=512m" in x and "mode=1777" in x for x in tmp)
    assert any("/dsh/home:rw" in x and "size=512m" in x and "uid=1000" in x and "mode=0700" in x for x in tmp)
    sm = [m for m in mounts if "target=/dsh/home/sessions" in m]
    assert len(sm) == 1 and "readonly" not in sm[0] and str((home / "sessions").resolve()) in sm[0]
    assert "HOME=/tmp" in args and "DSH_HOME=/dsh/home" in args
    assert args[-2:] == ["--json", "do it"]
    assert "/workspace" in flat


def test_sandbox_rejects_path_escape(tmp_path):
    w = _work(tmp_path)
    prof = SandboxProfile(name="bad", writable_paths=("../escape",))
    with pytest.raises(ValueError):
        C.create_args("n", w, "p", _provider(), sandbox=prof,
                      patch_path=tmp_path / "p.yml", home_dir=tmp_path)


def test_sandbox_run_container_selectively_copies_sessions_from_tmpfs_home(monkeypatch, tmp_path):
    calls = []
    p = _paths(tmp_path)
    w = _work(tmp_path)
    patch = p.artifacts / "patch.yml"
    patch.write_text("- id: x\n", encoding="utf-8")

    def fake_run(argv, env=None, timeout=None):
        calls.append(list(argv))
        return _R()

    class Proc:
        returncode = 0
        def wait(self, timeout=None):
            return 0

    monkeypatch.setattr(C, "_run", fake_run)
    popens = []
    monkeypatch.setattr(C.subprocess, "Popen", lambda *a, **k: (popens.append(a[0]), Proc())[1])
    prof = profile_for("case1")
    code, timed_out = C.run_container(p, w, patch, "hi", 30, _provider(), env={"PATH": "x"},
                                      sandbox=prof)
    assert code == 0 and timed_out is False
    assert any(c[:3] == ["docker", "start", "-a"] for c in popens)
    cps = [c for c in calls if c[:2] == ["docker", "cp"]]
    assert not cps  # sessions are persisted by the nested host bind
    assert calls[-1][:3] == ["docker", "rm", "-f"]
    assert p.evidence["sessions"] == "ok" and p.evidence.get("transport") == "bind-sessions-tmpfs-home"
    assert (p.home / "sessions").is_dir()
    assert (p.artifacts / "evidence_capture.json").is_file()
    create = next(c for c in calls if c[:2] == ["docker", "create"])
    flat = " ".join(create)
    assert "--read-only" in create and "type=bind,source=" in flat
    assert "target=/workspace/predictions" in flat
    assert "mknod" not in create  # no extra capability


def test_profiles_only_local_cases_and_notes():
    for c, wp in (("case1", "predictions"), ("case8", "out"), ("case10", "out"), ("case7", None)):
        pr = profile_for(c)
        assert pr.input_readonly and pr.root_readonly and pr.audit
        assert pr.user == "1000:1000"
        if wp:
            assert pr.writable_paths == (wp,)
        else:
            assert pr.writable_paths == ()
        note = sandbox_system_note(pr)
        assert "/workspace" in note and "/tmp" in note and pr.name in note
    for excluded in ("case4", "case5", "case11", "case14", "case12"):
        with pytest.raises(KeyError):
            profile_for(excluded)

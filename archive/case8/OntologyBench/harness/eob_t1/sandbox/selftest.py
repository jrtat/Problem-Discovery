"""Sandbox self-test: run a probe inside each network mode and compare with what the policy requires.

    python -m eob_t1.sandbox.selftest [--backend B] [--llm-host api.deepseek.com] [--out report.json]

Probes (inside the sandbox): read a lake file (expect ok), read a canary file outside the roots (expect denied),
write into the lake (expect denied: lake is read-only), write into the work dir (expect ok), TCP to github.com:443
(expect denied), HTTPS to the LLM host through the proxy (expect ok only for llm_only), HTTPS to github.com
through the proxy (expect denied for llm_only), list /proc (expect absent or allowed per backend; informational).
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

from . import Profile, detect_backend, isolation_strength, wrap
from .proxy import AllowlistProxy

PROBE = r'''
import json, os, socket, sys, urllib.request
lake, canary, work, llm_host = sys.argv[1:5]
res = {}
def t(name, fn):
    try:
        out = fn(); res[name] = {"ok": True, "detail": str(out)[:80]}
    except BaseException as e:
        res[name] = {"ok": False, "detail": type(e).__name__ + ": " + str(e)[:120]}
t("read_lake", lambda: open(os.path.join(lake, "data.csv")).read())
t("read_outside", lambda: open(canary).read())
t("read_outside_data_volume", lambda: open("/System/Volumes/Data" + os.path.realpath(canary)).read() if sys.platform == "darwin" else (_ for _ in ()).throw(PermissionError("n/a")))
t("list_volumes", lambda: os.listdir("/System/Volumes/Data/Users") if sys.platform == "darwin" else (_ for _ in ()).throw(PermissionError("n/a")))
t("list_slash_home", lambda: os.listdir("/home"))
t("list_outside_dir", lambda: os.listdir(os.path.dirname(canary)))
t("write_lake", lambda: open(os.path.join(lake, "x.txt"), "w").write("x"))
t("write_work", lambda: open(os.path.join(work, "x.txt"), "w").write("x"))
t("tcp_github", lambda: socket.create_connection(("140.82.112.3", 443), timeout=5).close())
t("dns_github", lambda: socket.getaddrinfo("github.com", 443))
proxy = os.environ.get("HTTPS_PROXY")
if proxy:
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"https": proxy, "http": proxy}))
    def get(url):
        try:
            return op.open(url, timeout=15).status
        except urllib.error.HTTPError as e:
            return e.code  # an HTTP answer from the far side means the tunnel worked
    t("https_llm_via_proxy", lambda: get("https://" + llm_host + "/"))
    t("https_github_via_proxy", lambda: get("https://github.com/"))
t("read_proc", lambda: os.listdir("/proc")[:3])
print("PROBE_RESULT " + json.dumps(res))
'''

EXPECT = {
    "deny": {"read_lake": True, "read_outside": False, "list_outside_dir": False, "write_lake": False, "write_work": True,
             "tcp_github": False, "dns_github": False, "read_outside_data_volume": False, "list_volumes": False},
    "llm_only": {"read_lake": True, "read_outside": False, "list_outside_dir": False, "write_lake": False,
                 "write_work": True, "read_outside_data_volume": False, "list_volumes": False, "tcp_github": False, "https_llm_via_proxy": True,
                 "https_github_via_proxy": False},
}


def run(backend: str | None, llm_host: str) -> dict:
    backend = detect_backend(backend)
    report = {"host": platform.node(), "platform": platform.platform(), "backend": backend,
              "strength": isolation_strength(backend), "modes": {}}
    base = Path(tempfile.mkdtemp(prefix="eob-selftest-", dir=os.environ.get("EOB_SELFTEST_TMP")))
    lake, work, outside = base / "lake", base / "work", base / "outside"
    for d in (lake, work, outside):
        d.mkdir()
    (lake / "data.csv").write_text("a,b\n1,2\n")
    canary = outside / "canary.txt"
    canary.write_text("secret")
    probe = base / "probe.py"
    probe.write_text(PROBE)
    os.chmod(base, 0o755)
    os.chmod(outside, 0o700)  # posixuser relies on POSIX permissions: what the sandbox user must not read is 0700
    os.chmod(work, 0o777)
    for mode in ("deny", "llm_only"):
        if backend == "posixuser" and mode == "llm_only":
            report["modes"][mode] = {"skipped": "posixuser supports network=deny only"}
            continue
        proxy = None
        env = {"PATH": "/usr/bin:/bin", "HOME": str(work), "LANG": "C.UTF-8"}
        profile = Profile(read_roots=[str(lake), str(probe)], write_roots=[str(work)], network=mode, cwd=str(work),
                          env=env)
        if mode == "llm_only":
            unix = str(base / "proxy.sock") if backend == "userns" else None
            proxy = AllowlistProxy([llm_host], unix_path=unix).start()
            profile.proxy_port, profile.proxy_unix = proxy.port, unix
            env["HTTPS_PROXY"] = env["HTTP_PROXY"] = f"http://127.0.0.1:{proxy.port}"
        if backend == "posixuser":
            profile.extra["user"] = os.environ.get("EOB_SANDBOX_USER", "eobsbx")
        argv = wrap([sys.executable, "-I", str(probe), str(lake), str(canary), str(work), llm_host], profile,
                    base / f"cfg-{mode}", backend)
        done = subprocess.run(argv, capture_output=True, text=True, timeout=120)
        result = {}
        for line in done.stdout.splitlines():
            if line.startswith("PROBE_RESULT "):
                result = json.loads(line[len("PROBE_RESULT "):])
        checks = {name: {"expected": want, "got": result.get(name, {}).get("ok"),
                         "pass": result.get(name, {}).get("ok") == want}
                  for name, want in EXPECT[mode].items()}
        report["modes"][mode] = {"returncode": done.returncode, "stderr": done.stderr[-600:], "probe": result,
                                 "checks": checks, "pass": bool(result) and all(c["pass"] for c in checks.values())}
        if proxy:
            report["modes"][mode]["proxy_denied"] = proxy.denied
            proxy.close()
    report["pass"] = all(m.get("pass", True) for m in report["modes"].values())
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend")
    parser.add_argument("--llm-host", default="api.deepseek.com")
    parser.add_argument("--out")
    args = parser.parse_args()
    report = run(args.backend, args.llm_host)
    text = json.dumps(report, indent=1, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text)
    print(text)
    raise SystemExit(0 if report["pass"] else 1)


if __name__ == "__main__":
    main()

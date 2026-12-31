"""NVIDIA auto-ontology without Docker: naive DuckDB import of the unit -> ingest -> semantic compilation -> Ossie.

Datasets: bi-bench, fdabench, relbench (not kramabench, by decision). Per run:
1. lake_to_duckdb.py builds <run>/input/<unit>.duckdb (no keys, no views, no query history).
2. A fresh Postgres database ao_<run hash> on the local server (scripts/pg.sh), migrated with alembic.
3. ao_driver.py runs inside the eob-t1 sandbox with network=llm_only: reads only the runtime, the vendored backend,
   its environment and the DuckDB file; writes only the run directory; reaches only the allowlisting proxy (model,
   embedding and rerank hosts) and 127.0.0.1:<pg port>. DuckDB connections have enable_external_access=false.
4. The exported Ossie documents are converted to the EOB layout; the Postgres database is dropped.
Embedding and rerank models are fixed for every configuration (config/models.yaml: auto_ontology); the tested model
fills the reasoning and non-reasoning roles.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from .. import models
from ..convert.ossie_to_eob import convert
from ..sandbox import Profile, python_roots, wrap
from ..sandbox.proxy import AllowlistProxy
from .agent_cli import run_cli, valid, validate
from .base import Method, RunResult, RunSpec

HERE = Path(__file__).resolve().parent


class AutoOntology(Method):
    name = "auto_ontology"
    datasets = {"bi-bench", "fdabench", "relbench", "kramabench", "test"}

    def run(self, spec: RunSpec) -> RunResult:
        home, opts = spec.home, spec.options
        python = home / "envs" / "auto-ontology" / "bin" / "python"
        vendor = home / "vendor" / "auto-ontology"
        pg_bin = home / "envs" / "pg" / "bin"
        if not python.exists() or not (pg_bin / "psql").exists():
            return RunResult("failed", "auto-ontology env missing: run scripts/setup_auto_ontology.sh")
        port = int(os.environ.get("EOB_PG_PORT", "55432"))
        fam = models.family(spec.model)
        fixed = models.auto_ontology_fixed()
        raw, inp, scratch = spec.out / "raw", spec.out / "input", spec.out / "scratch"
        for d in (raw, inp, scratch / "home", scratch / "tmp"):
            d.mkdir(parents=True, exist_ok=True)

        # 1. naive import
        db = inp / f"{spec.unit.replace('-', '_')}.duckdb"
        tables_json = spec.out / "input_tables.json"
        done = subprocess.run([str(python), str(HERE / "lake_to_duckdb.py"), str(spec.unit_lake), str(db),
                               str(tables_json)], capture_output=True, text=True)
        if done.returncode != 0:
            return RunResult("failed", f"duckdb import failed: {done.stderr[-800:]}")

        # 2. per-run Postgres database. Server start, database creation and the alembic migration (which runs
        # ALTER ROLE on the shared server) are serialised across concurrent runs.
        lock = open(home / "pg-setup.lock", "w")
        fcntl.flock(lock, fcntl.LOCK_EX)
        bash_env = {**os.environ, "EOB_T1_HOME": str(home)}
        subprocess.run(["bash", str(Path(__file__).resolve().parents[2] / "scripts" / "pg.sh"), "start"],
                       env=bash_env, check=True, capture_output=True)
        pgdb = "ao_" + hashlib.sha1(str(spec.out).encode()).hexdigest()[:10]
        psql = [str(pg_bin / "psql"), "-h", "127.0.0.1", "-p", str(port), "-U", "postgres", "-q"]
        subprocess.run(psql + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {pgdb}"], check=True)
        subprocess.run(psql + ["-d", "postgres", "-c", f"CREATE DATABASE {pgdb}"], check=True)
        subprocess.run(psql + ["-d", pgdb, "-c", "CREATE EXTENSION IF NOT EXISTS vector"], check=True)
        env = {"PATH": f"{python.parent}:/usr/bin:/bin", "HOME": str(scratch / "home"), "TMPDIR": str(scratch / "tmp"),
               "LANG": "C.UTF-8", "POSTGRES_HOST": "127.0.0.1", "POSTGRES_PORT": str(port),
               "POSTGRES_USER": "postgres", "POSTGRES_PASSWORD": "local", "POSTGRES_DATABASE": pgdb,
               "PYTHONDONTWRITEBYTECODE": "1"}
        done = subprocess.run([str(python.parent / "alembic"), "upgrade", "head"], cwd=vendor, env=env,
                              capture_output=True, text=True)
        lock.close()  # releases the lock
        if done.returncode != 0:
            return RunResult("failed", f"alembic failed: {done.stderr[-800:]}")

        # 3. model roles (keys only in the process environment, never on disk)
        key = os.environ.get(fam["api_key_env"], "stub" if spec.model == "stub" else "")
        chat = {"ENDPOINT": fam["base_url"], "MODEL": f"openai/{fam['model']}", "API_KEY": key}
        for role in ("REASONING", "NON_REASONING", "DEFAULT_MODELS"):
            env.update({f"{role}_{k}": v for k, v in chat.items()})
        if spec.model == "stub":  # no NVIDIA key in smoke tests: the stub also serves embeddings and rerank
            embed = {"ENDPOINT": fam["base_url"], "MODEL": "stub-embed", "API_KEY": "stub"}
            rerank = {"ENDPOINT": fam["base_url"] + "/ranking", "MODEL": "stub-rerank", "API_KEY": "stub"}
        else:
            e, r = fixed["embed"], fixed["rerank"]
            # self-hosted embed / rerank (config/models.yaml) need no key; a placeholder keeps the clients sending one
            embed = {"ENDPOINT": e["base_url"], "MODEL": e["model"], "API_KEY": os.environ.get(e["api_key_env"], "local")}
            rerank = {"ENDPOINT": r["endpoint"], "MODEL": r["model"], "API_KEY": os.environ.get(r["api_key_env"], "local")}
        env.update({f"EMBED_{k}": v for k, v in embed.items()})
        env.update({f"RERANK_{k}": v for k, v in rerank.items()})
        env["CONNECTION_STRINGS"] = f"duckdb://{db}"

        hosts = sorted({urlsplit(u).hostname for u in (chat["ENDPOINT"], embed["ENDPOINT"], rerank["ENDPOINT"])
                        if urlsplit(u).hostname})
        proxy = AllowlistProxy(hosts).start()
        env.update({"HTTPS_PROXY": f"http://127.0.0.1:{proxy.port}", "HTTP_PROXY": f"http://127.0.0.1:{proxy.port}",
                    "NO_PROXY": "", "no_proxy": ""})
        reads = [str(vendor), str(python.parent.parent), *python_roots(str(python)), str(inp),
                 str(HERE / "ao_driver.py")]
        profile = Profile(read_roots=reads, write_roots=[str(raw), str(scratch)], network="llm_only",
                          proxy_port=proxy.port, local_ports=[port], cwd=str(vendor))
        argv = wrap([str(python), str(HERE / "ao_driver.py"), str(db), str(raw)], profile, scratch / "sandbox")
        try:
            with open(raw / "stdout.log", "w") as out, open(raw / "stderr.log", "w") as err:  # timeout: kill the group
                code, timed_out = run_cli(argv, vendor, env, out, err, int(opts.get("timeout", 6 * 3600)))
        finally:
            proxy.close()
            (spec.out / "proxy.json").write_text(json.dumps({"allowed_hosts": hosts, "denied": proxy.denied[:200]}))
            if not opts.get("keep_db"):
                subprocess.run(psql + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {pgdb}"])
        if timed_out:
            return RunResult("timeout", "wall-clock limit reached")
        if code != 0:
            return RunResult("failed", f"driver exit {code}: {(raw / 'stderr.log').read_text()[-1500:]}")

        # 4. convert
        ossie = raw / "ossie"
        found = {k: next(iter(sorted(ossie.glob(f"*{k}*.yaml"))), None) for k in ("semantic", "ontology", "mapping")}
        if not all(found.values()):
            return RunResult("failed", f"export incomplete: {sorted(p.name for p in ossie.glob('*'))}")
        imported = json.loads(tables_json.read_text())
        sources = {table: {"source_kind": "table", "raw": {"path": rel, "table": table},
                           "parse": {"loader": "duckdb default (naive import)"}}
                   for rel, table in imported["tables"].items()}
        report = convert(found["semantic"], found["ontology"], found["mapping"], spec.out / "eob", spec.prefix,
                         spec.dataset, spec.unit, f"auto_ontology:{fam['model']}", sources=sources)
        driver = json.loads((raw / "driver.json").read_text())
        report["input_tables"] = json.loads(tables_json.read_text())
        report["connector_metadata"] = driver.get("connector_metadata")
        usage = driver.get("llm_usage") or {}
        report["check_eob"], report["ossie"] = validate(spec, spec.out / "eob")
        status = "ok" if valid(report["check_eob"], report["ossie"]) else "format_error"
        return RunResult(status, f"compiled {driver.get('tables_compiled')} tables; llm errors {usage.get('errors')}; "
                         f"{report['check_eob']}", usage=usage, convert=report)

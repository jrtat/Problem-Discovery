"""Runs inside the auto-ontology environment (and inside the eob-t1 sandbox): ingest -> compile -> export Ossie.

    python ao_driver.py <duckdb file> <out dir>

Stdlib + auto-ontology only. Every DuckDB connection is opened with enable_external_access=false, so SQL that the
model writes cannot read files outside the database or reach the network through DuckDB.
"""
from __future__ import annotations

import io
import json
import logging
import sys
import threading
import time
import zipfile
from pathlib import Path

import duckdb

_connect = duckdb.connect


def _guarded_connect(database=":memory:", read_only=False, config=None, **kwargs):
    config = dict(config or {})
    config["enable_external_access"] = False
    config.setdefault("autoinstall_known_extensions", False)
    config.setdefault("autoload_known_extensions", False)
    return _connect(database=database, read_only=read_only, config=config, **kwargs)


duckdb.connect = _guarded_connect


def _prefix_embed_text() -> None:
    """The self-hosted vLLM embedding endpoint ignores input_type: have auto-ontology put the query: / passage:
    prefix into the text, as it does for its own nvfp4 deployment (auto_ontology.utils.embedding)."""
    from auto_ontology.utils import embedding
    embedding._TEXT_PREFIXED_MODELS = (*embedding._TEXT_PREFIXED_MODELS, "nvidia/nemotron-3.5-embed-1b")


USAGE = {"calls": 0, "errors": 0, "input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}
_lock = threading.Lock()


def _patch_llm_client() -> None:
    """auto-ontology sends `openai/<model>` as the model id (its own gateway expects that); an OpenAI-compatible
    endpoint wants the bare id. Also count calls, errors and tokens per client (auto-ontology does not record them)."""
    from langchain_core.callbacks import BaseCallbackHandler
    from auto_ontology.utils import llm_invoke

    class Counter(BaseCallbackHandler):
        def on_llm_end(self, response, **kwargs):
            with _lock:
                USAGE["calls"] += 1
                for gens in response.generations:
                    for gen in gens:
                        meta = getattr(getattr(gen, "message", None), "usage_metadata", None) or {}
                        USAGE["input_tokens"] += meta.get("input_tokens", 0)
                        USAGE["output_tokens"] += meta.get("output_tokens", 0)
                        USAGE["reasoning_tokens"] += (meta.get("output_token_details") or {}).get("reasoning", 0)

        def on_llm_error(self, error, **kwargs):
            with _lock:
                USAGE["errors"] += 1

    build = llm_invoke._build_client

    def _build(*, model, **kwargs):
        client = build(model=model, **kwargs)
        if model.startswith("openai/"):
            client.model_name = model.removeprefix("openai/")
        client.callbacks = [Counter()]
        return client

    llm_invoke._build_client = _build


def main() -> None:
    db_path, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    _prefix_embed_text()
    _patch_llm_client()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s: %(message)s",
                        handlers=[logging.FileHandler(out / "auto-ontology.log"), logging.StreamHandler()])
    from auto_ontology.connectors.registry import create_connector
    from auto_ontology.ingestion_service.ingest import run_ingest
    from auto_ontology.semantic.compile import run_semantic_compilation
    from auto_ontology.server.model_interchange.schemas import ExportRequest, ModelFormat
    from auto_ontology.server.model_interchange.service import export_model, export_ossie_documents

    # Fail fast (status failed, rerun later) when the chat endpoint does not answer, instead of compiling without it.
    from auto_ontology.utils.llm_invoke import get_llm_client
    get_llm_client(max_tokens=64).invoke("Reply with: OK")
    timings = {}
    started = time.monotonic()
    connector = create_connector(f"duckdb://{db_path}")
    database = connector.database_name
    # The DuckDB connector reports no primary or foreign keys and has no query history (checked here, recorded).
    leaks = {"pks": len(connector.get_pks()), "fks": len(connector.get_fks()), "queries": len(connector.get_queries())}
    run_ingest(connector)
    timings["ingest"] = round(time.monotonic() - started, 1)
    tables = run_semantic_compilation(database)
    timings["compile"] = round(time.monotonic() - started - timings["ingest"], 1)
    request = ExportRequest(databases=[], format=ModelFormat.OSSIE, include_ontology=True)  # one database per run store
    with zipfile.ZipFile(io.BytesIO(export_ossie_documents(request))) as archive:
        names = archive.namelist()
        archive.extractall(out / "ossie")
    (out / "auto-ontology-model.yaml").write_text(export_model(ExportRequest(databases=[])))
    (out / "driver.json").write_text(json.dumps({"database": database, "tables_compiled": tables, "files": names,
                                                 "connector_metadata": leaks, "timings": timings, "llm_usage": USAGE}, indent=1))
    print("DRIVER_DONE", json.dumps({"files": names, "tables": tables}))


if __name__ == "__main__":
    main()

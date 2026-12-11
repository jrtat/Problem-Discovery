"""Model family profiles (config/models.yaml) resolved against environment variables."""
from __future__ import annotations

import os
from pathlib import Path

import yaml

CONFIG = Path(os.environ.get("EOB_MODELS_CONFIG", Path(__file__).resolve().parent.parent / "config" / "models.yaml"))


def load() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def family(name: str) -> dict:
    config = load()["families"][name]
    upper = name.upper()
    resolved = dict(config)
    resolved["name"] = name
    resolved["model"] = os.environ.get(f"EOB_MODEL_{upper}", config["model"])
    base = (
        (os.environ.get(config["base_url_env"], "") if config.get("base_url_env") else "")
        or os.environ.get("OPENAI_BASE_URL", "")
        or config.get("base_url", "")
    )
    resolved["base_url"] = (base or "").rstrip("/")
    key_env = config.get("api_key_env", "OPENAI_API_KEY")
    has_key = bool(os.environ.get(key_env)) or bool(os.environ.get("OPENAI_API_KEY"))
    resolved["key_present"] = name == "stub" or (has_key and bool(resolved["base_url"]))
    return resolved


def auto_ontology_fixed() -> dict:
    ao = load()["auto_ontology"]
    embed = dict(ao["embed"])
    rerank = dict(ao["rerank"])
    embed["base_url"] = os.environ.get("EOB_EMBED_BASE_URL", embed["base_url"])
    embed["model"] = os.environ.get("EOB_EMBED_MODEL", embed["model"])
    rerank["endpoint"] = os.environ.get("EOB_RERANK_ENDPOINT", rerank["endpoint"])
    rerank["model"] = os.environ.get("EOB_RERANK_MODEL", rerank["model"])
    return {"embed": embed, "rerank": rerank}

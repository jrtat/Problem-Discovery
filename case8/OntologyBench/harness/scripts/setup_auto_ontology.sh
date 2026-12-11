#!/usr/bin/env bash
# auto-ontology without Docker: Postgres + pgvector from conda-forge (micromamba, into $EOB_T1_HOME), the backend
# with uv (vendored copy, never the upstream clone), schema by alembic.
#   EOB_T1_HOME=<dir> AO_SRC=<path to auto-ontology clone> bash scripts/setup_auto_ontology.sh
# Writes only under $EOB_T1_HOME. Postgres listens on 127.0.0.1:${EOB_PG_PORT:-55432} with trust auth (local only).
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
: "${EOB_T1_HOME:?set EOB_T1_HOME}"
: "${AO_SRC:?set AO_SRC}"
H=$EOB_T1_HOME
PORT=${EOB_PG_PORT:-55432}
export UV_CACHE_DIR="${UV_CACHE_DIR:-$H/cache/uv}" UV_PYTHON_INSTALL_DIR="${UV_PYTHON_INSTALL_DIR:-$H/python}"
export MAMBA_ROOT_PREFIX="$H/mamba" PATH="$H/bin:$PATH"
mkdir -p "$H/bin" "$H/envs" "$H/vendor" "$H/pg"

# 1. micromamba
if [ ! -x "$H/bin/micromamba" ]; then
  case "$(uname -s)-$(uname -m)" in
    Darwin-arm64) plat=osx-arm64 ;; Darwin-x86_64) plat=osx-64 ;; Linux-x86_64) plat=linux-64 ;;
    Linux-aarch64) plat=linux-aarch64 ;; *) echo "unsupported platform"; exit 1 ;;
  esac
  curl -Ls "https://micro.mamba.pm/api/micromamba/$plat/latest" | tar -xj -C "$H" bin/micromamba
fi

# 2. Postgres + pgvector
if [ ! -x "$H/envs/pg/bin/pg_ctl" ]; then
  micromamba create -y -q -p "$H/envs/pg" -c conda-forge "postgresql=16" pgvector
fi
PG="$H/envs/pg/bin"
if [ ! -f "$H/pg/data/PG_VERSION" ]; then
  "$PG/initdb" -D "$H/pg/data" -U postgres --auth=trust -E UTF8 >/dev/null
fi
bash "$HERE/scripts/pg.sh" start
"$PG/psql" -h 127.0.0.1 -p "$PORT" -U postgres -tc "SELECT 1 FROM pg_database WHERE datname='auto_ontology'" | grep -q 1 \
  || "$PG/createdb" -h 127.0.0.1 -p "$PORT" -U postgres auto_ontology
"$PG/psql" -h 127.0.0.1 -p "$PORT" -U postgres -d auto_ontology -c "CREATE EXTENSION IF NOT EXISTS vector" >/dev/null

# 3. backend (vendored) + schema
rm -rf "$H/vendor/auto-ontology"
rsync -a --exclude .venv --exclude __pycache__ --exclude frontend --exclude .git "$AO_SRC/" "$H/vendor/auto-ontology/"
cd "$H/vendor/auto-ontology"
UV_PROJECT_ENVIRONMENT="$H/envs/auto-ontology" uv sync --locked --compile-bytecode
POSTGRES_HOST=127.0.0.1 POSTGRES_PORT=$PORT POSTGRES_USER=postgres POSTGRES_PASSWORD=local POSTGRES_DATABASE=auto_ontology \
  "$H/envs/auto-ontology/bin/alembic" upgrade head
echo "auto-ontology ready: $H/envs/auto-ontology (Postgres 127.0.0.1:$PORT)"

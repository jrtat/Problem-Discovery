#!/usr/bin/env bash
# Python env for Claude Code / Codex CLI runs: $EOB_T1_HOME/envs/agent (default EOB_T1_HOME = <repo>/.home).
#   bash scripts/setup_cli_env.sh            needs python3 >= 3.11 and access to PyPI
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
EOB_T1_HOME=${EOB_T1_HOME:-$HERE/.home}
ENV="$EOB_T1_HOME/envs/agent"
mkdir -p "$EOB_T1_HOME/envs"
python3 -m venv "$ENV"
"$ENV/bin/pip" install -q --upgrade pip
"$ENV/bin/pip" install -q -r "$HERE/requirements-agent.txt"
"$ENV/bin/python" -c "import pandas, pyarrow, duckdb, openpyxl, yaml, jsonschema; print('agent env ready:', '$ENV')"

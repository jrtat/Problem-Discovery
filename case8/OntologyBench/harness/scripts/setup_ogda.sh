#!/usr/bin/env bash
# Vendor OGDA (ogda-ossie-adapted), apply all OntologyBench patches (sandbox, output cap, responses API,
# model profiles, and Step 2 multi-file/timeout robustness), and create its uv environment.
#
#   EOB_T1_HOME=<dir> OGDA_SRC=<path to ogda-ossie-adapted> bash scripts/setup_ogda.sh
#
# Writes only under $EOB_T1_HOME (vendor/ogda, envs/ogda). Needs uv on PATH.
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
: "${EOB_T1_HOME:?set EOB_T1_HOME}"
: "${OGDA_SRC:?set OGDA_SRC (path to ogda-ossie-adapted)}"
mkdir -p "$EOB_T1_HOME/vendor" "$EOB_T1_HOME/envs"
export UV_CACHE_DIR="${UV_CACHE_DIR:-$EOB_T1_HOME/cache/uv}" UV_PYTHON_INSTALL_DIR="${UV_PYTHON_INSTALL_DIR:-$EOB_T1_HOME/python}"
export PATH="$EOB_T1_HOME/bin:$PATH"
rm -rf "$EOB_T1_HOME/vendor/ogda"
rsync -a --exclude .venv --exclude __pycache__ --exclude .git "$OGDA_SRC/" "$EOB_T1_HOME/vendor/ogda/"
cd "$EOB_T1_HOME/vendor/ogda"
for p in \
  ogda-eob-sandbox.patch \
  ogda-no-output-cap.patch \
  ogda-gpt-responses.patch \
  ogda-model-profiles.patch \
  ogda-step2.patch; do
  if [ -f "$HERE/patches/$p" ]; then
    echo "Applying patch: $p"
    patch -p1 < "$HERE/patches/$p"
  fi
done
UV_PROJECT_ENVIRONMENT="$EOB_T1_HOME/envs/ogda" uv sync --locked --compile-bytecode
echo "OGDA ready: $EOB_T1_HOME/envs/ogda"

#!/usr/bin/env bash
# One-time host setup: uv (into $EOB_T1_HOME/bin) and the OGDA environment. Writes only under $EOB_T1_HOME.
#   EOB_T1_HOME=/data/eob-t1 OGDA_SRC=$EOB_T1_HOME/upstream/ogda-ossie-adapted bash scripts/bootstrap.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
: "${EOB_T1_HOME:?set EOB_T1_HOME}"
mkdir -p "$EOB_T1_HOME/bin"
if ! command -v uv >/dev/null && [ ! -x "$EOB_T1_HOME/bin/uv" ]; then
  curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL="$EOB_T1_HOME/bin" sh
fi
export PATH="$EOB_T1_HOME/bin:$PATH"
bash "$HERE/scripts/setup_ogda.sh"

#!/bin/bash

set -euo pipefail

RETROI_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RETROI_DIR"


source "$RETROI_DIR/.venv/bin/activate"
export RETROI_WEB_MODE=1
export RETROI_WEB_PORT="${RETROI_WEB_PORT:-8550}"

exec python "$RETROI_DIR/main.py"

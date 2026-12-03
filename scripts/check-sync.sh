#!/usr/bin/env bash
# Fail when a project .cursor copy drifts from this toolkit and its chosen packs.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

if [[ $# -ne 1 ]]; then
  echo "uso: scripts/check-sync.sh <raiz>" >&2
  exit 1
fi

exec python3 "$ROOT/scripts/minions_sync.py" check "$@"

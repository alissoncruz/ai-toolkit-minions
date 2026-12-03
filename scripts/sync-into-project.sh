#!/usr/bin/env bash
# Copy this toolkit's core, plus the packs the project chose, into a project root.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

if [[ $# -lt 1 ]]; then
  echo "uso: scripts/sync-into-project.sh <raiz> [--pack <nome>]... [--core-only] [--detect] [--apply]" >&2
  exit 1
fi

exec python3 "$ROOT/scripts/minions_sync.py" sync "$@"

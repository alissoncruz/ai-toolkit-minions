#!/usr/bin/env bash
# Optional pre-commit. The sync copies this file and does not install it into .git/hooks.
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
exec python3 .cursor/hooks/secret-scan.py --staged

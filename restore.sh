#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
command -v python3 >/dev/null || { echo "Install Python 3.10+ and Docker Compose v2 first." >&2; exit 1; }
exec python3 deployment/manage.py restore "$@"

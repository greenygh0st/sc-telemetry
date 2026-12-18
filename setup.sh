#!/usr/bin/env bash
# Creates .venv and installs (or upgrades) everything in requirements.txt. Safe to run again, e.g. after a pull.
set -euo pipefail
cd "$(dirname "$0")"
py=${PYTHON:-python3}
[ -d .venv ] || "$py" -m venv .venv
.venv/bin/pip install --upgrade pip >/dev/null
.venv/bin/pip install --upgrade -r requirements.txt
echo "Ready. Try: .venv/bin/sctelemetry find"

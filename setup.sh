#!/usr/bin/env bash
# Creates .venv and installs everything in requirements.txt. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")"
py=${PYTHON:-python3}
[ -d .venv ] || "$py" -m venv .venv
.venv/bin/pip install --upgrade pip >/dev/null
.venv/bin/pip install -r requirements.txt
echo "Ready. Try: .venv/bin/sctelemetry find"

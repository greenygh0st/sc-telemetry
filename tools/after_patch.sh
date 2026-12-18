#!/usr/bin/env bash
# After a game patch: re-extract the protos, check them, regenerate the stubs, and list strings in the
# executable that look like how the telemetry passphrase is sent (a gRPC header won't be in the protos).
# Usage: tools/after_patch.sh [path/to/StarCitizen.exe]   (default: the PTU path in extract_protos.py)
set -euo pipefail
cd "$(dirname "$0")/.."
py=${PYTHON:-.venv/bin/python}
"$py" tools/extract_protos.py "$@"
"$py" tools/verify_protos.py
PYTHON="$py" tools/generate.sh
exe=${1:-$("$py" -c 'import sys; sys.path.insert(0, "tools"); import extract_protos; print(extract_protos.DEFAULT_EXE)')}
echo
echo "Strings in $(basename "$exe") that may relate to the passphrase:"
if command -v strings >/dev/null; then
  strings -n 6 "$exe" | grep -iE 'passphrase|x-telemetry|authorization|telemetry[-_.]?(key|token|auth)' | sort -u | head -60
else
  echo "(install binutils for 'strings' to see these)"
fi
echo
echo "Done. Commit proto/ and sctelemetry/gen/ if they changed: git status"

#!/usr/bin/env bash
# Regenerate the Python gRPC stubs in sctelemetry/gen from proto/.
set -euo pipefail
cd "$(dirname "$0")/.."
py=${PYTHON:-.venv/bin/python}
rm -rf sctelemetry/gen
mkdir -p sctelemetry/gen
"$py" -m grpc_tools.protoc -Iproto \
  --python_out=sctelemetry/gen --pyi_out=sctelemetry/gen --grpc_python_out=sctelemetry/gen \
  proto/sc/game/telemetry/v1/types.proto proto/sc/game/telemetry/v1/api.proto
echo "stubs written to sctelemetry/gen"

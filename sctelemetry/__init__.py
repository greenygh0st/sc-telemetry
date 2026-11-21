"""Client for Star Citizen's local game telemetry gRPC service (sc.game.telemetry.v1)."""

import sys
from pathlib import Path

# protoc emits absolute imports (`from sc.game.telemetry.v1 import types_pb2`),
# so the generated tree has to be importable as a top-level package.
_GEN = str(Path(__file__).resolve().parent / "gen")
if _GEN not in sys.path:
    sys.path.insert(0, _GEN)

from sc.game.telemetry.v1 import api_pb2, api_pb2_grpc, types_pb2  # noqa: E402

from .client import TelemetryClient  # noqa: E402
from .discovery import find_server_address  # noqa: E402

__all__ = ["TelemetryClient", "find_server_address", "api_pb2", "api_pb2_grpc", "types_pb2"]

"""Check that proto/*.proto recompiles to the same descriptors extracted from the game.

Usage: python tools/verify_protos.py
"""

import _venv  # noqa: F401  (switches to .venv's Python)

import subprocess
import sys
import tempfile
from pathlib import Path

from google.protobuf import descriptor_pb2, text_format

ROOT = Path(__file__).resolve().parent.parent
FILES = ["sc/game/telemetry/v1/types.proto", "sc/game/telemetry/v1/api.proto"]


def normalize(msg):
    """Drop fields protoc fills in or the game strips, so only the schema is compared."""
    for field, value in list(msg.ListFields()):
        if field.name in ("json_name", "source_code_info"):
            msg.ClearField(field.name)
        elif field.name == "options" and not value.ListFields():
            msg.ClearField(field.name)
        elif field.message_type is not None:
            items = value if field.is_repeated else [value]
            for item in items:
                normalize(item)


def load(path):
    fds = descriptor_pb2.FileDescriptorSet()
    fds.ParseFromString(Path(path).read_bytes())
    out = {}
    for f in fds.file:
        normalize(f)
        out[f.name] = f
    return out


def main():
    with tempfile.TemporaryDirectory() as tmp:
        rebuilt = Path(tmp) / "rebuilt.desc"
        subprocess.run(
            [sys.executable, "-m", "grpc_tools.protoc", f"-I{ROOT / 'proto'}",
             f"--descriptor_set_out={rebuilt}", *FILES],
            check=True,
        )
        original, compiled = load(ROOT / "proto/telemetry.desc"), load(rebuilt)
    ok = True
    for name in FILES:
        same = text_format.MessageToString(original[name]) == text_format.MessageToString(compiled[name])
        ok &= same
        print(f"{name}: {'identical' if same else 'DIFFERS'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

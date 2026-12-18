"""Run the tool with the repo's .venv Python when it was started with another one (e.g. plain `python`).

Import this before any third-party import. If .venv is missing, it says to run ./setup.sh.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"
VENV_PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

if Path(sys.prefix).resolve() != VENV.resolve():
    if VENV_PY.exists():
        os.execv(str(VENV_PY), [str(VENV_PY), *sys.argv])
    try:
        import google.protobuf  # noqa: F401  (already installed some other way: carry on)
    except ImportError:
        sys.exit(f"Missing packages. Run {ROOT / 'setup.sh'} first (it creates .venv and installs requirements.txt).")

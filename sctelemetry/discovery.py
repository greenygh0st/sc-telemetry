"""Find the telemetry server address from the game's Game.log.

When the local services server starts, the game logs
"Local services server is running on <address>" (or "... listens on <address>: ..."
when bound for LAN access).
"""

import re
from pathlib import Path

GAME_ROOT = Path.home() / (
    "Games/star-citizen/drive_c/Program Files/Roberts Space Industries/StarCitizen"
)
CHANNELS = ("PTU", "LIVE", "EPTU", "TECH-PREVIEW")

_LINE = re.compile(r"Local services server (?:is running on|listens on)\s+(\S+?)[:,]?(?:\s|$)")
_STOPPED = "Local services server stopped"


def game_logs(root: Path = GAME_ROOT) -> list[Path]:
    """Game.log files that exist, most recently written first."""
    logs = [root / ch / "Game.log" for ch in CHANNELS]
    return sorted((p for p in logs if p.is_file()), key=lambda p: p.stat().st_mtime, reverse=True)


def address_from_log(path: Path) -> str | None:
    """Last address the server reported in this log, or None if it isn't running."""
    address = None
    with path.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            if _STOPPED in line:
                address = None
            elif m := _LINE.search(line):
                address = m.group(1)
    if address and address.startswith(("0.0.0.0:", "[::]:")):
        # bound to all interfaces; connect over loopback
        address = "127.0.0.1:" + address.rsplit(":", 1)[1]
    return address


def find_server_address(root: Path = GAME_ROOT) -> tuple[str, Path] | None:
    for log in game_logs(root):
        if address := address_from_log(log):
            return address, log
    return None

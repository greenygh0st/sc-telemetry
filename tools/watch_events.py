"""Watch the telemetry stream for game events and actor state changes.

Logs every GameEvent, locomotion/seat changes, and health changes. Reconnects
if the game restarts. Stops `--after` seconds after the first event of type
`--until` (e.g. ACTOR_DOWNED), or after `--timeout` seconds overall.

Usage: python tools/watch_events.py [--until ACTOR_DOWNED] [--after 30] [--timeout 2700]
"""

import _venv  # noqa: F401  (switches to .venv's Python)

import argparse
import sys
import time
from datetime import datetime

import grpc

from sctelemetry import TelemetryClient, find_server_address, types_pb2 as t


def now():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def log(msg):
    print(f"{now()}  {msg}", flush=True)


def event_name(value):
    return t.GameEvent.GameEventType.Name(value).removeprefix("GAME_EVENT_TYPE_")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--until", default="ACTOR_DOWNED", help="event type that ends the watch")
    ap.add_argument("--after", type=float, default=30, help="keep watching this long after --until fires")
    ap.add_argument("--timeout", type=float, default=2700, help="give up after this many seconds")
    args = ap.parse_args()

    start = time.monotonic()
    stop_at = start + args.timeout
    last = {}
    frames = 0

    while time.monotonic() < stop_at:
        found = find_server_address()
        if not found:
            log("no telemetry server in Game.log; retrying in 5 s")
            time.sleep(5)
            continue
        address, _ = found
        log(f"connecting to {address}")
        try:
            with TelemetryClient(address) as client:
                client.wait_ready(timeout=10)
                log("connected; watching")
                for frame in client.stream():
                    frames += 1
                    for e in frame.events.events:
                        name = event_name(e.type)
                        log(f"EVENT {name}")
                        if name == args.until and stop_at > time.monotonic() + args.after:
                            stop_at = time.monotonic() + args.after
                            log(f"got {name}; watching {args.after:.0f} s more")
                    if frame.HasField("actor"):
                        a = frame.actor
                        state = {
                            "locomotion": t.ActorLocomotionState.Name(a.state.locomotion),
                            "seat": a.state.seat_name or "-",
                            "health": round(a.vitals.health.current, 1),
                        }
                        for key, value in state.items():
                            old = last.get(key)
                            if old != value and not (key == "health" and old is not None and abs(old - value) < 1):
                                log(f"{key}: {old} -> {value}")
                                last[key] = value
                    elif last.get("actor") is not False:
                        log("frame without actor section")
                    last["actor"] = frame.HasField("actor")
                    if time.monotonic() >= stop_at:
                        break
        except (grpc.RpcError, grpc.FutureTimeoutError) as e:
            log(f"stream ended: {getattr(e, 'code', lambda: e)()}; rediscovering in 5 s")
            time.sleep(5)
    log(f"done: {frames} frames in {time.monotonic() - start:.0f} s")


if __name__ == "__main__":
    sys.exit(main())

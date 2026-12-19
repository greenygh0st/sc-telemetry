"""sctelemetry: read Star Citizen game telemetry and trigger game actions.

Enable the server in-game first (console):  server.game.telemetry.enabled 1
To allow triggering actions as well:        server.game.telemetry.trigger.actions.enabled 1
"""

import argparse
import json
import sys
import time

import grpc
from google.protobuf.json_format import MessageToDict

from . import TelemetryClient, api_pb2, find_server_address, types_pb2 as t

# Actions that can hurt you if a script fires them by mistake.
DANGEROUS = ("destruct", "eject", "emergency_exit", "suicide")

# The game sends FLT_MAX for instruments with no reading (e.g. altitude inside a hangar).
NO_READING = 3.0e38


def resolve_target(args) -> str:
    if args.target:
        return args.target
    found = find_server_address()
    if not found:
        sys.exit(
            "No running telemetry server found in Game.log.\n"
            "Turn it on in the game console with `server.game.telemetry.enabled 1`, "
            "or pass --target host:port."
        )
    address, log = found
    print(f"# using {address} (from {log})", file=sys.stderr)
    return address


def to_dict(msg) -> dict:
    return MessageToDict(msg, preserving_proto_field_name=True)


def enum_short(enum_type, value: int) -> str:
    """ACTOR_LOCOMOTION_STATE_SEATED -> seated"""
    name = enum_type.Name(value)
    prefix = enum_type.DESCRIPTOR.values[0].name.removesuffix("UNSPECIFIED")
    return name.removeprefix(prefix).lower()


def summary_line(frame: api_pb2.TelemetryStreamResponse) -> str:
    parts = []
    if frame.HasField("actor"):
        a = frame.actor
        v = a.vitals
        parts.append(
            f"hp {v.health.current:.0f}/{v.health.max:.0f} "
            f"O2 {v.oxygen.current:.0f} hr {v.heart_rate:.0f} "
            f"{enum_short(t.ActorLocomotionState, a.state.locomotion)} "
            f"aUEC {a.state.uec_balance:,}"
        )
    if frame.HasField("vehicle") and frame.vehicle.state.name:
        vs = frame.vehicle.state
        fi = vs.flight.instruments
        mode = enum_short(t.VehicleMasterMode, vs.master_mode.mode) if vs.HasField("master_mode") else "-"
        alt = "-" if fi.altitude >= NO_READING else f"{fi.altitude:.0f}"
        parts.append(
            f"{vs.class_name or vs.name} {mode} {fi.speed:.0f} m/s hdg {fi.heading:.0f} "
            f"alt {alt} radar {fi.radar_altitude:.0f} "
            f"H2 {fi.hydrogen_fuel:.0%} QT {fi.quantum_fuel:.0%}"
        )
    if frame.HasField("weapons") and frame.weapons.preset_name:
        cms = " ".join(
            f"{enum_short(t.Countermeasures.CountermeasureType, c.type)}:{c.amount}"
            for c in frame.weapons.countermeasures
        )
        parts.append(f"wpn [{frame.weapons.preset_name}] {cms}")
    for e in frame.events.events:
        parts.append(f"EVENT {enum_short(t.GameEvent.GameEventType, e.type)}")
    return " | ".join(parts) or "(empty frame)"


def cmd_stream(args):
    target = resolve_target(args)
    with TelemetryClient(target, tls=args.tls, passphrase=args.passphrase) as client:
        client.wait_ready()
        start, n = time.monotonic(), 0
        for frame in client.stream():
            n += 1
            if args.summary:
                if args.no_overwrite:
                    print(summary_line(frame), flush=True)
                else:
                    print(f"\r\033[K{summary_line(frame)}", end="", flush=True)
                    if frame.events.events:
                        print()  # keep event lines on screen
            else:
                print(json.dumps(to_dict(frame), separators=(",", ":")), flush=True)
            if args.count and n >= args.count:
                break
        if args.summary and not args.no_overwrite:
            print()
        rate = n / max(time.monotonic() - start, 1e-6)
        print(f"# {n} frames, {rate:.1f}/s", file=sys.stderr)


def cmd_actions(args):
    target = resolve_target(args)
    with TelemetryClient(target, tls=args.tls, passphrase=args.passphrase) as client:
        actions = client.list_actions()
    if args.json:
        print(json.dumps([to_dict(a) for a in actions], indent=2))
        return
    cat_w = max((len(a.category) for a in actions), default=0)
    name_w = max((len(a.action_name) for a in actions), default=0)
    for a in sorted(actions, key=lambda a: (a.category, a.action_name)):
        hold = "  (holdable)" if a.holdable else ""
        print(f"{a.category:<{cat_w}}  {a.action_name:<{name_w}}{hold}".rstrip())
    print(f"# {len(actions)} actions", file=sys.stderr)


def cmd_trigger(args):
    if any(word in args.action.lower() for word in DANGEROUS) and not args.force:
        sys.exit(f"Refusing to trigger '{args.action}' without --force.")
    target = resolve_target(args)
    with TelemetryClient(target, tls=args.tls, passphrase=args.passphrase) as client:
        resp = client.trigger(args.action, hold_ms=args.hold_ms)
    status = api_pb2.TriggerGameActionStatus.Name(resp.status).removeprefix("TRIGGER_GAME_ACTION_STATUS_")
    print(f"{status}" + (f": {resp.message}" if resp.message else ""))
    sys.exit(0 if resp.status == api_pb2.TRIGGER_GAME_ACTION_STATUS_OK else 1)


def cmd_find(args):
    found = find_server_address()
    if not found:
        sys.exit("No running telemetry server found in any Game.log.")
    address, log = found
    print(address)
    print(f"# from {log}", file=sys.stderr)


def cmd_whoami(args):
    """The game's own idea of who and where you are, from the first few frames (5.0 RC fields)."""
    target = resolve_target(args)
    with TelemetryClient(target, tls=args.tls, passphrase=args.passphrase) as client:
        client.wait_ready()
        seen = {}
        deadline = time.monotonic() + args.wait
        for frame in client.stream():
            if frame.HasField("game"):
                seen["game"] = frame.game
            if frame.HasField("actor") and frame.actor.HasField("state"):
                seen["state"] = frame.actor.state
            if frame.HasField("vehicle") and frame.vehicle.HasField("state"):
                seen["vehicle"] = frame.vehicle.state
            if ("state" in seen and seen["state"].player_name) or time.monotonic() > deadline:
                break
    state, game = seen.get("state"), seen.get("game")
    if args.json:
        out = {}
        if state is not None:
            out["actor_state"] = {k: v for k, v in to_dict(state).items() if k != "uec_balance"}
        if game is not None:
            out["game"] = to_dict(game)
        print(json.dumps(out, indent=2))
        return
    name = state.player_name if state is not None and state.player_name else None
    print(f"Player name:   {name or '(not sent yet: are you in the universe?)'}")
    if game is not None:
        mode = f" · {game.game_mode}" if game.game_mode else ""
        print(f"Game:          {enum_short(t.GameState, game.state)}{mode}{' · menu open' if game.menu_open else ''}")
        if game.HasField("debug") and (game.debug.shard_name or game.debug.shard_id):
            print(f"Shard:         {game.debug.shard_name or game.debug.shard_id}")
    if state is not None:
        if state.HasField("location"):
            loc = state.location
            path = " > ".join(n.display_name or n.id for n in loc.hierarchy) or "(no named place)"
            extra = []
            if loc.HasField("jurisdiction"):
                extra.append(loc.jurisdiction.display_name or loc.jurisdiction.id)
            if loc.armistice_zone:
                extra.append("armistice")
            print(f"Location:      {path}{'  (' + ', '.join(extra) + ')' if extra else ''}")
        if state.HasField("operator_mode"):
            print(f"Operator mode: {enum_short(t.ActorOperatorMode, state.operator_mode)}")
        if state.HasField("tracked_contract") and state.tracked_contract.HasField("details"):
            c = state.tracked_contract.details
            obj = f" · {c.current_objective.text}" if c.HasField("current_objective") else ""
            print(f"Contract:      {c.title} ({c.objectives_completed}/{c.objectives_total}){obj}")
    v = seen.get("vehicle")
    if v is not None and v.HasField("quantum_travel"):
        q = v.quantum_travel
        dest = q.destination.display_name if q.HasField("destination") else ""
        eta = f" · ETA {q.eta_seconds:.0f}s" if q.HasField("eta_seconds") else ""
        print(f"Quantum:       {enum_short(t.QuantumTravelState, q.state)}{' → ' + dest if dest else ''}{eta}")


LIGHT_NAMES = ("pwr", "wpn", "thr", "shld", "cool", "qdrv", "radr", "prox", "hit", "misl")


def _light_context(frame) -> dict:
    """What might explain a warning light: power, mode, gear, landed, speed, shields, place, quantum."""
    v = to_dict(frame.vehicle.state) if frame.HasField("vehicle") and frame.vehicle.HasField("state") else {}
    a = to_dict(frame.actor.state) if frame.HasField("actor") and frame.actor.HasField("state") else {}
    flight = v.get("flight", {})
    fstate, inst = flight.get("state", {}), flight.get("instruments", {})
    power = v.get("power", {})
    loc = a.get("location", {})
    return {
        "power_off": sorted(k for k, on in power.items() if not on) or None,
        "master_mode": v.get("master_mode", {}).get("mode", "").removeprefix("VEHICLE_MASTER_MODE_").lower() or None,
        "gear": str(fstate.get("gear", "")).rsplit("_", 1)[-1].lower() or None,
        "landed": fstate.get("is_landed", False),
        "speed": round(inst.get("speed", 0.0)),
        "shields": round(v.get("shields", {}).get("level", 0.0), 2) if "shields" in v else None,
        "place": (loc.get("hierarchy") or [{}])[-1].get("display_name"),
        "armistice": loc.get("armistice_zone", False),
        "quantum": str(v.get("quantum_travel", {}).get("state", "")).removeprefix("QUANTUM_TRAVEL_STATE_").lower() or None,
    }


def cmd_lights(args):
    """Watch the ship's warning lights: one line whenever a light or its likely cause changes."""
    target = resolve_target(args)
    out = open(args.out, "w") if args.out else None
    last_lights, last_ctx = None, None
    start = time.monotonic()
    try:
        with TelemetryClient(target, tls=args.tls, passphrase=args.passphrase) as client:
            client.wait_ready()
            print("Watching warning lights (Ctrl+C to stop)...", file=sys.stderr)
            for frame in client.stream():
                if not (frame.HasField("vehicle") and frame.vehicle.state.HasField("annunciators")):
                    continue
                ann = to_dict(frame.vehicle.state.annunciators)
                lights = {k: ann.get(k, "").removeprefix("ANNUNCIATOR_STATE_").lower() for k in LIGHT_NAMES}
                ctx = _light_context(frame)
                # speed is shown, but it changes every frame: only lights and the other context start a new line
                key = {k: val for k, val in ctx.items() if k != "speed"}
                if lights == last_lights and key == last_ctx:
                    continue
                lit = [f"{k.upper()}={st}" for k, st in lights.items() if st.startswith(("minor", "major"))]
                changed = [k for k in key if last_ctx is None or key[k] != last_ctx[k]]
                stamp = f"{time.monotonic() - start:7.1f}s"
                print(f"{stamp}  lit: {', '.join(lit) or 'none'}  |  " +
                      "  ".join(f"{k}={ctx[k]}" for k in ctx) +
                      (f"  (changed: {', '.join(changed)})" if last_ctx else ""), flush=True)
                if out:
                    rec = {"t": round(time.monotonic() - start, 2), "lights": lights, "context": ctx}
                    if lights != last_lights:
                        rec["vehicle"] = to_dict(frame.vehicle.state)
                    out.write(json.dumps(rec, separators=(",", ":")) + "\n")
                    out.flush()
                last_lights, last_ctx = lights, key
    except KeyboardInterrupt:
        pass
    finally:
        if out:
            out.close()
            print(f"# saved to {args.out}", file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sctelemetry", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-t", "--target", help="host:port (default: read from Game.log)")
    ap.add_argument("--tls", action="store_true", help="use TLS instead of plaintext")
    ap.add_argument("-p", "--passphrase", help="Game Telemetry Passphrase from the game's settings (default: $SC_TELEMETRY_PASSPHRASE)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("stream", help="stream telemetry frames (JSON lines by default)")
    s.add_argument("-s", "--summary", action="store_true", help="one-line live summary instead of JSON")
    s.add_argument("--no-overwrite", action="store_true", help="with --summary, print each frame on a new line")
    s.add_argument("-n", "--count", type=int, help="stop after N frames")
    s.set_defaults(func=cmd_stream)

    s = sub.add_parser("lights", help="watch the ship's warning lights and what changed with them (power, gear, landed, place...)")
    s.add_argument("-o", "--out", help="also save each change as JSON lines to this file (send it to us)")
    s.set_defaults(func=cmd_lights)

    s = sub.add_parser("actions", help="list actions the game allows tools to trigger")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_actions)

    s = sub.add_parser("trigger", help="trigger a game action by name")
    s.add_argument("action")
    s.add_argument("--hold-ms", type=int, help="hold the input for this long (holdable actions only)")
    s.add_argument("--force", action="store_true", help="allow eject/self-destruct/emergency-exit actions")
    s.set_defaults(func=cmd_trigger)

    s = sub.add_parser("whoami", help="print the player name the game reports, plus game state, shard and location")
    s.add_argument("--wait", type=float, default=5.0, help="seconds to wait for the name (default 5)")
    s.add_argument("--json", action="store_true", help="raw actor state and game section as JSON (no balance)")
    s.set_defaults(func=cmd_whoami)

    s = sub.add_parser("find", help="print the server address found in Game.log")
    s.set_defaults(func=cmd_find)

    args = ap.parse_args(argv)
    try:
        args.func(args)
    except KeyboardInterrupt:
        print(file=sys.stderr)
    except grpc.RpcError as e:
        sys.exit(f"gRPC error: {e.code().name}: {e.details()}")
    except grpc.FutureTimeoutError:
        sys.exit("Timed out connecting. Is the game running with server.game.telemetry.enabled 1?")


if __name__ == "__main__":
    main()

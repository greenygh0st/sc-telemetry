# sc-telemetry

A client for Star Citizen's local game telemetry service. The game can serve
live player, ship, weapon and event data over gRPC to tools on your PC (or LAN),
and accept a set of allowlisted actions back.

The `.proto` files in `proto/` were extracted from the PTU `StarCitizen.exe`
and verified to recompile to the exact descriptors the game ships with. See
[NOTES.md](NOTES.md) for the reverse-engineering details.

## Setup

```bash
./setup.sh
```

That creates `.venv` and installs `requirements.txt` (grpcio, protobuf, grpcio-tools and this package).
By hand: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.

## Turn it on in the game

Since the 5.0 RC this is in the game's settings, not `user.cfg`:

- **Game Telemetry: Yes**
- **Local Services Access: Local Only** (External lets any PC on your network read *and* trigger)
- **Game Telemetry Actions:** Yes only if you want `trigger`
- **Game Telemetry Debug Info:** adds FPS, ping, server FPS and the shard name
- **Game Telemetry Passphrase:** click to copy. Every call needs it as `authorization: Bearer <passphrase>`;
  without it the game answers `UNAUTHENTICATED`. Regenerating it disconnects connected apps.

Give it to the CLI with `-p` or the environment:

```bash
export SC_TELEMETRY_PASSPHRASE='word-word-word'
```

## Usage

```bash
.venv/bin/sctelemetry find                 # print the server address from Game.log
.venv/bin/sctelemetry whoami               # the player name the game reports, plus game state, shard, location
.venv/bin/sctelemetry stream -s            # live one-line summary (needs the passphrase, see above)
.venv/bin/sctelemetry stream               # JSON lines, one per frame
.venv/bin/sctelemetry stream -n 1          # a single frame
.venv/bin/sctelemetry lights -o lights.jsonl # warning lights + what changed with them (gear, landed, power, place)
.venv/bin/sctelemetry actions              # what the game lets you trigger
.venv/bin/sctelemetry trigger <action>     # fire one
.venv/bin/sctelemetry trigger <action> --hold-ms 1500
```

`-t host:port` overrides discovery, and `--tls` switches from plaintext.
`trigger` refuses `v_eject`, `v_emergency_exit` and `v_self_destruct` unless you
pass `--force`. The full list of 112 actions the game allows is in
[docs/actions.json](docs/actions.json); only `v_invoke_ping` is holdable.

From Python:

```python
from sctelemetry import TelemetryClient, find_server_address

address, _ = find_server_address()
with TelemetryClient(address) as c:
    for frame in c.stream():
        print(frame.vehicle.state.flight.instruments.speed)
```

## Developing without the game

```bash
.venv/bin/python -m sctelemetry.mock_server --port 18090   # add --passphrase word-word-word to require one, like the game
.venv/bin/sctelemetry -t 127.0.0.1:18090 stream -s
```

The mock serves synthetic frames at 20 Hz and accepts a handful of real
action names.

## Layout

| Path | What |
|---|---|
| `proto/` | Extracted `.proto` files and the raw descriptor set |
| `sctelemetry/` | Client library, CLI, mock server |
| `sctelemetry/gen/` | Generated stubs (`tools/generate.sh`) |
| `tools/extract_protos.py` | Re-extract the protos after a game patch |
| `tools/verify_protos.py` | Check the `.proto` files still match the extracted descriptors |

After a patch: `tools/after_patch.sh [path/to/StarCitizen.exe]`. It re-extracts the protos, verifies them,
regenerates the stubs and lists strings that may show how the passphrase is sent.

## Notes

- The listening socket shows up under `wineserver`, not `StarCitizen.exe`, in `ss`.
- Frames arrive at about 20/s by default (`server.game.telemetry.stream.interval.ms`).
- On foot, frames carry only the `actor` section; ship sections appear when seated.

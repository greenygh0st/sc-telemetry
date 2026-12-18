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

These are startup settings, not console variables: typing them in the console
does nothing, and environment variables aren't read either. Put them in
`user.cfg` in the game channel folder (e.g. `StarCitizen/PTU/user.cfg`) and
restart the game:

```
server.game.telemetry.enabled = 1
server.game.telemetry.trigger.actions.enabled = 1
```

Leave out the second line if you only want to read telemetry.

Check the "Startup Arguments" table at the top of `Game.log`; both should be
listed as `[User CFG ]`. Once you're in game the log says
`Local services server is running on 127.0.0.1:<port>` (2942 on the
PTU build of 2026-11-20). The CLI reads that line, so you usually don't need `--target`.

There's also an in-game console command for triggering actions directly:
`gt_trigger <action_id> [hold_ms]`.

## Usage

```bash
.venv/bin/sctelemetry find                 # print the server address from Game.log
.venv/bin/sctelemetry stream -s            # live one-line summary
.venv/bin/sctelemetry stream               # JSON lines, one per frame
.venv/bin/sctelemetry stream -n 1          # a single frame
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
.venv/bin/python -m sctelemetry.mock_server --port 18090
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

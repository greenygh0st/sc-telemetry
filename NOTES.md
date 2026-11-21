# Star Citizen game telemetry API — findings

Source: strings in the PTU build `StarCitizen.exe` (build dated 2026-11-19), at
`~/Games/star-citizen/drive_c/Program Files/Roberts Space Industries/StarCitizen/PTU/Bin64/`.

## Service

gRPC package `sc.game.telemetry.v1`, service `GameTelemetryService`:

- `TelemetryStream(TelemetryStreamRequest) -> stream TelemetryStreamResponse`
- `TriggerGameAction` -> `TriggerGameActionStatus`
- `ListTriggerableActions(ListTriggerableActionsRequest) -> ListTriggerableActionsResponse`

Message types seen: ActorFrame, ActorState, ActorVitals, ActorEnvironment,
ActorLocomotionState, ActorCrewRole, VehicleFrame, VehicleState, VehicleFlight,
VehicleFlightState, VehicleFlightSettings, VehicleFlightInstruments,
VehiclePowerState, VehicleDoorState, VehicleAnnunciator, VehicleMasterMode,
VehicleThrusterBoost, VehicleShields, VehicleComponentDeploymentState,
VehicleType, WeaponsFrame, WeaponsSettings, WeaponState, Countermeasures,
TurretFrame, EventsFrame, GameEvent, ForceFeedbackFrame, FeedbackAxes,
AxisFeedback, Gauge, Availability, TriggerableAction.

Triggerable actions are checked against an allowlist built into the game.

## Console variables

| CVar | Purpose |
|---|---|
| `server.game.telemetry.enabled` | Starts the local services server and serves telemetry on it |
| `server.game.telemetry.trigger.actions.enabled` | Lets external clients trigger allowlisted actions |
| `server.game.telemetry.stream.interval.ms` | Per-client write interval (50 = ~20 Hz), min 1 |
| `server.game.telemetry.trigger.debounce.ms` | Minimum gap between triggered actions |
| `server.game.telemetry.generate.without.clients` | Builds frames with no clients connected |
| `server.game.telemetry.test.data` | Sends synthetic test data instead of real game state |
| `grpc.client.server.port` | Port of the client-hosted gRPC server (1024–65535) |
| `grpc.client.server.external` | Binds to 0.0.0.0 (LAN) instead of 127.0.0.1 |

Related settings also live in `sc-services.json`. `g_telemetry.audioHaptic*`
cvars cover audio-driven haptics.

## Port

The default port isn't stored as text in the binary. When the server starts,
the game writes `Local services server is running on <addr>` to `PTU/Game.log`,
so read the port from there.

## Cautions

- With `grpc.client.server.external` on, other machines on the LAN can read
  telemetry and trigger game actions.
- The game freezes seen on 2026-11-19/20 (watchdog hang in RenderPresent /
  winevulkan.dll) weren't caused by telemetry or probing: one froze with no
  client connected, and each lines up with NVIDIA kernel errors
  (`NVRM: intermapRegisterDmaMapping: Failed to insert new mapping node`) on an
  8 GB RTX 2080 with VRAM and BAR1 nearly full.
- `v_eject`, `v_emergency_exit` and `v_self_destruct` are all on the trigger allowlist.

## Schema extraction

The binary embeds two serialized FileDescriptorProtos, `sc/game/telemetry/v1/types.proto`
and `api.proto`. `tools/extract_protos.py` finds each one by its name field
(`0x0A <len> <name>`) and walks the wire format until it reaches a byte that
isn't a valid FileDescriptorProto field. `tools/verify_protos.py` recompiles the
rendered `.proto` files and checks they match the extracted descriptors exactly.

Notable schema details:
- `TelemetryStreamRequest` is empty: there are no filters or subscriptions, and you get every frame section.
- Trigger statuses: OK, UNKNOWN_ACTION, MAP_INACTIVE, RATE_LIMITED, FAILED,
  HOLD_NOT_ALLOWED, FILTERED.
- Reserved (removed) fields: `VehicleFrame` 1, `ForceFeedbackFrame` 1,
  `ActorVitals` 6, `TelemetryStreamResponse` 1–2. No position field exists.

## Enabling (confirmed 2026-11-20, PTU)

- Console: `server.game.telemetry.enabled 1` has no effect. It isn't a console variable.
- Environment variable `SERVER_GAME_TELEMETRY_ENABLED=1` reached the process
  (checked in `/proc/<pid>/environ`) but wasn't picked up.
- `user.cfg` in the PTU folder with `server.game.telemetry.enabled = 1` works.
  The startup table shows `[User CFG ] server.game.telemetry.enabled=true`, then:
  `Service 'sc.game.telemetry.v1.GameTelemetryService' registered` and
  `<GameTelemetry> Local services server is running on 127.0.0.1:2942`.
- Startup settings come from these sources: CFG File, Env Var, Cmdline, Service,
  User CFG, CVAR. The game logs which source set each one.

## Status

- Tested against the live game: discovery, `actions` (112 returned), and
  streaming at ~19.5 frames/s.
- Triggering hasn't been tested against the live game yet.

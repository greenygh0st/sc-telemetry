# Star Citizen Game Telemetry API: Integration Guide

This guide is for implementing Star Citizen's local telemetry API in another
application. It covers how to turn the API on, how to find and connect to it,
what data it provides, what actions it accepts, and how sure we are about each
part. The full schema and action list are in the appendices, so you don't need
any other file.

**Where this comes from.** We extracted the schema from the game binary and checked it byte for byte.
Everything else was tested against the live PTU build `sc-alpha-5.0.0`, build
13238477, on 2026-11-20. Each statement is tagged:

| Tag | Meaning |
|---|---|
| **[verified]** | Observed against the running game |
| **[schema]** | Comes from the game's own protobuf definitions, so it's exact, but the behavior wasn't observed |
| **[inferred]** | A reasonable conclusion we didn't confirm |
| **[untested]** | Not tried yet |

This is not a public or documented CIG API, and it can change with any patch.
Build your app so it survives a changed schema or a missing server.

---

## 1. Overview

| | |
|---|---|
| Protocol | gRPC over HTTP/2, **plaintext**, no TLS **[verified]** |
| Auth (5.0 RC) | `authorization: Bearer <Game Telemetry Passphrase>` metadata on every call; `UNAUTHENTICATED` without it **[verified 2026-12-18]** |
| Bind address | `127.0.0.1` by default **[verified]** |
| Port | Assigned by the game. It was `2942` on every launch we saw, but **always read it from `Game.log`** **[verified]** |
| Package | `sc.game.telemetry.v1` |
| Service | `GameTelemetryService` |
| RPCs | `TelemetryStream` (server streaming), `ListTriggerableActions` (unary), `TriggerGameAction` (unary) |
| Stream rate | ~20 frames/s, 19.5/s measured **[verified]** |
| Server lifetime | Exists only while the game client runs. It's gone when the game exits or crashes **[verified]** |

There is **no player position, location, zone, or player name** in the data,
and no field exists for them anywhere in the schema **[schema]**.

---

## 2. Enabling it (the user does this once)

These are **startup settings**, not console variables.

- **Doesn't work:** typing `server.game.telemetry.enabled 1` in the in-game console. **[verified]**
- **Doesn't work:** environment variables such as `SERVER_GAME_TELEMETRY_ENABLED=1`. They reached the game process but were ignored. **[verified]**
- **Works:** a `user.cfg` file in the game channel folder, followed by a full restart of the game. **[verified]**

### user.cfg

Path: `<Star Citizen install>/StarCitizen/<CHANNEL>/user.cfg`. `<CHANNEL>` is
`LIVE`, `PTU`, `EPTU`, and so on, and each channel needs its own file. On Windows the default is
`C:\Program Files\Roberts Space Industries\StarCitizen\LIVE\user.cfg`.

```
server.game.telemetry.enabled = 1
server.game.telemetry.trigger.actions.enabled = 1
```

- Line 1 turns on the server and streaming. **[verified]**
- Line 2 allows `TriggerGameAction`. Leave it out for a read-only setup. It was set in our tests, but we never ran a trigger against the live game. **[untested]**
- If `user.cfg` already exists, add the lines and keep the existing content.

### Other settings found in the binary

All of these are **[schema/untested]**. Their names and descriptions come
from the game binary, and none of them was set or observed.

| Setting | Game's own description |
|---|---|
| `server.game.telemetry.stream.interval.ms` | "Per-client stream write interval in milliseconds (50 = ~20Hz). Clamped to >= 1." |
| `server.game.telemetry.trigger.debounce.ms` | Minimum gap between triggered actions |
| `server.game.telemetry.generate.without.clients` | "Generate telemetry frames even without connected clients" |
| `server.game.telemetry.test.data` | "Force telemetry to use synthetic test data instead of real game state" |
| `grpc.client.server.port` | "Port the client-hosted gRPC server binds to, 1024 to 65535" |
| `grpc.client.server.external` | "Bind to 0.0.0.0 to accept connections from other computers, instead of 127.0.0.1 for this computer only" |

The game's settings menu also has a `GameTelemetryEnabled` option, which is saved in
`USER/Client/0/Profiles/default/attributes.xml`. How it relates to the
`user.cfg` setting is **unknown**.

### Confirming it's on

At the top of `<CHANNEL>/Game.log`, the "Startup Arguments" table should contain:

```
[User CFG ] server.game.telemetry.enabled=true
[User CFG ] server.game.telemetry.trigger.actions.enabled=true
```

About 20 seconds after launch, the log shows: **[verified]**

```
<2026-11-20T17:41:28.168Z> [Notice] <GameTelemetry> Local services server is running on 127.0.0.1:2942 [Team_GameServices][Services]
```

---

## 3. Finding the server (discovery)

Read the port from the game's log. Don't hard-code it.

1. Find `Game.log` in each channel folder: `.../StarCitizen/LIVE/Game.log`,
   `.../StarCitizen/PTU/Game.log`, and so on. The game **overwrites `Game.log` on every
   launch** and moves the previous one into `logbackups/`. If more than one channel exists,
   use the most recently modified log.
2. Read the log from top to bottom and track the most recent state:
   - A line matching `Local services server is running on (\S+)` gives the address.
   - In LAN mode, the line is `Local services server listens on (\S+): other computers on the network can read telemetry and trigger game actions`. **[schema]**: the text comes from the binary and wasn't observed.
   - A line containing `Local services server stopped` clears the address. **[schema]**
3. If the address is `0.0.0.0:<port>` or `[::]:<port>`, connect to `127.0.0.1:<port>`.
4. If no address is found, the server isn't running. Either the game is closed, the
   setting is missing, or the game hasn't reached that point in startup yet. Poll again
   every few seconds.

The game also logs client connections, which is useful for debugging: **[verified]**

```
[Notice] <GameTelemetry> Client connected (id=1 total=1) [Team_GameServices][Services]
[Notice] <GameTelemetry> Client disconnected (id=1 remaining=0) [Team_GameServices][Services]
```

On Linux with Wine, the socket in `ss`/`netstat` belongs to `wineserver`, not
`StarCitizen.exe`. **[verified]**

---

## 4. The RPCs

Full definitions are in Appendix A.

### 4.1 `TelemetryStream(TelemetryStreamRequest) → stream TelemetryStreamResponse`

- **The request is empty.** There's no filtering or subscribing to sections, and you get everything. **[schema]**
- **The stream continues until you cancel it or the game goes away.** **[verified]**
- **Each frame contains the sections that apply right now:** **[verified]**
  - **On foot:** only `actor`.
  - **Seated as pilot:** `vehicle`, `weapons`, and `actor`.
  - **Not observed in any frame:** `force_feedback`, `turret`, and `events`. See §5.
- **Treat each section as a full snapshot of its state,** not a change. Replace
  your stored copy of a section whenever a frame contains it. If a section is missing
  from a frame, the player isn't in that context, for example not in a vehicle.
  Clear the section or mark it stale. **[inferred]**, consistent with everything observed.

### 4.2 `ListTriggerableActions(ListTriggerableActionsRequest) → ListTriggerableActionsResponse`

- The request is empty.
- The response lists `TriggerableAction { action_name, category, holdable }`.
  The game returned 112 actions **[verified]**. The full list is in Appendix B.
- Always call this at runtime, and don't hard-code the list. It's the game's
  allowlist and can change between patches.

### 4.3 `TriggerGameAction(TriggerGameActionRequest) → TriggerGameActionResponse`

**[untested against the live game]**

- Request: `action_name`, plus an optional `hold_ms`, which holds the input down for that
  many milliseconds.
- **Only send `hold_ms` for actions marked `holdable`.** Only `v_invoke_ping`
  is holdable. Sending `hold_ms` for anything else is expected to return
  `HOLD_NOT_ALLOWED`. **[schema]**
- Response: a `status` and a human-readable `message`.

| Status | Meaning |
|---|---|
| `TRIGGER_GAME_ACTION_STATUS_OK` | Accepted |
| `..._UNKNOWN_ACTION` | Name not on the allowlist |
| `..._MAP_INACTIVE` | The action map isn't active in the current context, for example a ship action while on foot **[inferred]** |
| `..._RATE_LIMITED` | Sent too soon after the previous trigger (see the debounce setting) |
| `..._FAILED` | The game couldn't perform it |
| `..._HOLD_NOT_ALLOWED` | `hold_ms` was sent for an action that isn't holdable |
| `..._FILTERED` | Blocked by a filter. The exact rule is unknown |

The binary also contains an in-game console command, `gt_trigger <action_id> [hold_ms]`,
which goes through the same path. It's useful for testing an action by hand. **[schema]**

---

## 5. Data reference

Field names follow the protobuf definitions in Appendix A.

**Proto3 default values are the main thing to get right.**
- Any field that's `0`, `false`, `""`, or an empty list is **left out of the encoded message**.
  Generated code returns the default value when you read it, but in JSON
  output the key is simply missing.
- So a missing `is_landed` means `false`, and a missing `hydrogen_fuel` means `0`.
- Fields marked `optional` in the schema really are optional: check presence with
  `HasField()` or your language's equivalent before reading them.
- **`int64` fields such as `uec_balance` are serialized as strings in proto3 JSON.**

**Sentinel value:** instruments with no reading report **`3.4028235e+38`**,
the largest 32-bit float (`FLT_MAX`). Treat any value `>= 3.0e38` as "no reading". **[verified]**

### 5.1 `actor`: the player character

| Field | Type | Observed / meaning |
|---|---|---|
| `vitals.health` | Gauge | `current`/`max` on a 0–100 scale. It dropped from 100 to 75.9 after self-inflicted damage **[verified]**. It's a single number with no per-limb data |
| `vitals.oxygen` | Gauge | 0–1 scale, `1.0/1.0` when full **[verified]** |
| `vitals.hunger`, `vitals.thirst` | Gauge | 0–100. **100 means full**, and it decreases over time, e.g. thirst went from 100 to 38.8 over a few hours of play **[verified]** |
| `vitals.body_temperature` | Gauge | °C current (36.5 observed), max 100 **[verified]** |
| `vitals.heart_rate` | float | bpm, about 58–61 at rest **[verified]** |
| `vitals.gravity` | float | About 1.0 on a planet and in a ship cabin. Unit: g **[inferred]** |
| `vitals.pressure` | float | 1.0 in a breathable environment. Unit: atm **[inferred]** |
| `vitals.intoxication_level` | int32 | Was 0 in all tests (so omitted) |
| `state.locomotion` | enum | `ON_FOOT`, `EVA`, `SEATED`. ON_FOOT and SEATED are **[verified]** |
| `state.crew_role` | enum | `PILOT`, `GUNNER`, `CREW`. PILOT is **[verified]**. Absent when not seated |
| `state.seat_name` | string | Internal seat entity name, e.g. `ANVL_Pisces_SCItem_Seat_Pilot_877337163262` **[verified]** |
| `state.uec_balance` | int64 | The player's aUEC wallet balance, e.g. `15001986` **[verified]** |
| `environment.external_temperature` | float | °C **at the player's location**. Inside a ship this is the cabin, not space (21 °C observed in space) **[verified]** |
| `environment.ambient_radiation_rate` | float | Was 0 in all tests |
| `environment.breathable_atmosphere` | bool | The player's immediate surroundings, e.g. the ship cabin **[verified]** |

### 5.2 `vehicle.state`: the vehicle the player is seated in

| Field | Type | Observed / meaning |
|---|---|---|
| `name` | string | Entity name **including an ID suffix**, e.g. `ANVL_C8_Pisces_877337163233` **[verified]** |
| `class_name` | string | Stable ship identifier, e.g. `ANVL_C8_Pisces` **[verified]**. Use this to look up ship details |
| `manufacturer` | string | Was **empty** for the Pisces **[verified]**. Don't rely on it; work it out from `class_name` (`ANVL_` = Anvil) |
| `type` | enum | `SPACESHIP`, `GROUND`, `GRAVLEV`, `BOAT`. SPACESHIP is **[verified]** |
| `health` | float | Hull, **0–1** (1.0 = intact) **[verified]** |
| `lights_enabled` | bool | `false` with the lights off **[verified]** |
| `doors` | optional | **Not present** for the Pisces **[verified]**. Open and lock states otherwise |
| `annunciators` | optional | The cockpit warning lights. See §5.3 |
| `power` | optional | One bool per system: `powerplants`, `engines`, `weapons`, `coolers`, `life_support`, `gravity_generators`, `sensors`, `shield_generators`, `shield_emitters`. All of them flipped correctly on power-up **[verified]** |
| `shields.level` | float | 0–1 overall (1.0 at full) **[verified]** |
| `shields.faces` | float[] | 0–1 per shield face. The Pisces has 1 face **[verified]** |
| `master_mode.mode` | enum | `NAVIGATION`, `SCM`, `STEALTH`. SCM is **[verified]** |
| `master_mode.spooled` | bool | `true` in SCM **[verified]** |

**`vehicle.state.flight.state`**
| Field | Observed |
|---|---|
| `is_landed` | `true` on the pad, absent (= false) in flight **[verified]** |
| `gear` | `DEPLOYED` / `RETRACTED`. Both **[verified]**. Also `DEPLOYING` / `RETRACTING` |
| `vtol` | `DEPLOYED` observed **[verified]** |
| `transformation` | Ships that transform. Not observed |

**`vehicle.state.flight.instruments`**
| Field | Observed / meaning |
|---|---|
| `speed` | m/s **[inferred]**. About 0 while hovering **[verified]** |
| `hydrogen_fuel` | **0–1**. 1.0 when full, decreasing in flight. Reports 0 until the engines are powered **[verified]** |
| `quantum_fuel` | 0–1 **[inferred]**. Was **0 in SCM**, and probably populates in NAV mode **[untested]** |
| `g_meter.current` / `.max` | `max` is the **highest G recorded so far** (6.26 g observed) and persists until reset with the action `v_ifcs_reset_gmeter_max` **[verified]** |
| `boost.reserves` / `.output` / `.engaged` / `.critical` | reserves 0–1 (1.0 observed) |
| `altitude` | **`FLT_MAX` = no reading**, both in the hangar and in space **[verified]**. It probably gives a real value only in planetary flight **[untested]** |
| `radar_altitude` | Metres above the surface below. 1.4 m landed, 13–15 m hovering in the hangar, `FLT_MAX` in space **[verified]** |
| `vertical_speed_indicator` | m/s **[inferred]**. About 0 while hovering |
| `atmospheric_density` | 1.2 in the hangar, close to sea-level air in kg/m³ **[inferred]**; 6.9e-5 in space **[verified]** |
| `heading` | Degrees, 0–360 **[verified]** |

**`vehicle.state.flight.settings`**: flight-assist (IFCS) state.
Most settings are `Availability { enabled, active }`:
- **`enabled`** means the feature is on.
- **`active`** means it's currently doing something.
- Examples: ESP and G-safe were enabled but inactive on the pad, then became active once fully powered. **[verified]**

| Settings | Type |
|---|---|
| `ifcs_coupled`, `ifcs_esp`, `ifcs_gravity_compensation`, `ifcs_g_safe`, `ifcs_cruise_mode`, `ifcs_speed_limiter`, `ifcs_proximity_assist`, `ifcs_proximity_assist_landing`, `ifcs_stability`, `ifcs_core`, `ifcs_wind_compensation`, `ifcs_command_behaviour` | Availability |
| `ifcs_spacebreak_enables_boost`, `advanced_hud_enabled_scm`, `advanced_hud_enabled_nav`, `advanced_hud_labels`, `course_prediction`, `ifcs_g_safe_disabled_by_boost`, `flight_light_amplification` | plain bool |

### 5.3 Annunciators (cockpit warning lights)

The ten lights are `pwr`, `wpn`, `thr`, `shld`, `cool`, `qdrv`, `radr`, `prox`, `hit` and `misl`.
Each has one of these states: `NOMINAL`, `OFF`, `MINOR_FLASHING`, `MINOR_ON`, `MAJOR_FLASHING`, `MAJOR_ON`. **[schema]**

What we saw on a Pisces: **[verified]**
- **Powered down:** WPN, THR, SHLD, COOL, QDRV and RADR were `OFF`, and the rest were `NOMINAL`.
- **Fully powered:** everything was `NOMINAL` except COOL and QDRV, which stayed `OFF`. QDRV was `OFF` because the ship was in SCM.
- The MINOR and MAJOR states never appeared. They presumably signal damage or warnings.

### 5.4 `weapons`

| Field | Observed |
|---|---|
| `weapons[]` | One entry per weapon: `name`, which is the entity name with an ID (e.g. `KLWE_LaserRepeater_S1_877337163288`), plus `is_powered`, `ready_to_fire`, and `contained_in_preset`. Powered and ready-to-fire flip correctly on power-up **[verified]** |
| `preset_index` / `preset_name` | Weapon fire preset. Both were absent/empty on the Pisces **[verified]** |
| `settings` | Bools: `gimbals_locked` (true observed), `staggered_fire`, pip and UI options |
| `countermeasures[]` | `type` (`DECOY` / `NOISE`) and `amount`, e.g. 48 decoys and 5 noise **[verified]** |

### 5.5 `events`

`GameEvent.type` values: `ACTOR_SPAWN`, `ACTOR_DEAD`, `ACTOR_ENTER_SEAT`,
`ACTOR_LEAVE_SEAT`, `ACTOR_RESPAWN`, `ACTOR_DOWNED`. **[schema]**

- **Events are usually one-shot, but not always: de-duplicate them.** **[verified]**
  - `ACTOR_DOWNED` and `ACTOR_ENTER_SEAT` each arrived in exactly one frame.
  - `ACTOR_LEAVE_SEAT` arrived in **9 consecutive frames** (about 0.4 s).
  - Treat repeats of the same event type within about 1 s as a single event.
- **Events don't line up with state fields.** **[verified]**
  - `ACTOR_ENTER_SEAT` arrived 6 s *after* `locomotion` changed to `SEATED`.
  - `ACTOR_LEAVE_SEAT` arrived 4 s *before* `locomotion` changed back to `ON_FOOT`.
  - Use `locomotion` and `seat_name` for state, and events only for notifications.
- To catch events you have to **keep the stream open**, not poll with short reads.
- **Taking damage doesn't produce an event.** Only the health number changes **[verified]**.
- **Death and respawn events weren't sent.** The player was downed, the rescue timer
  ran out, and they respawned. No `ACTOR_DEAD`, `ACTOR_RESPAWN` or `ACTOR_SPAWN`
  arrived **[verified, PTU build 13248297]**. They may fire in other scenarios, or not
  be wired up yet. **Don't depend on them.**

**Downed state** (verified on PTU build 13248297, 2026-11-21, after fall damage):

| Signal | Behavior |
|---|---|
| `ACTOR_DOWNED` event | Fires once, in the same frame health drops |
| `vitals.health.current` | Drops to **0** (so it's omitted from JSON). It stays at 0 while downed |
| `state.locomotion` | **Unchanged**: it stays `ON_FOOT`, and there's no downed locomotion state |
| `vitals.heart_rate` | **Unchanged** (about 60 bpm) |

Implementation:
- **Use the event for the transition into downed.**
- **Treat `health == 0` as the persistent downed state.** That covers a client that connects,
  or reconnects, while the player is already downed.
- **The state clears when health rises above 0 again.** That's the only signal that
  arrived for a respawn **[verified]**:
  - Health went from 0 to 100 at 01:47:25.236.
  - The game logged `[CSessionManager::OnClientSpawned] Spawned!` at 01:47:25.200.
  - No death or respawn event came through (see above).
- **The schema has no field that tells a revive apart from a respawn.** A respawn is
  expected to restore full health. Revives are **[untested]**.

### 5.6 `force_feedback` and `turret`

**Never observed.**
- `force_feedback`: angular and linear axis resistance and damping, plus `gunfire` and `stick_shaker`.
  It may need a force-feedback device or a game setting to be present **[inferred]**.
- `turret`: `light_amplification`. It presumably appears while seated in a turret.

---

## 6. Implementation guidance

1. **Generate the client code from Appendix A.** Use protoc or grpc-tools for C#,
   `@grpc/grpc-js` with `@grpc/proto-loader` for Node and Electron, or `tonic` for Rust.
   Keep the `.proto` files in your repo exactly as written, with no edits, so they
   stay byte-compatible with the game.
2. **Use an insecure (plaintext) channel.** TLS will fail.
3. **Handle the connection state:**
   - **No server:** watch `Game.log` for the "running on" line, by polling every 2–5 s
     or with a file watcher.
   - **Connected:** keep one long-lived stream open.
   - **Stream ended or failed:** the game has probably exited or crashed. Go back
     to discovery, and **re-read the port** rather than reusing the old one.
   - Retry with backoff. Never loop tightly against a dead port.
4. **Throttle the UI.** At 20 frames/s, update displays at 5–10 Hz unless a
   value really needs to be faster.
5. **Store state per section.** Keep the last value of `actor`, `vehicle`,
   `weapons` and so on, and replace each one when a frame contains it.
6. **Filter sentinels** (`>= 3.0e38`, shown as "—"), and apply the proto3 default rules in §5.
7. **Derive display names.** Strip the trailing `_<digits>` entity ID from `name`
   and `seat_name`, and map `class_name` to a friendly ship name with your own lookup table.
8. **One stream per app.** The server supports several clients (`total=N`),
   but one is enough. Share it inside your app.

### Triggering actions: safety requirements

- **Build the list of offered actions from `ListTriggerableActions`,** then remove the
  dangerous ones below. Don't offer arbitrary input.
- **These three are on the allowlist and are destructive.** Exclude them, or require an explicit
  confirmation step with no keyboard shortcut:
  - `v_self_destruct`
  - `v_eject`
  - `v_emergency_exit`
- **Respect `RATE_LIMITED`.** Don't retry automatically in a loop.
- **Triggering wasn't tested against the live game.** Test each action by hand in a
  safe place, landed in a hangar for example, before shipping it.

### Security

- **Keep the default `127.0.0.1` bind.** With `grpc.client.server.external` turned on, **anyone on
  the LAN can read telemetry and trigger actions, including self-destruct**,
  because there's no authentication. If you support LAN mode, warn the user clearly.
- **Connect only to the port read from `Game.log`.** Never scan or probe other ports the
  game has open. The game has other internal listeners, and they aren't part of this API.

---

## 7. Known unknowns

| Question | Status |
|---|---|
| Does `TriggerGameAction` work, and in which contexts (focus, seat)? | Untested |
| Is the default port always 2942? | It was on every launch we saw, but it isn't documented |
| Does `altitude` give real values in planetary flight? | Untested |
| Is `quantum_fuel` reported in NAV mode? | Untested |
| When do `force_feedback` and `turret` appear? | Unknown |
| Do `ACTOR_DEAD`, `ACTOR_RESPAWN` and `ACTOR_SPAWN` ever fire? | They didn't when the player bled out and respawned. Other scenarios are untested |
| How does a revive by another player look? | Untested |
| Is the LIVE channel the same as PTU? | Only PTU 5.0.0 was tested |
| What does the `GameTelemetryEnabled` menu option do, compared with `user.cfg`? | Unknown |
| Units for `gravity`, `pressure` and `speed` | Inferred, not confirmed |

---

## 8. Reference implementation

A working Python client is in the `sc-telemetry` project:

| Path | Contents |
|---|---|
| `sctelemetry/discovery.py` | Log discovery as described in §3 |
| `sctelemetry/client.py` | gRPC wrapper |
| `sctelemetry/cli.py` | CLI, sentinel handling, dangerous-action guard |
| `sctelemetry/mock_server.py` | Mock server with synthetic frames and a few real action names. Use it to develop without the game |
| `tools/extract_protos.py`, `tools/verify_protos.py` | Re-extract and verify the schema after a game patch |
| `tools/watch_events.py` | Long-lived stream watcher: logs events, health, locomotion and seat changes, and reconnects across game restarts. This is how the downed state in §5.5 was captured |

---

## Appendix A: Protobuf schema (verbatim)

These were extracted from `StarCitizen.exe` (PTU 5.0.0, build 13238477). They
recompile to descriptors identical to the ones the game ships.

### `sc/game/telemetry/v1/api.proto`

```protobuf
syntax = "proto3";

package sc.game.telemetry.v1;

import "sc/game/telemetry/v1/types.proto";

enum TriggerGameActionStatus {
  TRIGGER_GAME_ACTION_STATUS_UNSPECIFIED = 0;
  TRIGGER_GAME_ACTION_STATUS_OK = 1;
  TRIGGER_GAME_ACTION_STATUS_UNKNOWN_ACTION = 2;
  TRIGGER_GAME_ACTION_STATUS_MAP_INACTIVE = 3;
  TRIGGER_GAME_ACTION_STATUS_RATE_LIMITED = 4;
  TRIGGER_GAME_ACTION_STATUS_FAILED = 5;
  TRIGGER_GAME_ACTION_STATUS_HOLD_NOT_ALLOWED = 6;
  TRIGGER_GAME_ACTION_STATUS_FILTERED = 7;
}

message TelemetryStreamRequest {
}

message TelemetryStreamResponse {
  reserved 1, 2;
  VehicleFrame vehicle = 3;
  WeaponsFrame weapons = 4;
  EventsFrame events = 5;
  ActorFrame actor = 6;
  ForceFeedbackFrame force_feedback = 7;
  TurretFrame turret = 8;
}

message TriggerGameActionRequest {
  string action_name = 1;
  optional uint32 hold_ms = 2;
}

message TriggerGameActionResponse {
  TriggerGameActionStatus status = 1;
  string message = 2;
}

message ListTriggerableActionsRequest {
}

message TriggerableAction {
  string action_name = 1;
  string category = 2;
  bool holdable = 3;
}

message ListTriggerableActionsResponse {
  repeated TriggerableAction actions = 1;
}

service GameTelemetryService {
  rpc TelemetryStream(TelemetryStreamRequest) returns (stream TelemetryStreamResponse);
  rpc TriggerGameAction(TriggerGameActionRequest) returns (TriggerGameActionResponse);
  rpc ListTriggerableActions(ListTriggerableActionsRequest) returns (ListTriggerableActionsResponse);
}
```

### `sc/game/telemetry/v1/types.proto`

```protobuf
syntax = "proto3";

package sc.game.telemetry.v1;

enum VehicleComponentDeploymentState {
  VEHICLE_COMPONENT_DEPLOYMENT_STATE_UNSPECIFIED = 0;
  VEHICLE_COMPONENT_DEPLOYMENT_STATE_RETRACTED = 1;
  VEHICLE_COMPONENT_DEPLOYMENT_STATE_DEPLOYING = 2;
  VEHICLE_COMPONENT_DEPLOYMENT_STATE_DEPLOYED = 3;
  VEHICLE_COMPONENT_DEPLOYMENT_STATE_RETRACTING = 4;
}

enum VehicleType {
  VEHICLE_TYPE_UNSPECIFIED = 0;
  VEHICLE_TYPE_SPACESHIP = 1;
  VEHICLE_TYPE_GROUND = 2;
  VEHICLE_TYPE_GRAVLEV = 3;
  VEHICLE_TYPE_BOAT = 4;
}

enum VehicleMasterMode {
  VEHICLE_MASTER_MODE_UNSPECIFIED = 0;
  VEHICLE_MASTER_MODE_NAVIGATION = 1;
  VEHICLE_MASTER_MODE_SCM = 2;
  VEHICLE_MASTER_MODE_STEALTH = 3;
}

enum ActorLocomotionState {
  ACTOR_LOCOMOTION_STATE_UNSPECIFIED = 0;
  ACTOR_LOCOMOTION_STATE_ON_FOOT = 1;
  ACTOR_LOCOMOTION_STATE_EVA = 2;
  ACTOR_LOCOMOTION_STATE_SEATED = 3;
}

enum ActorCrewRole {
  ACTOR_CREW_ROLE_UNSPECIFIED = 0;
  ACTOR_CREW_ROLE_PILOT = 1;
  ACTOR_CREW_ROLE_GUNNER = 2;
  ACTOR_CREW_ROLE_CREW = 3;
}

message Availability {
  bool enabled = 1;
  bool active = 2;
}

message Gauge {
  float current = 1;
  float max = 2;
}

message VehicleDoorState {
  enum DoorOpenState {
    DOOR_OPEN_STATE_UNSPECIFIED = 0;
    DOOR_OPEN_STATE_OPENED = 1;
    DOOR_OPEN_STATE_CLOSED = 2;
  }
  enum DoorLockState {
    DOOR_LOCK_STATE_UNSPECIFIED = 0;
    DOOR_LOCK_STATE_UNLOCKED = 1;
    DOOR_LOCK_STATE_LOCKED = 2;
  }
  VehicleDoorState.DoorOpenState open_state = 1;
  VehicleDoorState.DoorLockState lock_state = 2;
}

message VehicleFlightSettings {
  Availability ifcs_coupled = 1;
  Availability ifcs_esp = 2;
  Availability ifcs_gravity_compensation = 3;
  Availability ifcs_g_safe = 4;
  Availability ifcs_cruise_mode = 5;
  bool ifcs_spacebreak_enables_boost = 6;
  Availability ifcs_speed_limiter = 7;
  Availability ifcs_proximity_assist = 8;
  Availability ifcs_proximity_assist_landing = 9;
  Availability ifcs_stability = 10;
  Availability ifcs_core = 11;
  bool advanced_hud_enabled_scm = 12;
  bool advanced_hud_enabled_nav = 13;
  bool advanced_hud_labels = 14;
  bool course_prediction = 15;
  Availability ifcs_wind_compensation = 16;
  bool ifcs_g_safe_disabled_by_boost = 17;
  Availability ifcs_command_behaviour = 18;
  bool flight_light_amplification = 19;
}

message VehicleFlightState {
  bool is_landed = 1;
  optional VehicleComponentDeploymentState gear = 2;
  optional VehicleComponentDeploymentState vtol = 3;
  optional VehicleComponentDeploymentState transformation = 4;
}

message VehicleFlight {
  VehicleFlightState state = 1;
  VehicleFlightSettings settings = 2;
  VehicleFlightInstruments instruments = 3;
}

message VehicleFlightInstruments {
  float speed = 1;
  float hydrogen_fuel = 2;
  float quantum_fuel = 3;
  optional Gauge g_meter = 4;
  VehicleThrusterBoost boost = 5;
  float altitude = 6;
  float radar_altitude = 7;
  float vertical_speed_indicator = 8;
  float atmospheric_density = 9;
  float heading = 10;
}

message VehicleThrusterBoost {
  bool engaged = 1;
  float output = 2;
  float reserves = 3;
  bool critical = 4;
}

message VehiclePowerState {
  bool powerplants = 1;
  bool engines = 2;
  bool weapons = 3;
  bool coolers = 4;
  bool life_support = 5;
  bool gravity_generators = 6;
  bool sensors = 7;
  bool shield_generators = 8;
  bool shield_emitters = 9;
}

message VehicleAnnunciator {
  enum AnnunciatorState {
    ANNUNCIATOR_STATE_UNSPECIFIED = 0;
    ANNUNCIATOR_STATE_NOMINAL = 1;
    ANNUNCIATOR_STATE_OFF = 2;
    ANNUNCIATOR_STATE_MINOR_FLASHING = 3;
    ANNUNCIATOR_STATE_MINOR_ON = 4;
    ANNUNCIATOR_STATE_MAJOR_FLASHING = 5;
    ANNUNCIATOR_STATE_MAJOR_ON = 6;
  }
  VehicleAnnunciator.AnnunciatorState pwr = 1;
  VehicleAnnunciator.AnnunciatorState wpn = 2;
  VehicleAnnunciator.AnnunciatorState thr = 3;
  VehicleAnnunciator.AnnunciatorState shld = 4;
  VehicleAnnunciator.AnnunciatorState cool = 5;
  VehicleAnnunciator.AnnunciatorState qdrv = 6;
  VehicleAnnunciator.AnnunciatorState radr = 7;
  VehicleAnnunciator.AnnunciatorState prox = 8;
  VehicleAnnunciator.AnnunciatorState hit = 9;
  VehicleAnnunciator.AnnunciatorState misl = 10;
}

message VehicleShields {
  float level = 1;
  repeated float faces = 2;
}

message VehicleMasterModeState {
  VehicleMasterMode mode = 1;
  bool spooled = 2;
}

message VehicleState {
  string name = 1;
  string class_name = 2;
  string manufacturer = 3;
  VehicleType type = 4;
  bool lights_enabled = 5;
  optional VehicleDoorState doors = 6;
  optional VehicleAnnunciator annunciators = 7;
  optional VehicleFlight flight = 8;
  optional VehiclePowerState power = 9;
  optional VehicleShields shields = 10;
  float health = 11;
  optional VehicleMasterModeState master_mode = 12;
}

message VehicleFrame {
  reserved 1;
  VehicleState state = 2;
}

message WeaponsSettings {
  bool fallback_convergence_distance = 1;
  bool magnified_ui = 2;
  bool precision_lines = 3;
  bool staggered_fire = 4;
  bool use_lag_pips = 5;
  bool use_single_pips = 6;
  bool use_fading_pips = 7;
  bool gimbals_locked = 8;
}

message WeaponState {
  string name = 1;
  bool is_powered = 2;
  bool ready_to_fire = 3;
  bool contained_in_preset = 4;
}

message Countermeasures {
  enum CountermeasureType {
    COUNTERMEASURE_TYPE_UNSPECIFIED = 0;
    COUNTERMEASURE_TYPE_DECOY = 1;
    COUNTERMEASURE_TYPE_NOISE = 2;
  }
  Countermeasures.CountermeasureType type = 1;
  uint32 amount = 2;
}

message WeaponsFrame {
  WeaponsSettings settings = 1;
  uint32 preset_index = 2;
  string preset_name = 3;
  repeated WeaponState weapons = 4;
  repeated Countermeasures countermeasures = 5;
}

message GameEvent {
  enum GameEventType {
    GAME_EVENT_TYPE_UNSPECIFIED = 0;
    GAME_EVENT_TYPE_ACTOR_SPAWN = 1;
    GAME_EVENT_TYPE_ACTOR_DEAD = 2;
    GAME_EVENT_TYPE_ACTOR_ENTER_SEAT = 3;
    GAME_EVENT_TYPE_ACTOR_LEAVE_SEAT = 4;
    GAME_EVENT_TYPE_ACTOR_RESPAWN = 5;
    GAME_EVENT_TYPE_ACTOR_DOWNED = 6;
  }
  GameEvent.GameEventType type = 1;
}

message EventsFrame {
  repeated GameEvent events = 1;
}

message AxisFeedback {
  float resistance = 1;
  float damping = 2;
}

message FeedbackAxes {
  AxisFeedback x = 1;
  AxisFeedback y = 2;
  AxisFeedback z = 3;
}

message ForceFeedbackFrame {
  reserved 1;
  FeedbackAxes angular = 2;
  FeedbackAxes linear = 3;
  float gunfire = 4;
  float stick_shaker = 5;
}

message ActorVitals {
  reserved 6;
  Gauge health = 1;
  Gauge oxygen = 2;
  Gauge hunger = 3;
  Gauge thirst = 4;
  Gauge body_temperature = 5;
  float heart_rate = 7;
  float gravity = 8;
  float pressure = 9;
  int32 intoxication_level = 10;
}

message ActorEnvironment {
  float external_temperature = 1;
  float ambient_radiation_rate = 2;
  bool breathable_atmosphere = 3;
}

message ActorState {
  ActorLocomotionState locomotion = 1;
  ActorCrewRole crew_role = 2;
  string seat_name = 3;
  int64 uec_balance = 4;
}

message ActorFrame {
  ActorVitals vitals = 1;
  ActorState state = 2;
  ActorEnvironment environment = 3;
}

message TurretFrame {
  bool light_amplification = 1;
}
```

## Appendix B: Triggerable actions

These are the 112 actions `ListTriggerableActions` returned on PTU 5.0.0
(build 13238477, 2026-11-20). **Always fetch the list at runtime**; this copy is
for reference only. The raw response is in `docs/actions.json` in the reference
project.

⚠ marks destructive actions; see §6.

| Category | Count | Actions |
|---|---|---|
| `lights_controller` | 3 | `v_lights`, `v_lights_off`, `v_lights_on` |
| `player` | 4 | `mobiglas`, `toggle_flashlight`, `v_starmap`, `visor_wipe` |
| `player_emotes` | 34 | `emote_agree`, `emote_angry`, `emote_atease`, `emote_attention`, `emote_blah`, `emote_bored`, `emote_bow`, `emote_burp`, `emote_cheer`, `emote_chicken`, `emote_clap`, `emote_come`, `emote_cry`, `emote_dance`, `emote_disagree`, `emote_failure`, `emote_flex`, `emote_flirt`, `emote_gasp`, `emote_gloat`, `emote_greet`, `emote_laugh`, `emote_launch`, `emote_point`, `emote_rude`, `emote_salute`, `emote_sit`, `emote_sleep`, `emote_smell`, `emote_taunt`, `emote_threaten`, `emote_wait`, `emote_wave`, `emote_whistle` |
| `seat_general` | 17 | `v_eject` ⚠, `v_emergency_exit` ⚠, `v_enter_remote_turret_1`, `v_enter_remote_turret_2`, `v_enter_remote_turret_3`, `v_light_amplification_off`, `v_light_amplification_on`, `v_light_amplification_toggle`, `v_operator_mode_cycle_back`, `v_operator_mode_cycle_forward`, `v_set_flight_mode`, `v_set_guns_mode`, `v_set_mining_mode`, `v_set_quantum_mode`, `v_set_refuel_mode`, `v_set_salvage_mode`, `v_set_scan_mode` |
| `spaceship_docking` | 1 | `v_toggle_docking_request` |
| `spaceship_general` | 11 | `v_close_all_doors`, `v_flightready`, `v_lock_all_doors`, `v_lock_all_ports`, `v_open_all_doors`, `v_self_destruct` ⚠, `v_toggle_all_doorlocks`, `v_toggle_all_doors`, `v_toggle_all_portlocks`, `v_unlock_all_doors`, `v_unlock_all_ports` |
| `spaceship_movement` | 27 | `v_atc_request`, `v_deploy_landing_system`, `v_flight_advanced_hud_off`, `v_flight_advanced_hud_on`, `v_flight_advanced_hud_toggle`, `v_ifcs_gsafe_off`, `v_ifcs_gsafe_on`, `v_ifcs_proximity_assist_off`, `v_ifcs_proximity_assist_on`, `v_ifcs_proximity_assist_toggle`, `v_ifcs_reset_gmeter_max`, `v_ifcs_toggle_esp`, `v_ifcs_toggle_gforce_safety`, `v_ifcs_vector_decoupling_off`, `v_ifcs_vector_decoupling_on`, `v_ifcs_vector_decoupling_toggle`, `v_master_mode_cycle`, `v_master_mode_set_nav`, `v_master_mode_set_scm`, `v_retract_landing_system`, `v_toggle_landing_system`, `v_transform_cycle`, `v_transform_deploy`, `v_transform_retract`, `v_vtol_off`, `v_vtol_on`, `v_vtol_toggle` |
| `spaceship_power` | 12 | `v_power_set_off`, `v_power_set_on`, `v_power_set_shields_off`, `v_power_set_shields_on`, `v_power_set_thrusters_off`, `v_power_set_thrusters_on`, `v_power_set_weapons_off`, `v_power_set_weapons_on`, `v_power_toggle`, `v_power_toggle_shields`, `v_power_toggle_thrusters`, `v_power_toggle_weapons` |
| `spaceship_quantum` | 1 | `v_toggle_qdrive_engagement` |
| `spaceship_radar` | 1 | `v_invoke_ping` (holdable) |
| `spaceship_target_hailing` | 1 | `v_target_hail` |

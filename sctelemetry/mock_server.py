"""A stand-in GameTelemetryService that serves synthetic frames, for developing without the game.

Usage: python -m sctelemetry.mock_server [--port 18090] [--interval-ms 50]
"""

import argparse
import math
import time
from concurrent import futures

import grpc

from . import api_pb2, api_pb2_grpc, types_pb2 as t

MOCK_ACTIONS = [
    ("v_toggle_landing_system", "spaceship_movement", False),
    ("v_vtol_toggle", "spaceship_movement", False),
    ("v_lights", "lights_controller", False),
    ("v_ifcs_toggle_gforce_safety", "spaceship_movement", False),
    ("v_master_mode_cycle", "spaceship_movement", False),
    ("v_toggle_qdrive_engagement", "spaceship_quantum", False),
    ("v_invoke_ping", "spaceship_radar", True),
    ("v_close_all_doors", "spaceship_general", False),
    ("toggle_flashlight", "player", False),
    ("emote_wave", "player_emotes", False),
]


def make_frame(tick: int) -> api_pb2.TelemetryStreamResponse:
    s = tick / 20.0
    ann = t.VehicleAnnunciator.AnnunciatorState
    frame = api_pb2.TelemetryStreamResponse()

    actor = frame.actor
    v = actor.vitals
    v.health.current, v.health.max = 100.0, 100.0
    v.oxygen.current, v.oxygen.max = 80 + 20 * math.sin(s / 10), 100.0
    v.hunger.current, v.hunger.max = 60.0, 100.0
    v.thirst.current, v.thirst.max = 55.0, 100.0
    v.body_temperature.current, v.body_temperature.max = 36.9, 45.0
    v.heart_rate = 72 + 8 * math.sin(s)
    v.gravity, v.pressure = 0.0, 0.0
    actor.state.locomotion = t.ACTOR_LOCOMOTION_STATE_SEATED
    actor.state.crew_role = t.ACTOR_CREW_ROLE_PILOT
    actor.state.seat_name = "Pilot Seat"
    actor.state.uec_balance = 1_234_567
    # 5.0 RC fields
    actor.state.player_name = "MockPilot"
    actor.state.crime_stat = 0
    actor.state.operator_mode = t.ACTOR_OPERATOR_MODE_FLIGHT
    loc = actor.state.location
    for lid, label in (("stanton", "Stanton"), ("crusader", "Crusader"), ("orison", "Orison")):
        loc.hierarchy.add(id=lid, display_name=label)
    loc.jurisdiction.id, loc.jurisdiction.display_name = "crusader_industries", "Crusader Industries"
    loc.armistice_zone = False
    c = actor.state.tracked_contract
    c.revision = 1
    c.details.contract_id = "mock-contract-1"
    c.details.title = "Counter Strike Against Vanduul Raiders"
    c.details.giver_name = "Mock Giver"
    c.details.current_objective.text = "Destroy the second wave"
    c.details.objectives_completed, c.details.objectives_total = 1, 3
    actor.environment.external_temperature = -270.4
    actor.environment.breathable_atmosphere = True

    vs = frame.vehicle.state
    vs.name, vs.class_name, vs.manufacturer = "Mock Gladius", "AEGS_Gladius", "Aegis Dynamics"
    vs.type = t.VEHICLE_TYPE_SPACESHIP
    vs.health = 1.0
    vs.lights_enabled = (tick // 100) % 2 == 0
    vs.doors.open_state = t.VehicleDoorState.DOOR_OPEN_STATE_CLOSED
    vs.doors.lock_state = t.VehicleDoorState.DOOR_LOCK_STATE_LOCKED
    for name in ("powerplants", "engines", "weapons", "coolers", "life_support", "sensors",
                 "shield_generators", "shield_emitters"):
        setattr(vs.power, name, True)
    for name in ("pwr", "wpn", "thr", "shld", "cool", "qdrv", "radr", "prox", "hit", "misl"):
        setattr(vs.annunciators, name, ann.ANNUNCIATOR_STATE_NOMINAL)
    vs.shields.level = 0.9
    vs.shields.faces.extend([0.9, 0.85])
    vs.master_mode.mode = t.VEHICLE_MASTER_MODE_SCM
    vs.master_mode.spooled = True
    qt = vs.quantum_travel
    qt.state = t.QUANTUM_TRAVEL_STATE_TRAVELING if (tick // 200) % 2 else t.QUANTUM_TRAVEL_STATE_IDLE
    if qt.state == t.QUANTUM_TRAVEL_STATE_TRAVELING:
        qt.destination.id, qt.destination.display_name = "ruin_station", "Ruin Station"
        qt.eta_seconds = max(0.0, 110 - (tick % 200) * 0.05)
        qt.remaining_distance_m = qt.eta_seconds * 2.8e6
    fl = vs.flight
    fl.state.is_landed = False
    fl.state.gear = t.VEHICLE_COMPONENT_DEPLOYMENT_STATE_RETRACTED
    fl.settings.ifcs_coupled.enabled = fl.settings.ifcs_coupled.active = True
    fl.settings.ifcs_g_safe.enabled = fl.settings.ifcs_g_safe.active = True
    fi = fl.instruments
    fi.speed = 180 + 40 * math.sin(s / 3)
    fi.hydrogen_fuel, fi.quantum_fuel = 0.95, 0.8
    fi.g_meter.current, fi.g_meter.max = 2.0 + math.sin(s), 9.0
    fi.boost.output, fi.boost.reserves = 0.0, 1.0
    fi.heading = (tick * 0.5) % 360

    w = frame.weapons
    w.preset_index, w.preset_name = 0, "All Guns"
    for i in range(3):
        w.weapons.add(name=f"Mock Repeater {i + 1}", is_powered=True, ready_to_fire=True,
                      contained_in_preset=True)
    w.countermeasures.add(type=t.Countermeasures.COUNTERMEASURE_TYPE_DECOY, amount=16)
    w.countermeasures.add(type=t.Countermeasures.COUNTERMEASURE_TYPE_NOISE, amount=4)

    if tick == 0:
        frame.events.events.add(type=t.GameEvent.GAME_EVENT_TYPE_ACTOR_ENTER_SEAT)

    frame.header.sequence = tick
    frame.header.game_time_unix_ms = int(time.time() * 1000)
    frame.game.state = t.GAME_STATE_IN_GAME
    frame.game.game_mode = "PU"
    frame.game.debug.fps = 60.0
    frame.game.debug.shard_name = "MOCK-USE1-07"

    ff = frame.force_feedback
    ff.angular.x.resistance = ff.angular.y.resistance = 0.3
    ff.stick_shaker = max(0.0, math.sin(s / 2)) * 0.2
    return frame


class MockService(api_pb2_grpc.GameTelemetryServiceServicer):
    def __init__(self, interval_ms: int, passphrase: str | None = None):
        self.interval = interval_ms / 1000.0
        self.passphrase = passphrase

    def _check(self, context):
        """Like the 5.0 RC game: with a passphrase set, every call needs `authorization: Bearer <passphrase>`."""
        if not self.passphrase:
            return
        auth = dict(context.invocation_metadata()).get("authorization", "")
        if auth != f"Bearer {self.passphrase}":
            context.abort(grpc.StatusCode.UNAUTHENTICATED,
                          "Missing or wrong telemetry passphrase. Send 'authorization: Bearer <passphrase>'.")

    def TelemetryStream(self, request, context):
        self._check(context)
        tick = 0
        while context.is_active():
            yield make_frame(tick)
            tick += 1
            time.sleep(self.interval)

    def ListTriggerableActions(self, request, context):
        self._check(context)
        return api_pb2.ListTriggerableActionsResponse(actions=[
            api_pb2.TriggerableAction(action_name=n, category=c, holdable=h)
            for n, c, h in MOCK_ACTIONS
        ])

    def TriggerGameAction(self, request, context):
        self._check(context)
        known = {n: h for n, _, h in MOCK_ACTIONS}
        st = api_pb2.TriggerGameActionStatus
        if request.action_name not in known:
            return api_pb2.TriggerGameActionResponse(status=st.TRIGGER_GAME_ACTION_STATUS_UNKNOWN_ACTION,
                                                     message="unknown action")
        if request.HasField("hold_ms") and not known[request.action_name]:
            return api_pb2.TriggerGameActionResponse(status=st.TRIGGER_GAME_ACTION_STATUS_HOLD_NOT_ALLOWED,
                                                     message="action is not holdable")
        print(f"mock: triggered {request.action_name}"
              + (f" (hold {request.hold_ms} ms)" if request.HasField("hold_ms") else ""), flush=True)
        return api_pb2.TriggerGameActionResponse(status=st.TRIGGER_GAME_ACTION_STATUS_OK, message="ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=18090)
    ap.add_argument("--interval-ms", type=int, default=50)
    ap.add_argument("--passphrase", help="require this passphrase, like the 5.0 RC game")
    args = ap.parse_args()
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=8))
    api_pb2_grpc.add_GameTelemetryServiceServicer_to_server(MockService(args.interval_ms, args.passphrase), server)
    server.add_insecure_port(f"127.0.0.1:{args.port}")
    server.start()
    print(f"mock telemetry server on 127.0.0.1:{args.port}", flush=True)
    server.wait_for_termination()


if __name__ == "__main__":
    main()

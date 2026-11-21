from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class VehicleComponentDeploymentState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VEHICLE_COMPONENT_DEPLOYMENT_STATE_UNSPECIFIED: _ClassVar[VehicleComponentDeploymentState]
    VEHICLE_COMPONENT_DEPLOYMENT_STATE_RETRACTED: _ClassVar[VehicleComponentDeploymentState]
    VEHICLE_COMPONENT_DEPLOYMENT_STATE_DEPLOYING: _ClassVar[VehicleComponentDeploymentState]
    VEHICLE_COMPONENT_DEPLOYMENT_STATE_DEPLOYED: _ClassVar[VehicleComponentDeploymentState]
    VEHICLE_COMPONENT_DEPLOYMENT_STATE_RETRACTING: _ClassVar[VehicleComponentDeploymentState]

class VehicleType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VEHICLE_TYPE_UNSPECIFIED: _ClassVar[VehicleType]
    VEHICLE_TYPE_SPACESHIP: _ClassVar[VehicleType]
    VEHICLE_TYPE_GROUND: _ClassVar[VehicleType]
    VEHICLE_TYPE_GRAVLEV: _ClassVar[VehicleType]
    VEHICLE_TYPE_BOAT: _ClassVar[VehicleType]

class VehicleMasterMode(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VEHICLE_MASTER_MODE_UNSPECIFIED: _ClassVar[VehicleMasterMode]
    VEHICLE_MASTER_MODE_NAVIGATION: _ClassVar[VehicleMasterMode]
    VEHICLE_MASTER_MODE_SCM: _ClassVar[VehicleMasterMode]
    VEHICLE_MASTER_MODE_STEALTH: _ClassVar[VehicleMasterMode]

class ActorLocomotionState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    ACTOR_LOCOMOTION_STATE_UNSPECIFIED: _ClassVar[ActorLocomotionState]
    ACTOR_LOCOMOTION_STATE_ON_FOOT: _ClassVar[ActorLocomotionState]
    ACTOR_LOCOMOTION_STATE_EVA: _ClassVar[ActorLocomotionState]
    ACTOR_LOCOMOTION_STATE_SEATED: _ClassVar[ActorLocomotionState]

class ActorCrewRole(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    ACTOR_CREW_ROLE_UNSPECIFIED: _ClassVar[ActorCrewRole]
    ACTOR_CREW_ROLE_PILOT: _ClassVar[ActorCrewRole]
    ACTOR_CREW_ROLE_GUNNER: _ClassVar[ActorCrewRole]
    ACTOR_CREW_ROLE_CREW: _ClassVar[ActorCrewRole]
VEHICLE_COMPONENT_DEPLOYMENT_STATE_UNSPECIFIED: VehicleComponentDeploymentState
VEHICLE_COMPONENT_DEPLOYMENT_STATE_RETRACTED: VehicleComponentDeploymentState
VEHICLE_COMPONENT_DEPLOYMENT_STATE_DEPLOYING: VehicleComponentDeploymentState
VEHICLE_COMPONENT_DEPLOYMENT_STATE_DEPLOYED: VehicleComponentDeploymentState
VEHICLE_COMPONENT_DEPLOYMENT_STATE_RETRACTING: VehicleComponentDeploymentState
VEHICLE_TYPE_UNSPECIFIED: VehicleType
VEHICLE_TYPE_SPACESHIP: VehicleType
VEHICLE_TYPE_GROUND: VehicleType
VEHICLE_TYPE_GRAVLEV: VehicleType
VEHICLE_TYPE_BOAT: VehicleType
VEHICLE_MASTER_MODE_UNSPECIFIED: VehicleMasterMode
VEHICLE_MASTER_MODE_NAVIGATION: VehicleMasterMode
VEHICLE_MASTER_MODE_SCM: VehicleMasterMode
VEHICLE_MASTER_MODE_STEALTH: VehicleMasterMode
ACTOR_LOCOMOTION_STATE_UNSPECIFIED: ActorLocomotionState
ACTOR_LOCOMOTION_STATE_ON_FOOT: ActorLocomotionState
ACTOR_LOCOMOTION_STATE_EVA: ActorLocomotionState
ACTOR_LOCOMOTION_STATE_SEATED: ActorLocomotionState
ACTOR_CREW_ROLE_UNSPECIFIED: ActorCrewRole
ACTOR_CREW_ROLE_PILOT: ActorCrewRole
ACTOR_CREW_ROLE_GUNNER: ActorCrewRole
ACTOR_CREW_ROLE_CREW: ActorCrewRole

class Availability(_message.Message):
    __slots__ = ("enabled", "active")
    ENABLED_FIELD_NUMBER: _ClassVar[int]
    ACTIVE_FIELD_NUMBER: _ClassVar[int]
    enabled: bool
    active: bool
    def __init__(self, enabled: _Optional[bool] = ..., active: _Optional[bool] = ...) -> None: ...

class Gauge(_message.Message):
    __slots__ = ("current", "max")
    CURRENT_FIELD_NUMBER: _ClassVar[int]
    MAX_FIELD_NUMBER: _ClassVar[int]
    current: float
    max: float
    def __init__(self, current: _Optional[float] = ..., max: _Optional[float] = ...) -> None: ...

class VehicleDoorState(_message.Message):
    __slots__ = ("open_state", "lock_state")
    class DoorOpenState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        DOOR_OPEN_STATE_UNSPECIFIED: _ClassVar[VehicleDoorState.DoorOpenState]
        DOOR_OPEN_STATE_OPENED: _ClassVar[VehicleDoorState.DoorOpenState]
        DOOR_OPEN_STATE_CLOSED: _ClassVar[VehicleDoorState.DoorOpenState]
    DOOR_OPEN_STATE_UNSPECIFIED: VehicleDoorState.DoorOpenState
    DOOR_OPEN_STATE_OPENED: VehicleDoorState.DoorOpenState
    DOOR_OPEN_STATE_CLOSED: VehicleDoorState.DoorOpenState
    class DoorLockState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        DOOR_LOCK_STATE_UNSPECIFIED: _ClassVar[VehicleDoorState.DoorLockState]
        DOOR_LOCK_STATE_UNLOCKED: _ClassVar[VehicleDoorState.DoorLockState]
        DOOR_LOCK_STATE_LOCKED: _ClassVar[VehicleDoorState.DoorLockState]
    DOOR_LOCK_STATE_UNSPECIFIED: VehicleDoorState.DoorLockState
    DOOR_LOCK_STATE_UNLOCKED: VehicleDoorState.DoorLockState
    DOOR_LOCK_STATE_LOCKED: VehicleDoorState.DoorLockState
    OPEN_STATE_FIELD_NUMBER: _ClassVar[int]
    LOCK_STATE_FIELD_NUMBER: _ClassVar[int]
    open_state: VehicleDoorState.DoorOpenState
    lock_state: VehicleDoorState.DoorLockState
    def __init__(self, open_state: _Optional[_Union[VehicleDoorState.DoorOpenState, str]] = ..., lock_state: _Optional[_Union[VehicleDoorState.DoorLockState, str]] = ...) -> None: ...

class VehicleFlightSettings(_message.Message):
    __slots__ = ("ifcs_coupled", "ifcs_esp", "ifcs_gravity_compensation", "ifcs_g_safe", "ifcs_cruise_mode", "ifcs_spacebreak_enables_boost", "ifcs_speed_limiter", "ifcs_proximity_assist", "ifcs_proximity_assist_landing", "ifcs_stability", "ifcs_core", "advanced_hud_enabled_scm", "advanced_hud_enabled_nav", "advanced_hud_labels", "course_prediction", "ifcs_wind_compensation", "ifcs_g_safe_disabled_by_boost", "ifcs_command_behaviour", "flight_light_amplification")
    IFCS_COUPLED_FIELD_NUMBER: _ClassVar[int]
    IFCS_ESP_FIELD_NUMBER: _ClassVar[int]
    IFCS_GRAVITY_COMPENSATION_FIELD_NUMBER: _ClassVar[int]
    IFCS_G_SAFE_FIELD_NUMBER: _ClassVar[int]
    IFCS_CRUISE_MODE_FIELD_NUMBER: _ClassVar[int]
    IFCS_SPACEBREAK_ENABLES_BOOST_FIELD_NUMBER: _ClassVar[int]
    IFCS_SPEED_LIMITER_FIELD_NUMBER: _ClassVar[int]
    IFCS_PROXIMITY_ASSIST_FIELD_NUMBER: _ClassVar[int]
    IFCS_PROXIMITY_ASSIST_LANDING_FIELD_NUMBER: _ClassVar[int]
    IFCS_STABILITY_FIELD_NUMBER: _ClassVar[int]
    IFCS_CORE_FIELD_NUMBER: _ClassVar[int]
    ADVANCED_HUD_ENABLED_SCM_FIELD_NUMBER: _ClassVar[int]
    ADVANCED_HUD_ENABLED_NAV_FIELD_NUMBER: _ClassVar[int]
    ADVANCED_HUD_LABELS_FIELD_NUMBER: _ClassVar[int]
    COURSE_PREDICTION_FIELD_NUMBER: _ClassVar[int]
    IFCS_WIND_COMPENSATION_FIELD_NUMBER: _ClassVar[int]
    IFCS_G_SAFE_DISABLED_BY_BOOST_FIELD_NUMBER: _ClassVar[int]
    IFCS_COMMAND_BEHAVIOUR_FIELD_NUMBER: _ClassVar[int]
    FLIGHT_LIGHT_AMPLIFICATION_FIELD_NUMBER: _ClassVar[int]
    ifcs_coupled: Availability
    ifcs_esp: Availability
    ifcs_gravity_compensation: Availability
    ifcs_g_safe: Availability
    ifcs_cruise_mode: Availability
    ifcs_spacebreak_enables_boost: bool
    ifcs_speed_limiter: Availability
    ifcs_proximity_assist: Availability
    ifcs_proximity_assist_landing: Availability
    ifcs_stability: Availability
    ifcs_core: Availability
    advanced_hud_enabled_scm: bool
    advanced_hud_enabled_nav: bool
    advanced_hud_labels: bool
    course_prediction: bool
    ifcs_wind_compensation: Availability
    ifcs_g_safe_disabled_by_boost: bool
    ifcs_command_behaviour: Availability
    flight_light_amplification: bool
    def __init__(self, ifcs_coupled: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_esp: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_gravity_compensation: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_g_safe: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_cruise_mode: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_spacebreak_enables_boost: _Optional[bool] = ..., ifcs_speed_limiter: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_proximity_assist: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_proximity_assist_landing: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_stability: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_core: _Optional[_Union[Availability, _Mapping]] = ..., advanced_hud_enabled_scm: _Optional[bool] = ..., advanced_hud_enabled_nav: _Optional[bool] = ..., advanced_hud_labels: _Optional[bool] = ..., course_prediction: _Optional[bool] = ..., ifcs_wind_compensation: _Optional[_Union[Availability, _Mapping]] = ..., ifcs_g_safe_disabled_by_boost: _Optional[bool] = ..., ifcs_command_behaviour: _Optional[_Union[Availability, _Mapping]] = ..., flight_light_amplification: _Optional[bool] = ...) -> None: ...

class VehicleFlightState(_message.Message):
    __slots__ = ("is_landed", "gear", "vtol", "transformation")
    IS_LANDED_FIELD_NUMBER: _ClassVar[int]
    GEAR_FIELD_NUMBER: _ClassVar[int]
    VTOL_FIELD_NUMBER: _ClassVar[int]
    TRANSFORMATION_FIELD_NUMBER: _ClassVar[int]
    is_landed: bool
    gear: VehicleComponentDeploymentState
    vtol: VehicleComponentDeploymentState
    transformation: VehicleComponentDeploymentState
    def __init__(self, is_landed: _Optional[bool] = ..., gear: _Optional[_Union[VehicleComponentDeploymentState, str]] = ..., vtol: _Optional[_Union[VehicleComponentDeploymentState, str]] = ..., transformation: _Optional[_Union[VehicleComponentDeploymentState, str]] = ...) -> None: ...

class VehicleFlight(_message.Message):
    __slots__ = ("state", "settings", "instruments")
    STATE_FIELD_NUMBER: _ClassVar[int]
    SETTINGS_FIELD_NUMBER: _ClassVar[int]
    INSTRUMENTS_FIELD_NUMBER: _ClassVar[int]
    state: VehicleFlightState
    settings: VehicleFlightSettings
    instruments: VehicleFlightInstruments
    def __init__(self, state: _Optional[_Union[VehicleFlightState, _Mapping]] = ..., settings: _Optional[_Union[VehicleFlightSettings, _Mapping]] = ..., instruments: _Optional[_Union[VehicleFlightInstruments, _Mapping]] = ...) -> None: ...

class VehicleFlightInstruments(_message.Message):
    __slots__ = ("speed", "hydrogen_fuel", "quantum_fuel", "g_meter", "boost", "altitude", "radar_altitude", "vertical_speed_indicator", "atmospheric_density", "heading")
    SPEED_FIELD_NUMBER: _ClassVar[int]
    HYDROGEN_FUEL_FIELD_NUMBER: _ClassVar[int]
    QUANTUM_FUEL_FIELD_NUMBER: _ClassVar[int]
    G_METER_FIELD_NUMBER: _ClassVar[int]
    BOOST_FIELD_NUMBER: _ClassVar[int]
    ALTITUDE_FIELD_NUMBER: _ClassVar[int]
    RADAR_ALTITUDE_FIELD_NUMBER: _ClassVar[int]
    VERTICAL_SPEED_INDICATOR_FIELD_NUMBER: _ClassVar[int]
    ATMOSPHERIC_DENSITY_FIELD_NUMBER: _ClassVar[int]
    HEADING_FIELD_NUMBER: _ClassVar[int]
    speed: float
    hydrogen_fuel: float
    quantum_fuel: float
    g_meter: Gauge
    boost: VehicleThrusterBoost
    altitude: float
    radar_altitude: float
    vertical_speed_indicator: float
    atmospheric_density: float
    heading: float
    def __init__(self, speed: _Optional[float] = ..., hydrogen_fuel: _Optional[float] = ..., quantum_fuel: _Optional[float] = ..., g_meter: _Optional[_Union[Gauge, _Mapping]] = ..., boost: _Optional[_Union[VehicleThrusterBoost, _Mapping]] = ..., altitude: _Optional[float] = ..., radar_altitude: _Optional[float] = ..., vertical_speed_indicator: _Optional[float] = ..., atmospheric_density: _Optional[float] = ..., heading: _Optional[float] = ...) -> None: ...

class VehicleThrusterBoost(_message.Message):
    __slots__ = ("engaged", "output", "reserves", "critical")
    ENGAGED_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_FIELD_NUMBER: _ClassVar[int]
    RESERVES_FIELD_NUMBER: _ClassVar[int]
    CRITICAL_FIELD_NUMBER: _ClassVar[int]
    engaged: bool
    output: float
    reserves: float
    critical: bool
    def __init__(self, engaged: _Optional[bool] = ..., output: _Optional[float] = ..., reserves: _Optional[float] = ..., critical: _Optional[bool] = ...) -> None: ...

class VehiclePowerState(_message.Message):
    __slots__ = ("powerplants", "engines", "weapons", "coolers", "life_support", "gravity_generators", "sensors", "shield_generators", "shield_emitters")
    POWERPLANTS_FIELD_NUMBER: _ClassVar[int]
    ENGINES_FIELD_NUMBER: _ClassVar[int]
    WEAPONS_FIELD_NUMBER: _ClassVar[int]
    COOLERS_FIELD_NUMBER: _ClassVar[int]
    LIFE_SUPPORT_FIELD_NUMBER: _ClassVar[int]
    GRAVITY_GENERATORS_FIELD_NUMBER: _ClassVar[int]
    SENSORS_FIELD_NUMBER: _ClassVar[int]
    SHIELD_GENERATORS_FIELD_NUMBER: _ClassVar[int]
    SHIELD_EMITTERS_FIELD_NUMBER: _ClassVar[int]
    powerplants: bool
    engines: bool
    weapons: bool
    coolers: bool
    life_support: bool
    gravity_generators: bool
    sensors: bool
    shield_generators: bool
    shield_emitters: bool
    def __init__(self, powerplants: _Optional[bool] = ..., engines: _Optional[bool] = ..., weapons: _Optional[bool] = ..., coolers: _Optional[bool] = ..., life_support: _Optional[bool] = ..., gravity_generators: _Optional[bool] = ..., sensors: _Optional[bool] = ..., shield_generators: _Optional[bool] = ..., shield_emitters: _Optional[bool] = ...) -> None: ...

class VehicleAnnunciator(_message.Message):
    __slots__ = ("pwr", "wpn", "thr", "shld", "cool", "qdrv", "radr", "prox", "hit", "misl")
    class AnnunciatorState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        ANNUNCIATOR_STATE_UNSPECIFIED: _ClassVar[VehicleAnnunciator.AnnunciatorState]
        ANNUNCIATOR_STATE_NOMINAL: _ClassVar[VehicleAnnunciator.AnnunciatorState]
        ANNUNCIATOR_STATE_OFF: _ClassVar[VehicleAnnunciator.AnnunciatorState]
        ANNUNCIATOR_STATE_MINOR_FLASHING: _ClassVar[VehicleAnnunciator.AnnunciatorState]
        ANNUNCIATOR_STATE_MINOR_ON: _ClassVar[VehicleAnnunciator.AnnunciatorState]
        ANNUNCIATOR_STATE_MAJOR_FLASHING: _ClassVar[VehicleAnnunciator.AnnunciatorState]
        ANNUNCIATOR_STATE_MAJOR_ON: _ClassVar[VehicleAnnunciator.AnnunciatorState]
    ANNUNCIATOR_STATE_UNSPECIFIED: VehicleAnnunciator.AnnunciatorState
    ANNUNCIATOR_STATE_NOMINAL: VehicleAnnunciator.AnnunciatorState
    ANNUNCIATOR_STATE_OFF: VehicleAnnunciator.AnnunciatorState
    ANNUNCIATOR_STATE_MINOR_FLASHING: VehicleAnnunciator.AnnunciatorState
    ANNUNCIATOR_STATE_MINOR_ON: VehicleAnnunciator.AnnunciatorState
    ANNUNCIATOR_STATE_MAJOR_FLASHING: VehicleAnnunciator.AnnunciatorState
    ANNUNCIATOR_STATE_MAJOR_ON: VehicleAnnunciator.AnnunciatorState
    PWR_FIELD_NUMBER: _ClassVar[int]
    WPN_FIELD_NUMBER: _ClassVar[int]
    THR_FIELD_NUMBER: _ClassVar[int]
    SHLD_FIELD_NUMBER: _ClassVar[int]
    COOL_FIELD_NUMBER: _ClassVar[int]
    QDRV_FIELD_NUMBER: _ClassVar[int]
    RADR_FIELD_NUMBER: _ClassVar[int]
    PROX_FIELD_NUMBER: _ClassVar[int]
    HIT_FIELD_NUMBER: _ClassVar[int]
    MISL_FIELD_NUMBER: _ClassVar[int]
    pwr: VehicleAnnunciator.AnnunciatorState
    wpn: VehicleAnnunciator.AnnunciatorState
    thr: VehicleAnnunciator.AnnunciatorState
    shld: VehicleAnnunciator.AnnunciatorState
    cool: VehicleAnnunciator.AnnunciatorState
    qdrv: VehicleAnnunciator.AnnunciatorState
    radr: VehicleAnnunciator.AnnunciatorState
    prox: VehicleAnnunciator.AnnunciatorState
    hit: VehicleAnnunciator.AnnunciatorState
    misl: VehicleAnnunciator.AnnunciatorState
    def __init__(self, pwr: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ..., wpn: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ..., thr: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ..., shld: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ..., cool: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ..., qdrv: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ..., radr: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ..., prox: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ..., hit: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ..., misl: _Optional[_Union[VehicleAnnunciator.AnnunciatorState, str]] = ...) -> None: ...

class VehicleShields(_message.Message):
    __slots__ = ("level", "faces")
    LEVEL_FIELD_NUMBER: _ClassVar[int]
    FACES_FIELD_NUMBER: _ClassVar[int]
    level: float
    faces: _containers.RepeatedScalarFieldContainer[float]
    def __init__(self, level: _Optional[float] = ..., faces: _Optional[_Iterable[float]] = ...) -> None: ...

class VehicleMasterModeState(_message.Message):
    __slots__ = ("mode", "spooled")
    MODE_FIELD_NUMBER: _ClassVar[int]
    SPOOLED_FIELD_NUMBER: _ClassVar[int]
    mode: VehicleMasterMode
    spooled: bool
    def __init__(self, mode: _Optional[_Union[VehicleMasterMode, str]] = ..., spooled: _Optional[bool] = ...) -> None: ...

class VehicleState(_message.Message):
    __slots__ = ("name", "class_name", "manufacturer", "type", "lights_enabled", "doors", "annunciators", "flight", "power", "shields", "health", "master_mode")
    NAME_FIELD_NUMBER: _ClassVar[int]
    CLASS_NAME_FIELD_NUMBER: _ClassVar[int]
    MANUFACTURER_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    LIGHTS_ENABLED_FIELD_NUMBER: _ClassVar[int]
    DOORS_FIELD_NUMBER: _ClassVar[int]
    ANNUNCIATORS_FIELD_NUMBER: _ClassVar[int]
    FLIGHT_FIELD_NUMBER: _ClassVar[int]
    POWER_FIELD_NUMBER: _ClassVar[int]
    SHIELDS_FIELD_NUMBER: _ClassVar[int]
    HEALTH_FIELD_NUMBER: _ClassVar[int]
    MASTER_MODE_FIELD_NUMBER: _ClassVar[int]
    name: str
    class_name: str
    manufacturer: str
    type: VehicleType
    lights_enabled: bool
    doors: VehicleDoorState
    annunciators: VehicleAnnunciator
    flight: VehicleFlight
    power: VehiclePowerState
    shields: VehicleShields
    health: float
    master_mode: VehicleMasterModeState
    def __init__(self, name: _Optional[str] = ..., class_name: _Optional[str] = ..., manufacturer: _Optional[str] = ..., type: _Optional[_Union[VehicleType, str]] = ..., lights_enabled: _Optional[bool] = ..., doors: _Optional[_Union[VehicleDoorState, _Mapping]] = ..., annunciators: _Optional[_Union[VehicleAnnunciator, _Mapping]] = ..., flight: _Optional[_Union[VehicleFlight, _Mapping]] = ..., power: _Optional[_Union[VehiclePowerState, _Mapping]] = ..., shields: _Optional[_Union[VehicleShields, _Mapping]] = ..., health: _Optional[float] = ..., master_mode: _Optional[_Union[VehicleMasterModeState, _Mapping]] = ...) -> None: ...

class VehicleFrame(_message.Message):
    __slots__ = ("state",)
    STATE_FIELD_NUMBER: _ClassVar[int]
    state: VehicleState
    def __init__(self, state: _Optional[_Union[VehicleState, _Mapping]] = ...) -> None: ...

class WeaponsSettings(_message.Message):
    __slots__ = ("fallback_convergence_distance", "magnified_ui", "precision_lines", "staggered_fire", "use_lag_pips", "use_single_pips", "use_fading_pips", "gimbals_locked")
    FALLBACK_CONVERGENCE_DISTANCE_FIELD_NUMBER: _ClassVar[int]
    MAGNIFIED_UI_FIELD_NUMBER: _ClassVar[int]
    PRECISION_LINES_FIELD_NUMBER: _ClassVar[int]
    STAGGERED_FIRE_FIELD_NUMBER: _ClassVar[int]
    USE_LAG_PIPS_FIELD_NUMBER: _ClassVar[int]
    USE_SINGLE_PIPS_FIELD_NUMBER: _ClassVar[int]
    USE_FADING_PIPS_FIELD_NUMBER: _ClassVar[int]
    GIMBALS_LOCKED_FIELD_NUMBER: _ClassVar[int]
    fallback_convergence_distance: bool
    magnified_ui: bool
    precision_lines: bool
    staggered_fire: bool
    use_lag_pips: bool
    use_single_pips: bool
    use_fading_pips: bool
    gimbals_locked: bool
    def __init__(self, fallback_convergence_distance: _Optional[bool] = ..., magnified_ui: _Optional[bool] = ..., precision_lines: _Optional[bool] = ..., staggered_fire: _Optional[bool] = ..., use_lag_pips: _Optional[bool] = ..., use_single_pips: _Optional[bool] = ..., use_fading_pips: _Optional[bool] = ..., gimbals_locked: _Optional[bool] = ...) -> None: ...

class WeaponState(_message.Message):
    __slots__ = ("name", "is_powered", "ready_to_fire", "contained_in_preset")
    NAME_FIELD_NUMBER: _ClassVar[int]
    IS_POWERED_FIELD_NUMBER: _ClassVar[int]
    READY_TO_FIRE_FIELD_NUMBER: _ClassVar[int]
    CONTAINED_IN_PRESET_FIELD_NUMBER: _ClassVar[int]
    name: str
    is_powered: bool
    ready_to_fire: bool
    contained_in_preset: bool
    def __init__(self, name: _Optional[str] = ..., is_powered: _Optional[bool] = ..., ready_to_fire: _Optional[bool] = ..., contained_in_preset: _Optional[bool] = ...) -> None: ...

class Countermeasures(_message.Message):
    __slots__ = ("type", "amount")
    class CountermeasureType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        COUNTERMEASURE_TYPE_UNSPECIFIED: _ClassVar[Countermeasures.CountermeasureType]
        COUNTERMEASURE_TYPE_DECOY: _ClassVar[Countermeasures.CountermeasureType]
        COUNTERMEASURE_TYPE_NOISE: _ClassVar[Countermeasures.CountermeasureType]
    COUNTERMEASURE_TYPE_UNSPECIFIED: Countermeasures.CountermeasureType
    COUNTERMEASURE_TYPE_DECOY: Countermeasures.CountermeasureType
    COUNTERMEASURE_TYPE_NOISE: Countermeasures.CountermeasureType
    TYPE_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    type: Countermeasures.CountermeasureType
    amount: int
    def __init__(self, type: _Optional[_Union[Countermeasures.CountermeasureType, str]] = ..., amount: _Optional[int] = ...) -> None: ...

class WeaponsFrame(_message.Message):
    __slots__ = ("settings", "preset_index", "preset_name", "weapons", "countermeasures")
    SETTINGS_FIELD_NUMBER: _ClassVar[int]
    PRESET_INDEX_FIELD_NUMBER: _ClassVar[int]
    PRESET_NAME_FIELD_NUMBER: _ClassVar[int]
    WEAPONS_FIELD_NUMBER: _ClassVar[int]
    COUNTERMEASURES_FIELD_NUMBER: _ClassVar[int]
    settings: WeaponsSettings
    preset_index: int
    preset_name: str
    weapons: _containers.RepeatedCompositeFieldContainer[WeaponState]
    countermeasures: _containers.RepeatedCompositeFieldContainer[Countermeasures]
    def __init__(self, settings: _Optional[_Union[WeaponsSettings, _Mapping]] = ..., preset_index: _Optional[int] = ..., preset_name: _Optional[str] = ..., weapons: _Optional[_Iterable[_Union[WeaponState, _Mapping]]] = ..., countermeasures: _Optional[_Iterable[_Union[Countermeasures, _Mapping]]] = ...) -> None: ...

class GameEvent(_message.Message):
    __slots__ = ("type",)
    class GameEventType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        GAME_EVENT_TYPE_UNSPECIFIED: _ClassVar[GameEvent.GameEventType]
        GAME_EVENT_TYPE_ACTOR_SPAWN: _ClassVar[GameEvent.GameEventType]
        GAME_EVENT_TYPE_ACTOR_DEAD: _ClassVar[GameEvent.GameEventType]
        GAME_EVENT_TYPE_ACTOR_ENTER_SEAT: _ClassVar[GameEvent.GameEventType]
        GAME_EVENT_TYPE_ACTOR_LEAVE_SEAT: _ClassVar[GameEvent.GameEventType]
        GAME_EVENT_TYPE_ACTOR_RESPAWN: _ClassVar[GameEvent.GameEventType]
        GAME_EVENT_TYPE_ACTOR_DOWNED: _ClassVar[GameEvent.GameEventType]
    GAME_EVENT_TYPE_UNSPECIFIED: GameEvent.GameEventType
    GAME_EVENT_TYPE_ACTOR_SPAWN: GameEvent.GameEventType
    GAME_EVENT_TYPE_ACTOR_DEAD: GameEvent.GameEventType
    GAME_EVENT_TYPE_ACTOR_ENTER_SEAT: GameEvent.GameEventType
    GAME_EVENT_TYPE_ACTOR_LEAVE_SEAT: GameEvent.GameEventType
    GAME_EVENT_TYPE_ACTOR_RESPAWN: GameEvent.GameEventType
    GAME_EVENT_TYPE_ACTOR_DOWNED: GameEvent.GameEventType
    TYPE_FIELD_NUMBER: _ClassVar[int]
    type: GameEvent.GameEventType
    def __init__(self, type: _Optional[_Union[GameEvent.GameEventType, str]] = ...) -> None: ...

class EventsFrame(_message.Message):
    __slots__ = ("events",)
    EVENTS_FIELD_NUMBER: _ClassVar[int]
    events: _containers.RepeatedCompositeFieldContainer[GameEvent]
    def __init__(self, events: _Optional[_Iterable[_Union[GameEvent, _Mapping]]] = ...) -> None: ...

class AxisFeedback(_message.Message):
    __slots__ = ("resistance", "damping")
    RESISTANCE_FIELD_NUMBER: _ClassVar[int]
    DAMPING_FIELD_NUMBER: _ClassVar[int]
    resistance: float
    damping: float
    def __init__(self, resistance: _Optional[float] = ..., damping: _Optional[float] = ...) -> None: ...

class FeedbackAxes(_message.Message):
    __slots__ = ("x", "y", "z")
    X_FIELD_NUMBER: _ClassVar[int]
    Y_FIELD_NUMBER: _ClassVar[int]
    Z_FIELD_NUMBER: _ClassVar[int]
    x: AxisFeedback
    y: AxisFeedback
    z: AxisFeedback
    def __init__(self, x: _Optional[_Union[AxisFeedback, _Mapping]] = ..., y: _Optional[_Union[AxisFeedback, _Mapping]] = ..., z: _Optional[_Union[AxisFeedback, _Mapping]] = ...) -> None: ...

class ForceFeedbackFrame(_message.Message):
    __slots__ = ("angular", "linear", "gunfire", "stick_shaker")
    ANGULAR_FIELD_NUMBER: _ClassVar[int]
    LINEAR_FIELD_NUMBER: _ClassVar[int]
    GUNFIRE_FIELD_NUMBER: _ClassVar[int]
    STICK_SHAKER_FIELD_NUMBER: _ClassVar[int]
    angular: FeedbackAxes
    linear: FeedbackAxes
    gunfire: float
    stick_shaker: float
    def __init__(self, angular: _Optional[_Union[FeedbackAxes, _Mapping]] = ..., linear: _Optional[_Union[FeedbackAxes, _Mapping]] = ..., gunfire: _Optional[float] = ..., stick_shaker: _Optional[float] = ...) -> None: ...

class ActorVitals(_message.Message):
    __slots__ = ("health", "oxygen", "hunger", "thirst", "body_temperature", "heart_rate", "gravity", "pressure", "intoxication_level")
    HEALTH_FIELD_NUMBER: _ClassVar[int]
    OXYGEN_FIELD_NUMBER: _ClassVar[int]
    HUNGER_FIELD_NUMBER: _ClassVar[int]
    THIRST_FIELD_NUMBER: _ClassVar[int]
    BODY_TEMPERATURE_FIELD_NUMBER: _ClassVar[int]
    HEART_RATE_FIELD_NUMBER: _ClassVar[int]
    GRAVITY_FIELD_NUMBER: _ClassVar[int]
    PRESSURE_FIELD_NUMBER: _ClassVar[int]
    INTOXICATION_LEVEL_FIELD_NUMBER: _ClassVar[int]
    health: Gauge
    oxygen: Gauge
    hunger: Gauge
    thirst: Gauge
    body_temperature: Gauge
    heart_rate: float
    gravity: float
    pressure: float
    intoxication_level: int
    def __init__(self, health: _Optional[_Union[Gauge, _Mapping]] = ..., oxygen: _Optional[_Union[Gauge, _Mapping]] = ..., hunger: _Optional[_Union[Gauge, _Mapping]] = ..., thirst: _Optional[_Union[Gauge, _Mapping]] = ..., body_temperature: _Optional[_Union[Gauge, _Mapping]] = ..., heart_rate: _Optional[float] = ..., gravity: _Optional[float] = ..., pressure: _Optional[float] = ..., intoxication_level: _Optional[int] = ...) -> None: ...

class ActorEnvironment(_message.Message):
    __slots__ = ("external_temperature", "ambient_radiation_rate", "breathable_atmosphere")
    EXTERNAL_TEMPERATURE_FIELD_NUMBER: _ClassVar[int]
    AMBIENT_RADIATION_RATE_FIELD_NUMBER: _ClassVar[int]
    BREATHABLE_ATMOSPHERE_FIELD_NUMBER: _ClassVar[int]
    external_temperature: float
    ambient_radiation_rate: float
    breathable_atmosphere: bool
    def __init__(self, external_temperature: _Optional[float] = ..., ambient_radiation_rate: _Optional[float] = ..., breathable_atmosphere: _Optional[bool] = ...) -> None: ...

class ActorState(_message.Message):
    __slots__ = ("locomotion", "crew_role", "seat_name", "uec_balance")
    LOCOMOTION_FIELD_NUMBER: _ClassVar[int]
    CREW_ROLE_FIELD_NUMBER: _ClassVar[int]
    SEAT_NAME_FIELD_NUMBER: _ClassVar[int]
    UEC_BALANCE_FIELD_NUMBER: _ClassVar[int]
    locomotion: ActorLocomotionState
    crew_role: ActorCrewRole
    seat_name: str
    uec_balance: int
    def __init__(self, locomotion: _Optional[_Union[ActorLocomotionState, str]] = ..., crew_role: _Optional[_Union[ActorCrewRole, str]] = ..., seat_name: _Optional[str] = ..., uec_balance: _Optional[int] = ...) -> None: ...

class ActorFrame(_message.Message):
    __slots__ = ("vitals", "state", "environment")
    VITALS_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    ENVIRONMENT_FIELD_NUMBER: _ClassVar[int]
    vitals: ActorVitals
    state: ActorState
    environment: ActorEnvironment
    def __init__(self, vitals: _Optional[_Union[ActorVitals, _Mapping]] = ..., state: _Optional[_Union[ActorState, _Mapping]] = ..., environment: _Optional[_Union[ActorEnvironment, _Mapping]] = ...) -> None: ...

class TurretFrame(_message.Message):
    __slots__ = ("light_amplification",)
    LIGHT_AMPLIFICATION_FIELD_NUMBER: _ClassVar[int]
    light_amplification: bool
    def __init__(self, light_amplification: _Optional[bool] = ...) -> None: ...

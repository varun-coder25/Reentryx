from dataclasses import dataclass


@dataclass
class VehicleProfile:
    name: str
    mass: float
    area: float
    drag_coefficient: float
    nose_radius: float

    # Prototype structural limits
    structural_q_limit: float
    thermal_limit: float


@dataclass
class InitialState:
    altitude_km: float
    velocity_kms: float
    entry_angle_deg: float
    latitude_deg: float
    longitude_deg: float


@dataclass
class MissionProfile:
    name: str
    launch_vehicle: str
    payload: str
    mission_date: str
    scenario_type: str
    description: str
    vehicle: VehicleProfile
    initial_state: InitialState


FALCON_HEAVY_ROMAN = MissionProfile(
    name="Falcon Heavy – Roman Space Telescope",

    launch_vehicle="SpaceX Falcon Heavy",

    payload="NASA Nancy Grace Roman Space Telescope",

    mission_date="2026-08-30",

    scenario_type="Counterfactual Re-entry Assessment",

    description=(
        "Public-data case study based on the Falcon Heavy "
        "Roman mission. The re-entry parameters below are "
        "simulation assumptions for demonstrating the "
        "risk-assessment pipeline and are not SpaceX telemetry."
    ),

    vehicle=VehicleProfile(
        name="Falcon 9 Second Stage",

        mass=3900.0,

        area=10.0,

        drag_coefficient=1.2,

        nose_radius=0.5,

        # Prototype reference limits.
        # These are configurable assumptions, not
        # certified structural limits for Falcon Heavy.
        structural_q_limit=50_000.0,

        thermal_limit=1_000_000.0
    ),

    initial_state=InitialState(
        altitude_km=120.0,

        velocity_kms=7.6,

        entry_angle_deg=-2.8,

        latitude_deg=28.5,

        longitude_deg=-80.6
    )
)


def get_demo_mission():
    """
    Return the default SIH demonstration mission.
    """

    return FALCON_HEAVY_ROMAN
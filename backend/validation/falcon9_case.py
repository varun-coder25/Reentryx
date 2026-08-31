from dataclasses import dataclass


@dataclass
class Falcon9InitialState:
    """
    Reconstructed Falcon 9 validation starting state.

    The TLE epoch state is retained separately from the
    atmospheric-interface state used for trajectory validation.
    """

    # Atmospheric validation state is used by default.
    heading_deg: float = 86.12
    altitude_km: float = 85.247469
    velocity_kms: float = 7.480876

    latitude_deg: float = 53.178484
    longitude_deg: float = -1.758132

    entry_angle_deg: float = -2.80

    # Original TLE epoch state.
    tle_altitude_km: float = 143.888
    tle_velocity_kms: float = 7.831

    tle_latitude_deg: float = 50.21461
    tle_longitude_deg: float = -0.57115


@dataclass
class Falcon9Vehicle:
    """
    Falcon 9 second-stage reference vehicle used
    for the validation demonstration.
    """

    name: str = "Falcon 9 R/B"

    mass_kg: float = 3900.0
    area_m2: float = 10.52

    drag_coefficient: float = 1.20
    nose_radius_m: float = 0.50

    @property
    def mass(self):
        return self.mass_kg

    @property
    def area(self):
        return self.area_m2


@dataclass
class Falcon9ValidationMission:
    """
    Falcon 9 R/B 62878 validation case.
    """

    name: str = (
        "Falcon 9 R/B 62878 – "
        "February 19, 2025 Re-entry"
    )

    vehicle: Falcon9Vehicle = None
    initial_state: Falcon9InitialState = None

    def __post_init__(self):

        if self.vehicle is None:

            self.vehicle = (
                Falcon9Vehicle()
            )

        if self.initial_state is None:

            self.initial_state = (
                Falcon9InitialState()
            )


def get_falcon9_validation_mission():
    """
    Return the reconstructed Falcon 9 validation case.
    """

    return Falcon9ValidationMission()


def print_validation_case():

    mission = (
        get_falcon9_validation_mission()
    )

    state = mission.initial_state
    vehicle = mission.vehicle

    print(
        "\nFALCON 9 VALIDATION CASE"
    )

    print("=" * 80)

    print(
        f"Mission: {mission.name}"
    )

    print(
        "Object: Falcon 9 R/B"
    )

    print(
        "NORAD ID: 62878"
    )

    print(
        "COSPAR ID: 2025-022Y"
    )

    print()

    print(
        "TLE EPOCH STATE"
    )

    print("-" * 80)

    print(
        f"Altitude: "
        f"{state.tle_altitude_km:.3f} km"
    )

    print(
        f"Velocity: "
        f"{state.tle_velocity_kms:.3f} km/s"
    )

    print(
        f"Latitude: "
        f"{state.tle_latitude_deg:.5f}°"
    )

    print(
        f"Longitude: "
        f"{state.tle_longitude_deg:.5f}°"
    )

    print()

    print(
        "ATMOSPHERIC VALIDATION STATE"
    )

    print("-" * 80)

    print(
        f"Altitude: "
        f"{state.altitude_km:.3f} km"
    )

    print(
        f"Velocity: "
        f"{state.velocity_kms:.3f} km/s"
    )

    print(
        f"Latitude: "
        f"{state.latitude_deg:.5f}°"
    )

    print(
        f"Longitude: "
        f"{state.longitude_deg:.5f}°"
    )

    print(
        f"Entry angle assumption: "
        f"{state.entry_angle_deg:.2f}°"
    )

    print(
        f"Initial ground-track heading: "
        f"{state.heading_deg:.2f}°"
    )

    print()

    print(
        "VALIDATION VEHICLE"
    )

    print("-" * 80)

    print(
        f"Reference mass: "
        f"{vehicle.mass_kg:.1f} kg"
    )

    print(
        f"Reference area: "
        f"{vehicle.area_m2:.2f} m²"
    )

    print(
        f"Drag coefficient: "
        f"{vehicle.drag_coefficient:.2f}"
    )

    print(
        f"Nose radius: "
        f"{vehicle.nose_radius_m:.2f} m"
    )

    print()

    print(
        "IMPORTANT:"
    )

    print(
        "The TLE epoch state is retained as the "
        "original orbital reference."
    )

    print(
        "The atmospheric validation state is "
        "reconstructed from the first published "
        "ballistic-fit trajectory point."
    )

    print(
        "This prevents an orbital TLE state from "
        "being incorrectly treated as an atmospheric "
        "interface state."
    )


if __name__ == "__main__":

    print_validation_case()
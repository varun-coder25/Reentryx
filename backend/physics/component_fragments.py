from dataclasses import dataclass
import math

from components.component_database import get_components
from physics.component_separation import (
    analyze_all_components,
)
from physics.trajectory import simulate_reentry
from physics.heating import calculate_heating_history
from physics.breakup import dynamic_pressure
from missions import get_demo_mission


@dataclass
class ComponentFragment:
    """
    A fragment produced from an identifiable vehicle component.

    Unlike the old random fragment model, every fragment here
    corresponds to an actual component in the component database.
    """

    fragment_id: str
    component_name: str
    category: str

    mass_kg: float
    area_m2: float
    drag_coefficient: float
    ballistic_coefficient: float

    breakup_altitude_km: float
    breakup_velocity_km_s: float

    material: str
    confidence: str


def calculate_ballistic_coefficient(
    mass_kg,
    area_m2,
    drag_coefficient
):
    """
    B = Cd * A / m
    """

    if mass_kg <= 0:
        return 0.0

    return (
        drag_coefficient
        * area_m2
        / mass_kg
    )


def create_component_fragment(
    component,
    breakup_point,
    drag_coefficient
):
    """
    Convert a separated vehicle component into a fragment.
    """

    if component.effective_aerodynamic_area_m2 is not None:

        area = (
            component.effective_aerodynamic_area_m2
        )

    elif component.characteristic_length_m:

        area = (
            component.characteristic_length_m ** 2
        )

    else:

        area = 0.1

    mass = component.nominal_mass_kg

    ballistic_coefficient = (
        calculate_ballistic_coefficient(
            mass,
            area,
            drag_coefficient
        )
    )

    return ComponentFragment(

        fragment_id=(
            component.name
            .replace(" ", "_")
            .replace("/", "_")
            .replace("-", "_")
        ),

        component_name=component.name,

        category=component.category,

        mass_kg=mass,

        area_m2=area,

        drag_coefficient=drag_coefficient,

        ballistic_coefficient=ballistic_coefficient,

        breakup_altitude_km=(
            breakup_point["altitude"] / 1000.0
        ),

        breakup_velocity_km_s=(
            breakup_point["velocity"] / 1000.0
        ),

        material=component.material,

        confidence=component.confidence
    )


def generate_component_fragments(
    components,
    separation_results,
    breakup_point,
    drag_coefficient
):
    """
    Generate fragments only from components whose
    separation probability exceeds 50%.

    The fragment identity therefore comes directly
    from the component database.
    """

    fragments = []

    for component in components:

        matching_result = None

        for result in separation_results:

            if result["component"] == component.name:

                matching_result = result
                break

        if matching_result is None:
            continue

        probability = (
            matching_result[
                "separation_probability"
            ]
        )

        if probability < 0.50:
            continue

        fragment = create_component_fragment(
            component,
            breakup_point,
            drag_coefficient
        )

        fragments.append(fragment)

    return fragments


def print_fragments(
    fragments
):
    """
    Print generated component fragments.
    """

    print(
        "\nCOMPONENT-DERIVED FRAGMENTATION"
    )

    print("=" * 105)

    print(
        f"{'ID':<35}"
        f"{'Mass':>12}"
        f"{'Area':>12}"
        f"{'Velocity':>14}"
        f"{'Ballistic Coeff.':>20}"
    )

    print("-" * 105)

    for fragment in fragments:

        print(
            f"{fragment.fragment_id:<35}"
            f"{fragment.mass_kg:>12.1f}"
            f"{fragment.area_m2:>12.2f}"
            f"{fragment.breakup_velocity_km_s:>12.3f} km/s"
            f"{fragment.ballistic_coefficient * 1000:>17.2f}"
            f" x10^-3"
        )

    print("-" * 105)

    total_mass = sum(
        fragment.mass_kg
        for fragment in fragments
    )

    print(
        f"Generated component fragments: "
        f"{len(fragments)}"
    )

    print(
        f"Mass represented by fragments: "
        f"{total_mass:.1f} kg"
    )


def run_component_fragmentation(mission=None):

    if mission is None:
        mission = get_demo_mission()

    

    components = get_components()

    # -----------------------------------------------------------
    # Whole-stage trajectory
    # -----------------------------------------------------------

    trajectory = simulate_reentry(
        mission
    )

    # -----------------------------------------------------------
    # Heating
    # -----------------------------------------------------------

    heated_trajectory = (
        calculate_heating_history(
            trajectory,
            nose_radius=(
                mission.vehicle.nose_radius_m
            )
        )
    )

    # -----------------------------------------------------------
    # Dynamic pressure
    # -----------------------------------------------------------

    for point in heated_trajectory:

        point["dynamic_pressure"] = (
            dynamic_pressure(
                point["density"],
                point["velocity"]
            )
        )

    # -----------------------------------------------------------
    # Locate the same breakup condition used by
    # component_separation.py.
    # -----------------------------------------------------------

    breakup_point = max(
        heated_trajectory,
        key=lambda point:
        0.65 * point["dynamic_pressure"]
        + 0.35 * point["heating_rate"]
    )

    # -----------------------------------------------------------
    # Component separation
    # -----------------------------------------------------------

    separation_results = (
        analyze_all_components(
            components,
            breakup_point
        )
    )

    # -----------------------------------------------------------
    # Convert separated components into fragments
    # -----------------------------------------------------------

    fragments = generate_component_fragments(
        components,
        separation_results,
        breakup_point,
        mission.vehicle.drag_coefficient
    )

    return (
        mission,
        breakup_point,
        separation_results,
        fragments
    )


if __name__ == "__main__":

    (
        mission,
        breakup_point,
        separation_results,
        fragments
    ) = run_component_fragmentation()

    print(
        "\nCOMPONENT-DERIVED FRAGMENT MODEL"
    )

    print("=" * 90)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Breakup altitude: "
        f"{breakup_point['altitude'] / 1000:.2f} km"
    )

    print(
        f"Breakup velocity: "
        f"{breakup_point['velocity'] / 1000:.3f} km/s"
    )

    print(
        f"Dynamic pressure: "
        f"{breakup_point['dynamic_pressure'] / 1000:.2f} kPa"
    )

    print(
        f"Heating rate: "
        f"{breakup_point['heating_rate'] / 1_000_000:.3f} MW/m²"
    )

    print_fragments(
        fragments
    )

    print(
        "\nCOMPONENT SOURCES"
    )

    print("-" * 90)

    for fragment in fragments:

        print(
            f"{fragment.component_name}"
            f" → {fragment.category}"
            f" → {fragment.material}"
        )

    print(
        "\nNOTE:"
    )

    print(
        "Fragments are derived from identifiable "
        "vehicle components rather than randomly "
        "generated. Separation is based on the "
        "reduced-order component separation model."
    )

    print(
        "The current model represents each separated "
        "component as one coherent fragment. "
        "Secondary fragmentation will be modeled "
        "separately."
    )
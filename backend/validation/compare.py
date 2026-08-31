from validation.falcon9_reentry import (
    get_observed_families,
    get_observation_constraints
)

from components.component_database import (
    get_components
)

from physics.component_separation import (
    calculate_component_area,
    analyze_all_components
)

from physics.trajectory import (
    simulate_reentry
)

from physics.heating import (
    calculate_heating_history
)

from physics.breakup import (
    dynamic_pressure
)

from missions import get_demo_mission


# ---------------------------------------------------------------
# Ballistic coefficient
#
# B = Cd * A / m
#
# Units:
#   m^2 / kg
#
# The published Falcon observations are displayed in
# 10^-3 m^2/kg, so we convert our result for comparison.
# ---------------------------------------------------------------

def ballistic_coefficient(
    mass_kg,
    area_m2,
    drag_coefficient
):

    if mass_kg <= 0:
        return 0.0

    return (
        drag_coefficient
        * area_m2
        / mass_kg
    )


def percent_difference(
    predicted,
    observed
):

    if observed == 0:
        return None

    return (
        abs(predicted - observed)
        / abs(observed)
        * 100.0
    )


def find_component(
    components,
    name
):

    for component in components:

        if component.name == name:
            return component

    raise ValueError(
        f"Component not found: {name}"
    )


def build_model_results():

    mission = get_demo_mission()

    trajectory = simulate_reentry(
        mission
    )

    heated_trajectory = (
        calculate_heating_history(
            trajectory,
            nose_radius=(
                mission.vehicle.nose_radius
            )
        )
    )

    for point in heated_trajectory:

        point["dynamic_pressure"] = (
            dynamic_pressure(
                point["density"],
                point["velocity"]
            )
        )

    # Use the same breakup point used by
    # component separation.
    breakup_point = max(
        heated_trajectory,
        key=lambda point:
        0.65 * point["dynamic_pressure"]
        + 0.35 * point["heating_rate"]
    )

    components = get_components()

    separation_results = (
        analyze_all_components(
            components,
            breakup_point
        )
    )

    return (
        mission,
        breakup_point,
        components,
        separation_results
    )


def compare():

    (
        mission,
        breakup_point,
        components,
        separation_results
    ) = build_model_results()

    observed_families = (
        get_observed_families()
    )

    constraints = (
        get_observation_constraints()
    )

    print(
        "\nFALCON 9 RE-ENTRY MODEL VALIDATION"
    )

    print("=" * 95)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Model breakup altitude: "
        f"{breakup_point['altitude'] / 1000:.2f} km"
    )

    print(
        f"Observed fragmentation range: "
        f"{constraints['fragmentation_observation_range_km'][0]:.1f}"
        f" - "
        f"{constraints['fragmentation_observation_range_km'][1]:.1f}"
        f" km"
    )

    print(
        f"Observed optical peak: "
        f"{constraints['peak_fragmentation_altitude_km']:.1f} km"
    )

    print(
        f"Model dynamic pressure: "
        f"{breakup_point['dynamic_pressure'] / 1000:.2f} kPa"
    )

    print(
        "\nBREAKUP ALTITUDE VALIDATION"
    )

    print("-" * 95)

    lower, upper = (
        constraints[
            "fragmentation_observation_range_km"
        ]
    )

    model_altitude = (
        breakup_point["altitude"]
        / 1000.0
    )

    if lower <= model_altitude <= upper:

        print(
            "RESULT: MODEL BREAKUP IS "
            "WITHIN OBSERVED FRAGMENTATION RANGE"
        )

    else:

        print(
            "RESULT: MODEL BREAKUP IS "
            "OUTSIDE OBSERVED RANGE"
        )

    peak_difference = abs(
        model_altitude
        - constraints[
            "peak_fragmentation_altitude_km"
        ]
    )

    print(
        f"Distance from observed optical peak: "
        f"{peak_difference:.2f} km"
    )

    # -----------------------------------------------------------
    # Map observed families to our component model.
    # -----------------------------------------------------------

    print(
        "\nFRAGMENT FAMILY VALIDATION"
    )

    print("-" * 95)

    print(
        f"{'Observed Family':<18}"
        f"{'Observed Component':<28}"
        f"{'Model Component':<32}"
        f"{'Model BC':>12}"
    )

    print("-" * 95)

    # F2 = propellant tank assembly
    # We model the two propellant tanks separately,
    # so also calculate their combined ballistic coefficient.
    lox = find_component(
        components,
        "LOX Tank"
    )

    fuel = find_component(
        components,
        "RP-1 Fuel Tank"
    )

    engine = find_component(
        components,
        "Merlin Vacuum Engine"
    )

    lox_area = (
    lox.effective_aerodynamic_area_m2
    if lox.effective_aerodynamic_area_m2 is not None
    else calculate_component_area(lox)
)

    fuel_area = (
    fuel.effective_aerodynamic_area_m2
    if fuel.effective_aerodynamic_area_m2 is not None
    else calculate_component_area(fuel)
)

    engine_area = (
    engine.effective_aerodynamic_area_m2
    if engine.effective_aerodynamic_area_m2 is not None
    else calculate_component_area(engine)
)

    tank_mass = (
        lox.nominal_mass_kg
        + fuel.nominal_mass_kg
    )

    tank_area = (
        lox_area
        + fuel_area
    )

    tank_bc = ballistic_coefficient(
        tank_mass,
        tank_area,
        mission.vehicle.drag_coefficient
    )

    engine_bc = ballistic_coefficient(
        engine.nominal_mass_kg,
        engine_area,
        mission.vehicle.drag_coefficient
    )

    print(
        f"{'F1':<18}"
        f"{'MVac engine':<28}"
        f"{'Merlin Vacuum Engine':<32}"
        f"{engine_bc * 1000:>10.2f}"
        f" x10^-3"
    )

    print(
        f"{'F2':<18}"
        f"{'Propellant tank assembly':<28}"
        f"{'LOX + RP-1 tanks':<32}"
        f"{tank_bc * 1000:>10.2f}"
        f" x10^-3"
    )

    # -----------------------------------------------------------
    # Quantitative comparison
    # -----------------------------------------------------------

    f1 = observed_families[0]
    f2 = observed_families[1]

    f1_error = percent_difference(
        engine_bc * 1000,
        f1.initial_ballistic_coefficient
    )

    f2_error = percent_difference(
        tank_bc * 1000,
        f2.initial_ballistic_coefficient
    )

    print(
        "\nBALLISTIC COEFFICIENT COMPARISON"
    )

    print("-" * 95)

    print(
        f"F1 observed:       "
        f"{f1.initial_ballistic_coefficient:.2f}"
        f" x10^-3 m²/kg"
    )

    print(
        f"F1 model:          "
        f"{engine_bc * 1000:.2f}"
        f" x10^-3 m²/kg"
    )

    print(
        f"F1 difference:     "
        f"{f1_error:.1f}%"
    )

    print()

    print(
        f"F2 observed:       "
        f"{f2.initial_ballistic_coefficient:.2f}"
        f" x10^-3 m²/kg"
    )

    print(
        f"F2 model:          "
        f"{tank_bc * 1000:.2f}"
        f" x10^-3 m²/kg"
    )

    print(
        f"F2 difference:     "
        f"{f2_error:.1f}%"
    )

    # -----------------------------------------------------------
    # Separation results
    # -----------------------------------------------------------

    print(
        "\nMODEL COMPONENT SEPARATION"
    )

    print("-" * 95)

    for result in separation_results:

        print(
            f"{result['component']:<40}"
            f"{result['separation_probability'] * 100:>7.1f}%"
            f"  {result['classification']}"
        )

    print("-" * 95)

    print(
        "\nVALIDATION INTERPRETATION"
    )

    print(
        "1. Breakup altitude is compared against the "
        "observed Falcon fragmentation region."
    )

    print(
        "2. F1 is compared with the modeled MVac engine."
    )

    print(
        "3. F2 is compared with the combined modeled "
        "LOX and RP-1 tank assembly."
    )

    print(
        "4. Ballistic-coefficient differences are reported "
        "rather than hidden or manually calibrated."
    )

    print(
        "\nIMPORTANT:"
    )

    print(
        "The published F1/F2 component assignments are "
        "interpretations of observations, not direct "
        "component identification. The model comparison "
        "therefore represents validation evidence, not "
        "proof of exact component identity."
    )


if __name__ == "__main__":

    compare()
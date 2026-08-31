import math


def normalize(value, reference):
    """
    Normalize a physical quantity against a reference value.
    """

    if reference <= 0:
        raise ValueError(
            "Reference value must be positive."
        )

    return value / reference


def separation_probability(
    dynamic_pressure,
    heating_rate,
    component_mass,
    component_area,
    thermal_margin,
    pressure_sensitivity=0.55,
    thermal_sensitivity=0.45
):
    """
    Estimate the probability that a component separates
    from the parent structure during breakup.

    This is a reduced-order engineering model for the
    demonstration system.

    It combines:
        - aerodynamic loading
        - thermal exposure
        - component size/mass characteristics
        - thermal margin

    It is NOT a certification-grade structural model.
    """

    # Larger dynamic pressure increases separation loading.
    pressure_ratio = normalize(
        dynamic_pressure,
        20_000.0
    )

    # Heating rate is normalized to a representative
    # high-heating reference.
    heating_ratio = normalize(
        heating_rate,
        1_500_000.0
    )

    # Smaller components are generally more easily
    # accelerated/separated than very massive components.
    area_to_mass = (
        component_area
        / max(component_mass, 0.001)
    )

    geometry_factor = min(
        area_to_mass * 100.0,
        2.0
    )

    # Thermal margin:
    #
    # > 1 means the component's melting point is
    # comfortably above the estimated exposure.
    #
    # < 1 means the component is approaching
    # its thermal limit.
    thermal_factor = max(
        0.1,
        min(
            2.0,
            1.0 / max(thermal_margin, 0.1)
        )
    )

    stress_score = (
        pressure_sensitivity
        * pressure_ratio
        + thermal_sensitivity
        * heating_ratio
    )

    stress_score *= (
        0.75
        + 0.15 * geometry_factor
        + 0.10 * thermal_factor
    )

    # Smooth probability conversion.
    exponent = 5.0 * (
        stress_score - 1.0
    )

    exponent = max(
        -60.0,
        min(60.0, exponent)
    )

    probability = (
        1.0
        / (
            1.0
            + math.exp(-exponent)
        )
    )

    return max(
        0.0,
        min(1.0, probability)
    )


def calculate_component_area(component):
    """
    Estimate exposed reference area from the component's
    characteristic length.

    For cylindrical/tank-like objects we use a simple
    characteristic-area approximation.
    """

    if component.characteristic_length_m is None:
        return 0.1

    length = component.characteristic_length_m

    if component.shape is None:
        return length ** 2

    shape = component.shape.lower()

    if "cylindrical" in shape:

        diameter = length * 0.25

        return (
            math.pi
            * diameter
            * length
        )

    if "conical" in shape:

        return (
            math.pi
            * (length * 0.25) ** 2
        )

    if "complex" in shape:

        return length ** 2 * 0.25

    return length ** 2


def calculate_thermal_margin(component):
    """
    Estimate a thermal margin from material properties.

    The reference temperature is deliberately conservative
    for this reduced-order screening model.
    """

    if component.melting_point_k is None:

        return 1.0

    reference_temperature = 1200.0

    return (
        component.melting_point_k
        / reference_temperature
    )


def analyze_component_separation(
    component,
    breakup_point
):
    """
    Analyze one component at the whole-stage breakup point.
    """

    dynamic_pressure = (
        breakup_point["dynamic_pressure"]
    )

    heating_rate = (
        breakup_point["heating_rate"]
    )

    if component.effective_aerodynamic_area_m2 is not None:
      area = component.effective_aerodynamic_area_m2
    else:
      area = calculate_component_area(component)

    thermal_margin = (
        calculate_thermal_margin(
            component
        )
    )

    probability = separation_probability(
        dynamic_pressure=dynamic_pressure,
        heating_rate=heating_rate,
        component_mass=component.nominal_mass_kg,
        component_area=area,
        thermal_margin=thermal_margin
    )

    if probability >= 0.70:

        classification = "LIKELY SEPARATES"

    elif probability >= 0.30:

        classification = "POSSIBLE SEPARATION"

    else:

        classification = "LIKELY REMAINS ATTACHED"

    return {
        "component": component.name,
        "category": component.category,
        "mass_kg": component.nominal_mass_kg,
        "area_m2": area,
        "thermal_margin": thermal_margin,
        "separation_probability": probability,
        "classification": classification
    }


def analyze_all_components(
    components,
    breakup_point
):
    """
    Analyze every known component at the breakup point.
    """

    results = []

    for component in components:

        result = analyze_component_separation(
            component,
            breakup_point
        )

        results.append(result)

    return results


def get_separated_components(
    results,
    threshold=0.50
):
    """
    Return components whose estimated separation
    probability exceeds the selected threshold.
    """

    return [
        result
        for result in results
        if result[
            "separation_probability"
        ] >= threshold
    ]


if __name__ == "__main__":

    from missions import get_demo_mission

    from components.component_database import (
        get_components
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

    # Add dynamic pressure to every
    # trajectory point.
    for point in heated_trajectory:

        point["dynamic_pressure"] = (
            dynamic_pressure(
                point["density"],
                point["velocity"]
            )
        )

    # Find the point of maximum combined
    # aerodynamic/thermal loading.
    breakup_point = max(
        heated_trajectory,
        key=lambda point:
        0.65 * point["dynamic_pressure"]
        + 0.35 * point["heating_rate"]
    )

    components = get_components()

    results = analyze_all_components(
        components,
        breakup_point
    )

    print(
        "\nCOMPONENT SEPARATION ASSESSMENT"
    )

    print("=" * 85)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Breakup analysis altitude: "
        f"{breakup_point['altitude'] / 1000:.2f} km"
    )

    print(
        f"Dynamic pressure: "
        f"{breakup_point['dynamic_pressure'] / 1000:.2f} kPa"
    )

    print(
        f"Heating rate: "
        f"{breakup_point['heating_rate'] / 1_000_000:.3f} MW/m^2"
    )

    print("\nRESULTS")
    print("-" * 85)

    print(
        f"{'Component':<40}"
        f"{'Mass':>10}"
        f"{'Area':>10}"
        f"{'Probability':>14}"
        f"  Classification"
    )

    print("-" * 85)

    for result in results:

        print(
            f"{result['component']:<40}"
            f"{result['mass_kg']:>10.1f}"
            f"{result['area_m2']:>10.2f}"
            f"{result['separation_probability'] * 100:>13.1f}%"
            f"  {result['classification']}"
        )

    print("-" * 85)

    separated = get_separated_components(
        results
    )

    print(
        f"\nComponents likely to become fragments: "
        f"{len(separated)} / {len(components)}"
    )

    for component in separated:

        print(
            f"  → {component['component']}"
        )

    print("\nNOTE:")

    print(
        "Separation probabilities are reduced-order "
        "engineering estimates for the SIH demonstration. "
        "They are not measured Falcon structural failure "
        "probabilities."
    )
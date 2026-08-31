import math


def dynamic_pressure(density, velocity):
    """
    Calculate aerodynamic dynamic pressure.

    q = 0.5 * rho * V^2

    density: kg/m^3
    velocity: m/s

    Returns:
        Dynamic pressure in Pa.
    """

    if density < 0:
        raise ValueError("Density cannot be negative.")

    if velocity < 0:
        raise ValueError("Velocity cannot be negative.")

    return 0.5 * density * velocity ** 2


def normalize_stress(value, limit):
    """
    Convert a physical quantity into a normalized
    stress ratio.

    1.0 means the quantity has reached its
    configured reference limit.
    """

    if limit <= 0:
        raise ValueError("Limit must be positive.")

    return value / limit


def breakup_probability(
    dynamic_pressure_value,
    heating_rate,
    q_limit,
    heating_limit
):
    """
    Estimate breakup probability from aerodynamic
    and thermal stress.

    This is a prototype probabilistic model.

    It is NOT a certification-grade structural
    failure prediction model.
    """

    pressure_ratio = normalize_stress(
        dynamic_pressure_value,
        q_limit
    )

    heating_ratio = normalize_stress(
        heating_rate,
        heating_limit
    )

    # Aerodynamic loading has a larger contribution
    # than thermal loading in this prototype.
    stress_score = (
        0.65 * pressure_ratio
        + 0.35 * heating_ratio
    )

    # Smooth conversion from stress to probability.
    probability = 1.0 / (
        1.0
        + math.exp(
            -8.0 * (stress_score - 1.0)
        )
    )

    return probability


def analyze_breakup(
    heated_trajectory,
    mission
):
    """
    Calculate breakup probability throughout
    the re-entry trajectory.

    The mission provides the configurable
    structural reference limits.
    """

    if not heated_trajectory:
        return []

    vehicle = mission.vehicle

    results = []

    for point in heated_trajectory:

        pressure = dynamic_pressure(
            point["density"],
            point["velocity"]
        )

        probability = breakup_probability(
            pressure,
            point["heating_rate"],
            vehicle.structural_q_limit,
            vehicle.thermal_limit
        )

        result = point.copy()

        result["dynamic_pressure"] = pressure
        result["breakup_probability"] = probability

        results.append(result)

    return results


def find_peak_breakup_probability(
    trajectory
):
    """
    Find the point with the highest estimated
    breakup probability.
    """

    if not trajectory:
        return None

    return max(
        trajectory,
        key=lambda point:
        point["breakup_probability"]
    )


if __name__ == "__main__":

    from missions import get_demo_mission
    from physics.trajectory import simulate_reentry
    from physics.heating import calculate_heating_history

    mission = get_demo_mission()

    trajectory = simulate_reentry(
        mission
    )

    heated_trajectory = calculate_heating_history(
        trajectory,
        nose_radius=mission.vehicle.nose_radius
    )

    breakup_analysis = analyze_breakup(
        heated_trajectory,
        mission
    )

    peak = find_peak_breakup_probability(
        breakup_analysis
    )

    print("\nRE-ENTRY BREAKUP ANALYSIS")
    print("-" * 60)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Simulation object: "
        f"{mission.vehicle.name}"
    )

    print(
        f"Peak dynamic pressure: "
        f"{peak['dynamic_pressure'] / 1000:.2f} kPa"
    )

    print(
        f"Peak heating rate: "
        f"{peak['heating_rate'] / 1_000_000:.3f} MW/m^2"
    )

    print(
        f"Peak breakup probability: "
        f"{peak['breakup_probability'] * 100:.2f}%"
    )

    print(
        f"Altitude at peak breakup probability: "
        f"{peak['altitude'] / 1000:.2f} km"
    )
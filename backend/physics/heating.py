import math


# Sutton-Graves approximate stagnation-point heating constant.
# SI units:
# density -> kg/m^3
# velocity -> m/s
# nose radius -> m
# heating rate -> W/m^2
SUTTON_GRAVES_K = 1.83e-4


def stagnation_heating_rate(
    density,
    velocity,
    nose_radius
):
    """
    Estimate stagnation-point convective heating rate.

    q_dot = K * sqrt(rho / Rn) * V^3

    Returns heating rate in W/m^2.
    """

    if density < 0:
        raise ValueError("Density cannot be negative.")

    if velocity < 0:
        raise ValueError("Velocity cannot be negative.")

    if nose_radius <= 0:
        raise ValueError("Nose radius must be positive.")

    return (
        SUTTON_GRAVES_K
        * math.sqrt(density / nose_radius)
        * velocity ** 3
    )


def calculate_heating_history(
    trajectory,
    nose_radius=0.5
):
    """
    Add heating information to an existing trajectory.

    nose_radius:
        Effective nose radius in metres.

    Returns a new trajectory containing:
        heating_rate
        cumulative_heat_load
    """

    if not trajectory:
        return []

    results = []
    cumulative_heat = 0.0

    for i, point in enumerate(trajectory):

        density = point["density"]
        velocity = point["velocity"]

        heating_rate = stagnation_heating_rate(
            density,
            velocity,
            nose_radius
        )

        if i > 0:
            previous = trajectory[i - 1]

            dt = point["time"] - previous["time"]

            previous_heating = results[-1]["heating_rate"]

            # Trapezoidal integration:
            # Heat load = integral(heating rate dt)
            cumulative_heat += (
                0.5
                * (previous_heating + heating_rate)
                * dt
            )

        result = point.copy()

        result["heating_rate"] = heating_rate
        result["cumulative_heat_load"] = cumulative_heat

        results.append(result)

    return results


def find_peak_heating(trajectory):
    """
    Find the point of maximum heating rate.
    """

    if not trajectory:
        return None

    return max(
        trajectory,
        key=lambda point: point["heating_rate"]
    )


if __name__ == "__main__":

    from missions import get_demo_mission
    from physics.trajectory import simulate_reentry

    mission = get_demo_mission()

    trajectory = simulate_reentry(
        mission
    )

    heated_trajectory = calculate_heating_history(
        trajectory,
        nose_radius=mission.vehicle.nose_radius
    )

    peak = find_peak_heating(
        heated_trajectory
    )

    print("\nRE-ENTRY HEATING ANALYSIS")
    print("-" * 60)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Peak heating altitude: "
        f"{peak['altitude'] / 1000:.2f} km"
    )

    print(
        f"Peak velocity: "
        f"{peak['velocity'] / 1000:.3f} km/s"
    )

    print(
        f"Peak heating rate: "
        f"{peak['heating_rate'] / 1_000_000:.3f} MW/m^2"
    )

    print(
        f"Total heat load: "
        f"{heated_trajectory[-1]['cumulative_heat_load'] / 1_000_000:.3f} MJ/m^2"
    )

    heated_trajectory = calculate_heating_history(
        trajectory,
        nose_radius=0.5
    )

    peak = find_peak_heating(heated_trajectory)

    print("\nRE-ENTRY HEATING ANALYSIS")
    print("-" * 60)

    print(
        f"Peak heating altitude: "
        f"{peak['altitude'] / 1000:.2f} km"
    )

    print(
        f"Peak velocity: "
        f"{peak['velocity'] / 1000:.3f} km/s"
    )

    print(
        f"Peak heating rate: "
        f"{peak['heating_rate'] / 1_000_000:.3f} MW/m^2"
    )

    print(
        f"Total heat load: "
        f"{heated_trajectory[-1]['cumulative_heat_load'] / 1_000_000:.3f} MJ/m^2"
    )
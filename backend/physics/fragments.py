import random


def calculate_ballistic_coefficient(
    mass,
    area,
    drag_coefficient
):
    """
    Calculate ballistic coefficient.

    beta = m / (Cd * A)

    Higher beta generally means the fragment
    is less affected by atmospheric drag.
    """

    if mass <= 0:
        raise ValueError("Mass must be positive.")

    if area <= 0:
        raise ValueError("Area must be positive.")

    if drag_coefficient <= 0:
        raise ValueError(
            "Drag coefficient must be positive."
        )

    return mass / (
        drag_coefficient * area
    )


def generate_fragment_mass(
    parent_mass,
    minimum_mass=0.5,
    maximum_mass=500.0
):
    """
    Generate a fragment mass using a simple
    probabilistic fragmentation distribution.

    Smaller fragments are more common than
    very large fragments.
    """

    maximum_mass = min(
        maximum_mass,
        parent_mass
    )

    if maximum_mass < minimum_mass:
        return parent_mass

    # Log-uniform distribution gives us many
    # smaller fragments and fewer large fragments.
    mass = 10 ** random.uniform(
        -1,
        0
    )

    mass *= maximum_mass

    return max(
        minimum_mass,
        min(mass, maximum_mass)
    )


def create_fragment(
    fragment_id,
    mass,
    parent_velocity,
    parent_area,
    drag_coefficient
):
    """
    Create one fragment.

    Fragment area is estimated from its mass.
    """

    # Approximate area-to-mass relationship.
    area = parent_area * (
        mass / 2500.0
    ) ** (2.0 / 3.0)

    area = max(
        area,
        0.001
    )

    # Small random velocity perturbation.
    velocity_change = random.uniform(
        -150.0,
        150.0
    )

    velocity = max(
        0.0,
        parent_velocity + velocity_change
    )

    ballistic_coefficient = (
        calculate_ballistic_coefficient(
            mass,
            area,
            drag_coefficient
        )
    )

    return {
        "id": fragment_id,
        "mass": mass,
        "area": area,
        "drag_coefficient": drag_coefficient,
        "ballistic_coefficient": ballistic_coefficient,
        "velocity": velocity,
        "velocity_change": velocity_change
    }


def generate_fragments(
    parent_mass,
    parent_velocity,
    parent_area,
    drag_coefficient,
    target_fragments=20,
    seed=42
):
    """
    Generate a population of fragments.

    The generated fragment masses are constrained so
    their total mass does not exceed the parent mass.

    seed:
        Keeps the demonstration reproducible.
    """

    if parent_mass <= 0:
        raise ValueError(
            "Parent mass must be positive."
        )

    if target_fragments <= 0:
        raise ValueError(
            "Target fragment count must be positive."
        )

    random.seed(seed)

    fragments = []

    remaining_mass = parent_mass

    for i in range(target_fragments):

        fragments_left = (
            target_fragments - i
        )

        if fragments_left == 1:
            mass = remaining_mass

        else:
            maximum_allowed = (
                remaining_mass
                / fragments_left
            ) * 2.0

            mass = generate_fragment_mass(
                remaining_mass,
                minimum_mass=0.5,
                maximum_mass=maximum_allowed
            )

            mass = min(
                mass,
                remaining_mass
            )

        fragment = create_fragment(
            fragment_id=i + 1,
            mass=mass,
            parent_velocity=parent_velocity,
            parent_area=parent_area,
            drag_coefficient=drag_coefficient
        )

        fragments.append(fragment)

        remaining_mass -= mass

        if remaining_mass <= 0:
            break

    return fragments


def validate_mass_conservation(
    parent_mass,
    fragments
):
    """
    Verify that generated fragment mass does not
    exceed the parent mass.
    """

    total_fragment_mass = sum(
        fragment["mass"]
        for fragment in fragments
    )

    return {
        "parent_mass": parent_mass,
        "fragment_mass": total_fragment_mass,
        "remaining_mass": (
            parent_mass
            - total_fragment_mass
        ),
        "mass_conserved": (
            total_fragment_mass
            <= parent_mass + 1e-9
        )
    }


if __name__ == "__main__":

    from missions import get_demo_mission
    from physics.trajectory import simulate_reentry
    from physics.heating import calculate_heating_history
    from physics.breakup import (
        analyze_breakup,
        find_peak_breakup_probability
    )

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

    breakup_point = find_peak_breakup_probability(
        breakup_analysis
    )

    fragments = generate_fragments(
        parent_mass=mission.vehicle.mass,
        parent_velocity=breakup_point["velocity"],
        parent_area=mission.vehicle.area,
        drag_coefficient=mission.vehicle.drag_coefficient,
        target_fragments=20
    )

    mass_check = validate_mass_conservation(
        mission.vehicle.mass,
        fragments
    )

    print("\nFRAGMENTATION ANALYSIS")
    print("-" * 70)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Parent mass: "
        f"{mass_check['parent_mass']:.2f} kg"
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
        f"Generated fragments: "
        f"{len(fragments)}"
    )

    print("-" * 70)

    print(
        f"{'ID':>4}"
        f"{'Mass (kg)':>14}"
        f"{'Area (m²)':>14}"
        f"{'Velocity (km/s)':>18}"
        f"{'Ballistic Coeff.':>20}"
    )

    print("-" * 70)

    for fragment in fragments:

        print(
            f"{fragment['id']:4d}"
            f"{fragment['mass']:14.2f}"
            f"{fragment['area']:14.4f}"
            f"{fragment['velocity'] / 1000:18.3f}"
            f"{fragment['ballistic_coefficient']:20.2f}"
        )

    print("-" * 70)

    print(
        f"Total fragment mass: "
        f"{mass_check['fragment_mass']:.2f} kg"
    )

    print(
        f"Remaining mass: "
        f"{mass_check['remaining_mass']:.2f} kg"
    )

    print(
        f"Mass conserved: "
        f"{'YES' if mass_check['mass_conserved'] else 'NO'}"
    )
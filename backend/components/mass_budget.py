from components.component_database import (
    get_components,
    total_nominal_mass,
    total_mass_range
)


REFERENCE_EMPTY_MASS_KG = 3900.0


def calculate_mass_budget():
    components = get_components()

    nominal_mass = total_nominal_mass()

    minimum_mass, maximum_mass = (
        total_mass_range()
    )

    difference = (
        REFERENCE_EMPTY_MASS_KG
        - nominal_mass
    )

    nominal_coverage = (
        nominal_mass
        / REFERENCE_EMPTY_MASS_KG
    )

    return {
        "reference_mass": REFERENCE_EMPTY_MASS_KG,
        "nominal_mass": nominal_mass,
        "minimum_mass": minimum_mass,
        "maximum_mass": maximum_mass,
        "difference": difference,
        "nominal_coverage": nominal_coverage
    }


def normalize_components_to_reference():
    """
    Scale the nominal component estimates so that
    their total equals the reference stage mass.

    This is a temporary reconciliation technique.

    It does NOT mean the resulting values are
    official component masses.
    """

    components = get_components()

    nominal_mass = total_nominal_mass()

    if nominal_mass <= 0:
        raise ValueError(
            "Nominal component mass must be positive."
        )

    scale_factor = (
        REFERENCE_EMPTY_MASS_KG
        / nominal_mass
    )

    normalized = []

    for component in components:

        normalized_mass = (
            component.nominal_mass_kg
            * scale_factor
        )

        normalized_minimum = (
            component.minimum_mass_kg
            * scale_factor
        )

        normalized_maximum = (
            component.maximum_mass_kg
            * scale_factor
        )

        normalized.append({
            "name": component.name,
            "category": component.category,
            "nominal_mass_kg": normalized_mass,
            "minimum_mass_kg": normalized_minimum,
            "maximum_mass_kg": normalized_maximum,
            "confidence": component.confidence,
            "material": component.material
        })

    return normalized


if __name__ == "__main__":

    budget = calculate_mass_budget()

    print("\nFALCON 9 SECOND-STAGE MASS BUDGET")
    print("=" * 70)

    print(
        f"Reference empty mass: "
        f"{budget['reference_mass']:.1f} kg"
    )

    print(
        f"Component nominal mass: "
        f"{budget['nominal_mass']:.1f} kg"
    )

    print(
        f"Estimated component range: "
        f"{budget['minimum_mass']:.1f}"
        f" - "
        f"{budget['maximum_mass']:.1f} kg"
    )

    print(
        f"Unallocated mass: "
        f"{budget['difference']:.1f} kg"
    )

    print(
        f"Nominal coverage: "
        f"{budget['nominal_coverage'] * 100:.2f}%"
    )

    print("\nNORMALIZED COMPONENT MODEL")
    print("-" * 70)

    normalized = normalize_components_to_reference()

    total = 0.0

    for component in normalized:

        print(
            f"{component['name']:<35}"
            f"{component['nominal_mass_kg']:>10.1f} kg"
        )

        total += component["nominal_mass_kg"]

    print("-" * 70)

    print(
        f"{'TOTAL':<35}"
        f"{total:>10.1f} kg"
    )
    
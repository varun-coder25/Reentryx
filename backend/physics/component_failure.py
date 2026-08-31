import math


# -------------------------------------------------------------------
# Material properties used by the reduced-order demonstration model.
#
# These are representative engineering values. They are NOT
# certification values for the Falcon 9/Heavy vehicle.
# -------------------------------------------------------------------

MATERIAL_PROPERTIES = {

    "AA 2198 aluminum-lithium alloy": {
        "density_kg_m3": 2600.0,
        "melting_point_k": 933.0,
        "specific_heat_j_kgk": 1000.0,
        "emissivity": 0.80
    },

    "Aluminum-lithium alloy": {
        "density_kg_m3": 2600.0,
        "melting_point_k": 933.0,
        "specific_heat_j_kgk": 1000.0,
        "emissivity": 0.80
    },

    "Aluminum": {
        "density_kg_m3": 2700.0,
        "melting_point_k": 933.0,
        "specific_heat_j_kgk": 900.0,
        "emissivity": 0.80
    },

    "C-103 niobium alloy": {
        "density_kg_m3": 8600.0,
        "melting_point_k": 2740.0,
        "specific_heat_j_kgk": 300.0,
        "emissivity": 0.70
    },

    "Nickel/copper alloy engine assembly": {
        "density_kg_m3": 8000.0,
        "melting_point_k": 1350.0,
        "specific_heat_j_kgk": 500.0,
        "emissivity": 0.70
    },

    "Composite overwrapped pressure vessel": {
        "density_kg_m3": 1600.0,
        "melting_point_k": 500.0,
        "specific_heat_j_kgk": 1000.0,
        "emissivity": 0.85
    },

    "Metallic and composite assemblies": {
        "density_kg_m3": 3000.0,
        "melting_point_k": 900.0,
        "specific_heat_j_kgk": 800.0,
        "emissivity": 0.80
    },

    "Electronic assemblies / structural housings": {
        "density_kg_m3": 2500.0,
        "melting_point_k": 800.0,
        "specific_heat_j_kgk": 900.0,
        "emissivity": 0.80
    },

    "Aluminum-lithium / aluminum structure": {
        "density_kg_m3": 2600.0,
        "melting_point_k": 933.0,
        "specific_heat_j_kgk": 1000.0,
        "emissivity": 0.80
    }
}


# -------------------------------------------------------------------
# Atmospheric heat-transfer helpers
# -------------------------------------------------------------------

def convective_heating_rate(
    density,
    velocity,
    nose_radius
):
    """
    Sutton-Graves style reduced-order convective heating model.

    Returns heating rate in W/m^2.

    This is a simplified demonstration model.
    """

    if density < 0:
        raise ValueError(
            "Density cannot be negative."
        )

    if velocity < 0:
        raise ValueError(
            "Velocity cannot be negative."
        )

    if nose_radius <= 0:
        raise ValueError(
            "Nose radius must be positive."
        )

    # Reduced-order Sutton-Graves relationship.
    coefficient = 1.83e-4

    return (
        coefficient
        * math.sqrt(
            density / nose_radius
        )
        * velocity ** 3
    )


def calculate_heat_load(
    heating_history
):
    """
    Integrate heating rate over time.

    Returns:
        Total incident heat load in J/m^2.
    """

    if not heating_history:
        return 0.0

    total_heat = 0.0

    for i in range(1, len(heating_history)):

        previous = heating_history[i - 1]
        current = heating_history[i]

        dt = (
            current["time"]
            - previous["time"]
        )

        average_heating = (
            previous["heating_rate"]
            + current["heating_rate"]
        ) / 2.0

        total_heat += (
            average_heating * dt
        )

    return total_heat


# -------------------------------------------------------------------
# Component thermal response
# -------------------------------------------------------------------

def get_material_properties(
    component
):
    """
    Get representative material properties.

    If a property exists directly in the component
    database, prefer that value.
    """

    properties = MATERIAL_PROPERTIES.get(
        component.material
    )

    if properties is None:

        raise ValueError(
            f"No material model available for "
            f"{component.material}"
        )

    properties = properties.copy()

    if component.density_kg_m3 is not None:

        properties["density_kg_m3"] = (
            component.density_kg_m3
        )

    if component.melting_point_k is not None:

        properties["melting_point_k"] = (
            component.melting_point_k
        )

    return properties


def estimate_temperature_rise(
    heat_load,
    component,
    exposed_area=None
):
    """
    Estimate component temperature rise using a
    lumped-capacitance approximation.

    Q = m * cp * delta_T

    This assumes the absorbed heat is distributed
    through the modeled component mass.

    It is intentionally a reduced-order demonstration
    model rather than a detailed finite-element thermal
    simulation.
    """

    if heat_load <= 0:
        return 0.0

    properties = get_material_properties(
        component
    )

    specific_heat = properties[
        "specific_heat_j_kgk"
    ]

    mass = component.nominal_mass_kg

    if mass <= 0:
        raise ValueError(
            "Component mass must be positive."
        )

    if exposed_area is None:

        exposed_area = max(
            component.characteristic_length_m ** 2,
            0.01
        )

    absorbed_energy = (
        heat_load * exposed_area
    )

    temperature_rise = (
        absorbed_energy
        / (
            mass
            * specific_heat
        )
    )

    return temperature_rise


def thermal_survival_factor(
    estimated_temperature,
    melting_point
):
    """
    Convert estimated temperature into a thermal
    survival factor.

    1.0 = strong thermal survival
    0.0 = complete thermal failure

    This is a smooth screening function.
    """

    if melting_point <= 0:
        raise ValueError(
            "Melting point must be positive."
        )

    ratio = (
        estimated_temperature
        / melting_point
    )

    # Smooth transition around the material
    # melting / thermal-destruction region.
    value = 1.0 / (
        1.0
        + math.exp(
            12.0 * (ratio - 0.85)
        )
    )

    return max(
        0.0,
        min(1.0, value)
    )


def analyze_component_thermal_response(
    component,
    trajectory
):
    """
    Estimate the thermal response of one component
    over the complete re-entry trajectory.
    """

    if not trajectory:
        return {
            "component": component.name,
            "status": "NO TRAJECTORY"
        }

    properties = get_material_properties(
        component
    )

    heating_history = []

    peak_heating = 0.0
    peak_altitude = None

    for point in trajectory:

        heating = point.get(
            "heating_rate"
        )

        if heating is None:

            heating = convective_heating_rate(
                point["density"],
                point["velocity"],
                max(
                    component.characteristic_length_m / 2.0,
                    0.05
                )
            )

        heating_history.append({
            "time": point["time"],
            "heating_rate": heating
        })

        if heating > peak_heating:

            peak_heating = heating

            peak_altitude = (
                point["altitude"]
            )

    heat_load = calculate_heat_load(
        heating_history
    )

    temperature_rise = estimate_temperature_rise(
        heat_load,
        component
    )

    # Start with a nominal atmospheric temperature.
    initial_temperature = 288.0

    estimated_temperature = (
        initial_temperature
        + temperature_rise
    )

    survival_factor = thermal_survival_factor(
        estimated_temperature,
        properties["melting_point_k"]
    )

    return {
        "component": component.name,
        "material": component.material,
        "peak_heating_rate": peak_heating,
        "peak_heating_altitude": peak_altitude,
        "heat_load_j_m2": heat_load,
        "temperature_rise_k": temperature_rise,
        "estimated_temperature_k": estimated_temperature,
        "melting_point_k": properties[
            "melting_point_k"
        ],
        "thermal_survival_factor": survival_factor,
        "status": "CALCULATED"
    }


def classify_component(
    survival_factor
):
    """
    Convert the thermal survival factor into a
    simple demonstration classification.
    """

    if survival_factor >= 0.75:

        return "LIKELY SURVIVES"

    if survival_factor >= 0.35:

        return "PARTIAL SURVIVAL"

    return "LIKELY DEMISES"


# -------------------------------------------------------------------
# Full component analysis
# -------------------------------------------------------------------

def analyze_components(
    components,
    trajectory
):
    """
    Analyze all components.
    """

    results = []

    for component in components:

        result = analyze_component_thermal_response(
            component,
            trajectory
        )

        if result["status"] == "CALCULATED":

            result["classification"] = (
                classify_component(
                    result[
                        "thermal_survival_factor"
                    ]
                )
            )

        results.append(result)

    return results


# -------------------------------------------------------------------
# Demo
# -------------------------------------------------------------------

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

    components = get_components()

    results = analyze_components(
        components,
        heated_trajectory
    )

    print("\nCOMPONENT THERMAL RESPONSE")
    print("=" * 90)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Peak vehicle heating: "
        f"{max(
            point['heating_rate']
            for point in heated_trajectory
        ) / 1_000_000:.3f} MW/m^2"
    )

    print("\nCOMPONENT RESULTS")
    print("-" * 90)

    print(
        f"{'Component':<40}"
        f"{'Heat Load':>15}"
        f"{'Temp (K)':>12}"
        f"{'Survival':>12}"
        f"  Classification"
    )

    print("-" * 90)

    for result in results:

        if result["status"] != "CALCULATED":

            print(
                f"{result['component']:<40}"
                f"{'N/A':>15}"
                f"{'N/A':>12}"
                f"{'N/A':>12}"
                f"  {result['status']}"
            )

            continue

        heat_load = (
            result["heat_load_j_m2"]
        )

        temperature = (
            result["estimated_temperature_k"]
        )

        survival = (
            result["thermal_survival_factor"]
            * 100
        )

        classification = (
            result["classification"]
        )

        print(
            f"{result['component']:<40}"
            f"{heat_load / 1_000_000:>12.2f} MJ/m²"
            f"{temperature:>12.1f}"
            f"{survival:>11.1f}%"
            f"  {classification}"
        )

    print("-" * 90)

    print(
        "\nNOTE:"
    )

    print(
        "This is a reduced-order engineering "
        "demonstration model. It is not a "
        "certification-grade re-entry survivability "
        "or casualty-risk calculation."
    )
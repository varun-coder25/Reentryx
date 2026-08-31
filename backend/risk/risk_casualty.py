import math

from validation.falcon9_case import (
    get_falcon9_validation_mission,
)

from physics.component_fragments import (
    run_component_fragmentation,
)

from physics.fragment_trajectory import (
    propagate_all_fragments,
)

from physics.impact_location import (
    calculate_all_impact_locations,
)

from physics.trajectory import (
    simulate_reentry,
)


# ===============================================================
# MODEL SETTINGS
# ===============================================================

# This is trajectory prediction uncertainty.
# It is NOT used as a casualty radius.

TRAJECTORY_UNCERTAINTY_KM = 456.62


# Local consequence radius around an actual predicted
# fragment impact.
#
# This is deliberately much smaller than the trajectory
# uncertainty because the uncertainty describes where the
# prediction may be wrong, not the physical damage radius.

BASE_CONSEQUENCE_RADIUS_KM = 5.0

MAX_CONSEQUENCE_RADIUS_KM = 15.0


# Broad demonstration population-density assumptions.
# These are screening values, not live census data.

POPULATION_DENSITY = {
    "VERY_HIGH": 1000.0,
    "HIGH": 500.0,
    "MEDIUM": 150.0,
    "LOW": 50.0,
    "VERY_LOW": 10.0,
}


# ===============================================================
# GEOGRAPHIC UTILITIES
# ===============================================================

def haversine_distance(
    lat1,
    lon1,
    lat2,
    lon2
):
    """
    Great-circle distance between two coordinates.
    """

    earth_radius_km = 6371.0

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)

    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2.0) ** 2
        +
        math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2.0) ** 2
    )

    c = (
        2.0
        * math.atan2(
            math.sqrt(a),
            math.sqrt(
                max(
                    1.0 - a,
                    0.0
                )
            )
        )
    )

    return earth_radius_km * c


# ===============================================================
# POPULATION CLASSIFICATION
# ===============================================================

def classify_population_density(
    latitude,
    longitude
):
    """
    Broad screening-level population classification.
    """

    absolute_latitude = abs(
        latitude
    )

    # Broad European region.

    if (
        40.0 <= absolute_latitude <= 60.0
        and -10.0 <= longitude <= 30.0
    ):

        return (
            "HIGH",
            POPULATION_DENSITY["HIGH"]
        )

    if (
        20.0 <= absolute_latitude <= 70.0
    ):

        return (
            "MEDIUM",
            POPULATION_DENSITY["MEDIUM"]
        )

    if absolute_latitude < 20.0:

        return (
            "MEDIUM",
            POPULATION_DENSITY["MEDIUM"]
        )

    return (
        "LOW",
        POPULATION_DENSITY["LOW"]
    )


# ===============================================================
# FRAGMENT CONSEQUENCE RADIUS
# ===============================================================

def calculate_consequence_radius(
    fragment
):
    """
    Estimate a local consequence radius from fragment mass.

    This is a screening parameter, not a physical blast-radius
    calculation.
    """

    mass = max(
        float(
            getattr(
                fragment,
                "mass_kg",
                1.0
            )
        ),
        1.0
    )

    # Square-root scaling keeps the radius from growing
    # unrealistically for large fragments.

    radius = (
        BASE_CONSEQUENCE_RADIUS_KM
        * math.sqrt(
            mass / 100.0
        )
    )

    radius = max(
        2.0,
        radius
    )

    radius = min(
        radius,
        MAX_CONSEQUENCE_RADIUS_KM
    )

    return radius


# ===============================================================
# FRAGMENT HAZARD
# ===============================================================

def calculate_fragment_hazard(
    fragment,
    impact_result
):
    """
    Calculate a normalized surviving-fragment hazard score.
    """

    mass = max(
        float(
            getattr(
                fragment,
                "mass_kg",
                1.0
            )
        ),
        0.1
    )

    area = max(
        float(
            getattr(
                fragment,
                "area_m2",
                1.0
            )
        ),
        0.01
    )

    velocity = max(
        float(
            impact_result.get(
                "impact_velocity_m_s",
                0.0
            )
        ),
        0.0
    )

    kinetic_energy = (
        0.5
        * mass
        * velocity
        * velocity
    )

    energy_score = min(
        math.log10(
            max(
                kinetic_energy,
                1.0
            )
        ) / 10.0,
        1.0
    )

    mass_score = min(
        math.log10(
            max(
                mass,
                1.0
            )
        ) / 4.0,
        1.0
    )

    area_score = min(
        math.log10(
            max(
                area,
                0.01
            )
        ) / 2.0,
        1.0
    )

    hazard_score = (
        0.50 * energy_score
        +
        0.35 * mass_score
        +
        0.15 * area_score
    )

    hazard_score = max(
        0.0,
        min(
            1.0,
            hazard_score
        )
    )

    return {
        "mass_kg":
            mass,

        "area_m2":
            area,

        "impact_velocity_m_s":
            velocity,

        "kinetic_energy_j":
            kinetic_energy,

        "hazard_score":
            hazard_score
    }


# ===============================================================
# RISK CLASSIFICATION
# ===============================================================

def classify_risk(
    score
):
    if score < 0.10:
        return "VERY LOW"

    if score < 0.25:
        return "LOW"

    if score < 0.50:
        return "MODERATE"

    if score < 0.75:
        return "HIGH"

    return "VERY HIGH"


def calculate_risk_score(
    hazard_score,
    population_factor,
    impact_probability
):
    """
    Combined normalized screening risk score.
    """

    score = (
        hazard_score
        * population_factor
        * impact_probability
    )

    return max(
        0.0,
        min(
            1.0,
            score
        )
    )


# ===============================================================
# CASUALTY / EXPOSURE ASSESSMENT
# ===============================================================

def calculate_casualty_assessment(
    risk_score,
    population_density,
    consequence_radius_km
):
    """
    Calculate exposed population and a qualitative casualty-risk
    indicator.

    This deliberately does NOT claim to predict deaths.
    """

    area_km2 = (
        math.pi
        * consequence_radius_km
        * consequence_radius_km
    )

    exposed_population = (
        population_density
        * area_km2
    )

    # Convert the normalized risk into a simple screening index.

    casualty_risk_index = (
        risk_score
        * 100.0
    )

    if casualty_risk_index < 5.0:

        casualty_level = "VERY LOW"

    elif casualty_risk_index < 15.0:

        casualty_level = "LOW"

    elif casualty_risk_index < 35.0:

        casualty_level = "MODERATE"

    elif casualty_risk_index < 60.0:

        casualty_level = "HIGH"

    else:

        casualty_level = "VERY HIGH"

    return {

        "area_km2":
            area_km2,

        "exposed_population":
            exposed_population,

        "casualty_risk_index":
            casualty_risk_index,

        "casualty_level":
            casualty_level
    }


# ===============================================================
# SINGLE FRAGMENT ASSESSMENT
# ===============================================================

def assess_fragment(
    fragment,
    impact_result
):
    """
    Complete risk and casualty screening for one fragment.
    """

    if not impact_result.get(
        "impact",
        False
    ):

        return {

            "component":
                fragment.component_name,

            "impact":
                False,

            "risk_score":
                0.0,

            "risk_level":
                "NO GROUND IMPACT",

            "casualty":
                None
        }

    latitude = impact_result.get(
        "latitude"
    )

    longitude = impact_result.get(
        "longitude"
    )

    if (
        latitude is None
        or longitude is None
    ):

        return {

            "component":
                fragment.component_name,

            "impact":
                True,

            "risk_score":
                0.0,

            "risk_level":
                "LOCATION UNAVAILABLE",

            "casualty":
                None
        }

    hazard = (
        calculate_fragment_hazard(
            fragment,
            impact_result
        )
    )

    population_class, population_density = (
        classify_population_density(
            latitude,
            longitude
        )
    )

    consequence_radius = (
        calculate_consequence_radius(
            fragment
        )
    )

    # Screening-level confidence that the fragment reaches
    # the predicted impact point.

    impact_probability = 0.75

    population_factor = min(
        population_density / 1000.0,
        1.0
    )

    risk_score = (
        calculate_risk_score(
            hazard["hazard_score"],
            population_factor,
            impact_probability
        )
    )

    casualty = (
        calculate_casualty_assessment(
            risk_score,
            population_density,
            consequence_radius
        )
    )

    return {

        "component":
            fragment.component_name,

        "impact":
            True,

        "latitude":
            latitude,

        "longitude":
            longitude,

        "hazard":
            hazard,

        "population_class":
            population_class,

        "population_density":
            population_density,

        "impact_probability":
            impact_probability,

        "consequence_radius_km":
            consequence_radius,

        "risk_score":
            risk_score,

        "risk_level":
            classify_risk(
                risk_score
            ),

        "casualty":
            casualty
    }


# ===============================================================
# IMPACT LOCATION LOOKUP
# ===============================================================

def find_location_for_component(
    impact_locations,
    component_name
):
    """
    Safely retrieve a component impact location whether the
    existing impact-location pipeline returns a list or dict.
    """

    if isinstance(
        impact_locations,
        dict
    ):

        direct = impact_locations.get(
            component_name
        )

        if isinstance(
            direct,
            dict
        ):

            return direct

        for value in (
            impact_locations.values()
        ):

            if not isinstance(
                value,
                dict
            ):
                continue

            if (
                value.get(
                    "component"
                )
                ==
                component_name
            ):

                return value

        return None

    if isinstance(
        impact_locations,
        list
    ):

        for value in impact_locations:

            if not isinstance(
                value,
                dict
            ):
                continue

            if (
                value.get(
                    "component"
                )
                ==
                component_name
            ):

                return value

    return None


# ===============================================================
# MERGE OVERLAPPING EXPOSURE ZONES
# ===============================================================

def calculate_unique_exposure(
    assessments
):
    """
    Approximate unique exposure across fragment consequence
    zones.

    Nearby fragment impact zones can overlap heavily, so the
    population is not simply multiplied by the number of
    fragments.
    """

    valid = [
        item
        for item in assessments
        if (
            item.get("impact")
            and item.get("latitude") is not None
            and item.get("longitude") is not None
        )
    ]

    if not valid:
        return 0.0

    # Use the union-like approximation based on the first zone
    # and add only zones that are sufficiently separated.

    selected = []

    for item in valid:

        too_close = False

        for previous in selected:

            distance = haversine_distance(
                item["latitude"],
                item["longitude"],
                previous["latitude"],
                previous["longitude"]
            )

            combined_radius = (
                item["consequence_radius_km"]
                +
                previous["consequence_radius_km"]
            )

            if distance <= combined_radius:

                too_close = True
                break

        if not too_close:

            selected.append(
                item
            )

    total_area = 0.0

    for item in selected:

        radius = item[
            "consequence_radius_km"
        ]

        total_area += (
            math.pi
            * radius
            * radius
        )

    return total_area


# ===============================================================
# COMPLETE ASSESSMENT
# ===============================================================

def run_assessment():

    mission = (
        get_falcon9_validation_mission()
    )

    (
        returned_mission,
        breakup_point,
        separation_results,
        fragments
    ) = run_component_fragmentation(
        mission
    )

    parent_trajectory = (
        simulate_reentry(
            returned_mission
        )
    )

    fragment_results = (
        propagate_all_fragments(
            fragments,
            breakup_point
        )
    )

    impact_locations = (
        calculate_all_impact_locations(
            returned_mission,
            fragment_results,
            parent_trajectory,
            breakup_point=breakup_point
        )
    )

    assessments = []

    for result in fragment_results:

        fragment = result[
            "fragment"
        ]

        impact = result[
            "impact"
        ]

        location = (
            find_location_for_component(
                impact_locations,
                fragment.component_name
            )
        )

        if isinstance(
            location,
            dict
        ):

            latitude = location.get(
                "latitude"
            )

            longitude = location.get(
                "longitude"
            )

            if latitude is not None:

                impact["latitude"] = (
                    latitude
                )

            if longitude is not None:

                impact["longitude"] = (
                    longitude
                )

        assessments.append(
            assess_fragment(
                fragment,
                impact
            )
        )

    unique_area = (
        calculate_unique_exposure(
            assessments
        )
    )

    return {

        "mission":
            returned_mission,

        "breakup_point":
            breakup_point,

        "fragments":
            fragments,

        "fragment_results":
            fragment_results,

        "impact_locations":
            impact_locations,

        "assessments":
            assessments,

        "unique_exposure_area_km2":
            unique_area
    }


# ===============================================================
# REPORT
# ===============================================================

def print_report(
    assessment
):

    mission = assessment[
        "mission"
    ]

    assessments = assessment[
        "assessments"
    ]

    print()

    print(
        "FALCON 9 RISK & CASUALTY ASSESSMENT"
    )

    print("=" * 115)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Trajectory prediction uncertainty: "
        f"{TRAJECTORY_UNCERTAINTY_KM:.2f} km"
    )

    print(
        "Note: trajectory uncertainty is NOT treated "
        "as a casualty radius."
    )

    print()

    # -----------------------------------------------------------
    # RISK
    # -----------------------------------------------------------

    print(
        "FRAGMENT RISK ASSESSMENT"
    )

    print("-" * 115)

    print(
        f"{'Component':<42}"
        f"{'Predicted Location':>25}"
        f"{'Risk':>10}"
        f"{'Level':>16}"
    )

    print("-" * 115)

    for item in assessments:

        component = item[
            "component"
        ]

        if not item[
            "impact"
        ]:

            print(
                f"{component:<42}"
                f"{'NO GROUND IMPACT':>25}"
                f"{'0.000':>10}"
                f"{item['risk_level']:>16}"
            )

            continue

        latitude = item.get(
            "latitude"
        )

        longitude = item.get(
            "longitude"
        )

        if (
            latitude is not None
            and longitude is not None
        ):

            location = (
                f"{latitude:.3f}, "
                f"{longitude:.3f}"
            )

        else:

            location = "N/A"

        print(
            f"{component:<42}"
            f"{location:>25}"
            f"{item['risk_score']:>10.3f}"
            f"{item['risk_level']:>16}"
        )

    print("-" * 115)

    # -----------------------------------------------------------
    # CONSEQUENCE / CASUALTY
    # -----------------------------------------------------------

    print()

    print(
        "CASUALTY EXPOSURE ASSESSMENT"
    )

    print("-" * 115)

    for item in assessments:

        if not item[
            "impact"
        ]:

            continue

        casualty = item.get(
            "casualty"
        )

        if casualty is None:
            continue

        print()

        print(
            f"Component: "
            f"{item['component']}"
        )

        print(
            f"Impact location: "
            f"{item['latitude']:.4f}°, "
            f"{item['longitude']:.4f}°"
        )

        print(
            f"Population class: "
            f"{item['population_class']}"
        )

        print(
            f"Population density assumption: "
            f"{item['population_density']:.1f} "
            f"people/km²"
        )

        print(
            f"Local consequence radius: "
            f"{item['consequence_radius_km']:.2f} km"
        )

        print(
            f"Local consequence area: "
            f"{casualty['area_km2']:.2f} km²"
        )

        print(
            f"Estimated population within "
            f"consequence zone: "
            f"{casualty['exposed_population']:.0f}"
        )

        print(
            f"Casualty-risk index: "
            f"{casualty['casualty_risk_index']:.2f}/100"
        )

        print(
            f"Casualty-risk classification: "
            f"{casualty['casualty_level']}"
        )

    # -----------------------------------------------------------
    # OVERALL ASSESSMENT
    # -----------------------------------------------------------

    print()

    print(
        "=" * 115
    )

    print(
        "OVERALL ASSESSMENT"
    )

    print("-" * 115)

    valid = [
        item
        for item in assessments
        if item["impact"]
    ]

    if valid:

        maximum_risk = max(
            item["risk_score"]
            for item in valid
        )

        average_risk = (
            sum(
                item["risk_score"]
                for item in valid
            )
            /
            len(valid)
        )

        unique_area = assessment[
            "unique_exposure_area_km2"
        ]

        # Determine the population density of the first
        # predicted impact zone for the overall screening
        # estimate.

        if valid:

            average_density = (
                sum(
                    item["population_density"]
                    for item in valid
                )
                /
                len(valid)
            )

        else:

            average_density = 0.0

        unique_exposed_population = (
            unique_area
            * average_density
        )

        maximum_casualty_index = max(
            item["casualty"][
                "casualty_risk_index"
            ]
            for item in valid
            if item.get("casualty") is not None
        )

        maximum_casualty_level = max(
            (
                item["casualty"]
                for item in valid
                if item.get("casualty") is not None
            ),
            key=lambda x:
                x["casualty_risk_index"]
        )[
            "casualty_level"
        ]

        print(
            f"Fragments reaching ground: "
            f"{len(valid)}"
        )

        print(
            f"Maximum fragment risk score: "
            f"{maximum_risk:.3f}"
        )

        print(
            f"Average fragment risk score: "
            f"{average_risk:.3f}"
        )

        print(
            f"Overall debris risk level: "
            f"{classify_risk(maximum_risk)}"
        )

        print(
            f"Approx. unique consequence area: "
            f"{unique_area:.2f} km²"
        )

        print(
            f"Approx. population exposure: "
            f"{unique_exposed_population:.0f}"
        )

        print(
            f"Maximum casualty-risk index: "
            f"{maximum_casualty_index:.2f}/100"
        )

        print(
            f"Overall casualty-risk classification: "
            f"{maximum_casualty_level}"
        )

    else:

        print(
            "No ground-impact fragments available."
        )

    # -----------------------------------------------------------
    # DEMO INTERPRETATION
    # -----------------------------------------------------------

    print()

    print(
        "DEMO INTERPRETATION"
    )

    print("-" * 115)

    print(
        "The system separates trajectory uncertainty "
        "from local debris consequences."
    )

    print(
        f"The {TRAJECTORY_UNCERTAINTY_KM:.2f} km value "
        "represents uncertainty in the predicted trajectory."
    )

    print(
        "Local consequence zones are calculated separately "
        "around predicted surviving-fragment impact points."
    )

    print(
        "Population exposure is therefore not multiplied "
        "by the full trajectory uncertainty radius."
    )

    # -----------------------------------------------------------
    # LIMITATIONS
    # -----------------------------------------------------------

    print()

    print(
        "IMPORTANT MODEL LIMITATIONS"
    )

    print("-" * 115)

    print(
        "This is a screening-level engineering demonstration "
        "and not a certified public-safety assessment."
    )

    print(
        "Population density is represented using broad "
        "assumptions rather than live census or building data."
    )

    print(
        "The consequence radius is a demonstration parameter "
        "and is not a physical blast or lethal-radius calculation."
    )

    print(
        "The casualty-risk index is a normalized screening "
        "metric and must not be interpreted as predicted deaths."
    )

    print(
        "A real operational system would require high-resolution "
        "population, building, fragment survivability, impact-energy, "
        "wind and uncertainty-distribution data."
    )

    print("=" * 115)


# ===============================================================
# MAIN
# ===============================================================

if __name__ == "__main__":

    assessment = run_assessment()

    print_report(
        assessment
    )
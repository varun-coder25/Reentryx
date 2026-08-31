import math

from validation.falcon9_case import (
    get_falcon9_validation_mission
)

from physics.component_fragments import (
    run_component_fragmentation
)

from physics.fragment_trajectory import (
    propagate_all_fragments
)

from physics.trajectory import (
    simulate_reentry
)

from physics.impact_location import (
    calculate_all_impact_locations
)


# Published ballistic-fit impact solutions
# already extracted from the four HDF5 files.

PUBLISHED_IMPACTS = [
    {
        "dataset":
            "ballistic_fit_sharedstart_1.h5",

        "latitude":
            52.04890,

        "longitude":
            18.94162
    },

    {
        "dataset":
            "ballistic_fit_sharedstart_2.h5",

        "latitude":
            52.18404,

        "longitude":
            17.94191
    },

    {
        "dataset":
            "ballistic_fit_sharedstart_5_1.h5",

        "latitude":
            51.76434,

        "longitude":
            20.70877
    },

    {
        "dataset":
            "ballistic_fit_sharedstart_9_1.h5",

        "latitude":
            52.00983,

        "longitude":
            19.20630
    }
]


def haversine_distance_km(
    lat1,
    lon1,
    lat2,
    lon2
):
    """
    Great-circle distance between two coordinates.
    """

    radius_km = 6371.0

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

    a = min(
        1.0,
        max(0.0, a)
    )

    return (
        2.0
        * radius_km
        * math.asin(
            math.sqrt(a)
        )
    )


def nearest_published_solution(
    latitude,
    longitude
):
    """
    Find the nearest published ballistic-fit
    impact solution.
    """

    best = None
    best_error = float("inf")

    for reference in PUBLISHED_IMPACTS:

        error = haversine_distance_km(
            latitude,
            longitude,
            reference["latitude"],
            reference["longitude"]
        )

        if error < best_error:

            best_error = error
            best = reference

    return (
        best,
        best_error
    )


def get_component_fragment_results(
    mission
):
    """
    Run the same physics pipeline used by the map.
    """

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

    impact_data = (
        calculate_all_impact_locations(
            returned_mission,
            fragment_results,
            parent_trajectory,
            breakup_point
        )
    )

    impact_locations = (
        impact_data[
            "locations"
        ]
    )

    return (
        returned_mission,
        breakup_point,
        fragments,
        fragment_results,
        parent_trajectory,
        impact_locations
    )


def calculate_validation():
    """
    Perform geographic validation of the fragment
    impact model against the published ballistic-fit
    impact solutions.
    """

    mission = (
        get_falcon9_validation_mission()
    )

    print(
        "\nFALCON 9 GEOGRAPHIC VALIDATION"
    )

    print(
        "=" * 116
    )

    print(
        f"Mission: {mission.name}"
    )

    print(
        "Observed event: 19 February 2025"
    )

    print(
        "Validation source: Published Falcon 9 "
        "ballistic-fit HDF5 dataset"
    )

    print(
        "Matching strategy: nearest published impact solution"
    )

    print()

    print(
        f"Published impact solutions: "
        f"{len(PUBLISHED_IMPACTS)}"
    )

    print()

    print(
        "PUBLISHED IMPACT SOLUTIONS"
    )

    print(
        "-" * 116
    )

    print(
        f"{'Dataset':<50}"
        f"{'Latitude':>14}"
        f"{'Longitude':>15}"
    )

    print(
        "-" * 116
    )

    for reference in PUBLISHED_IMPACTS:

        print(
            f"{reference['dataset']:<50}"
            f"{reference['latitude']:>14.5f}"
            f"{reference['longitude']:>15.5f}"
        )

    print(
        "-" * 116
    )

    (
        returned_mission,
        breakup_point,
        fragments,
        fragment_results,
        parent_trajectory,
        impact_locations
    ) = get_component_fragment_results(
        mission
    )

    impact_locations = [
        location
        for location in impact_locations
        if (
            isinstance(
                location,
                dict
            )
            and
            location.get(
                "impact",
                False
            )
            and
            location.get(
                "latitude"
            ) is not None
            and
            location.get(
                "longitude"
            ) is not None
        )
    ]

    print()

    print(
        "MODEL FRAGMENT RESULTS"
    )

    print(
        "-" * 116
    )

    print(
        f"Components/fragments generated: "
        f"{len(fragments)}"
    )

    print(
        f"Ground impacts reached: "
        f"{len(impact_locations)}"
    )

    print()

    print(
        "MODEL IMPACT LOCATIONS"
    )

    print(
        "-" * 116
    )

    print(
        f"{'Component':<50}"
        f"{'Latitude':>14}"
        f"{'Longitude':>15}"
        f"{'Downrange':>15}"
    )

    print(
        "-" * 116
    )

    for location in impact_locations:

        print(
            f"{location['component']:<50}"
            f"{location['latitude']:>14.5f}"
            f"{location['longitude']:>15.5f}"
            f"{location.get('downrange_km', 0.0):>12.1f} km"
        )

    print(
        "-" * 116
    )

    print()

    print(
        "MODEL VS PUBLISHED IMPACT SOLUTIONS"
    )

    print(
        "-" * 116
    )

    print(
        f"{'Component':<50}"
        f"{'Predicted':>25}"
        f"{'Published':>25}"
        f"{'Error':>12}"
    )

    print(
        "-" * 116
    )

    errors = []

    for location in impact_locations:

        reference, error = (
            nearest_published_solution(
                location["latitude"],
                location["longitude"]
            )
        )

        errors.append(
            error
        )

        predicted = (
            f"{location['latitude']:.4f}, "
            f"{location['longitude']:.4f}"
        )

        published = (
            f"{reference['latitude']:.4f}, "
            f"{reference['longitude']:.4f}"
        )

        print(
            f"{location['component']:<50}"
            f"{predicted:>25}"
            f"{published:>25}"
            f"{error:>10.2f} km"
        )

    print(
        "-" * 116
    )

    print()

    print(
        "VALIDATION STATISTICS"
    )

    print(
        "-" * 116
    )

    if errors:

        mean_error = (
            sum(errors)
            / len(errors)
        )

        sorted_errors = sorted(
            errors
        )

        middle = len(
            sorted_errors
        ) // 2

        if len(
            sorted_errors
        ) % 2:

            median_error = (
                sorted_errors[middle]
            )

        else:

            median_error = (
                sorted_errors[middle - 1]
                +
                sorted_errors[middle]
            ) / 2.0

        print(
            f"Comparisons: {len(errors)}"
        )

        print(
            f"Mean geographic error: "
            f"{mean_error:.2f} km"
        )

        print(
            f"Median geographic error: "
            f"{median_error:.2f} km"
        )

        print(
            f"Best match: "
            f"{min(errors):.2f} km"
        )

        print(
            f"Worst match: "
            f"{max(errors):.2f} km"
        )

    else:

        print(
            "No model impact coordinates "
            "were available."
        )

    print(
        "-" * 116
    )

    print()

    print(
        "VALIDATION INTERPRETATION"
    )

    print(
        "-" * 116
    )

    print(
        "The fragment model is anchored to the "
        "parent trajectory position at the breakup altitude."
    )

    print(
        "Fragment downrange propagation is then projected "
        "along the local parent ground-track bearing."
    )

    print(
        "Published ballistic-fit impact solutions are used "
        "as geographic reference points."
    )

    print()

    print(
        "IMPORTANT:"
    )

    print(
        "This remains a reduced-order engineering validation."
    )

    print(
        "The model does not include detailed winds, lift, "
        "crossrange dispersion, secondary fragmentation, "
        "or a high-fidelity atmospheric model."
    )

    return {
        "mission":
            returned_mission,

        "fragments":
            fragments,

        "fragment_results":
            fragment_results,

        "impact_locations":
            impact_locations,

        "errors_km":
            errors
    }


if __name__ == "__main__":

    calculate_validation()
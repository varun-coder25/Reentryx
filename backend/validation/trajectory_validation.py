import math

from validation.falcon9_case import (
    get_falcon9_validation_mission
)

from validation.observed_trajectory import (
    load_observed_trajectories
)

from physics.trajectory import (
    simulate_reentry
)


def haversine_distance_km(
    lat1,
    lon1,
    lat2,
    lon2
):
    """
    Calculate great-circle distance between
    two geographic coordinates.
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

    c = 2.0 * math.atan2(
        math.sqrt(a),
        math.sqrt(1.0 - a)
    )

    return earth_radius_km * c


def extract_model_trajectory(
    mission
):
    """
    Run the existing trajectory model.

    Internally physics.trajectory stores latitude
    and longitude in radians, so they are converted
    to degrees here for validation.
    """

    raw = simulate_reentry(
        mission
    )

    if isinstance(
        raw,
        dict
    ):

        points = raw.get(
            "history",
            raw.get(
                "trajectory",
                []
            )
        )

    elif isinstance(
        raw,
        list
    ):

        points = raw

    else:

        points = []

    model = []

    for point in points:

        if not isinstance(
            point,
            dict
        ):

            continue

        altitude_m = point.get(
            "altitude"
        )

        velocity_m_s = point.get(
            "velocity"
        )

        latitude = point.get(
            "latitude"
        )

        longitude = point.get(
            "longitude"
        )

        if (
            altitude_m is None
            or velocity_m_s is None
            or latitude is None
            or longitude is None
        ):

            continue

        model.append({

            "time_s":
                float(
                    point.get(
                        "time",
                        0.0
                    )
                ),

            "altitude_km":
                float(
                    altitude_m
                ) / 1000.0,

            "velocity_km_s":
                float(
                    velocity_m_s
                ) / 1000.0,

            "latitude":
                math.degrees(
                    float(latitude)
                ),

            "longitude":
                math.degrees(
                    float(longitude)
                )

        })

    return model


def extract_published_trajectory():

    trajectories = (
        load_observed_trajectories()
    )

    if not trajectories:

        return []

    published = []

    # Use the first published ballistic-fit
    # trajectory as the primary reference.
    source = trajectories[0]

    points = source.get(
        "model",
        []
    )

    for point in points:

        altitude_m = point.get(
            "altitude_m"
        )

        speed_m_s = point.get(
            "speed_m_s"
        )

        latitude = point.get(
            "latitude"
        )

        longitude = point.get(
            "longitude"
        )

        if (
            altitude_m is None
            or speed_m_s is None
            or latitude is None
            or longitude is None
        ):

            continue

        published.append({

            "time_s":
                float(
                    point.get(
                        "time",
                        0.0
                    )
                ),

            "altitude_km":
                float(
                    altitude_m
                ) / 1000.0,

            "velocity_km_s":
                float(
                    speed_m_s
                ) / 1000.0,

            "latitude":
                float(latitude),

            "longitude":
                float(longitude)

        })

    return published


def nearest_altitude_point(
    model_point,
    published
):
    """
    Find the published point nearest to
    the model point in altitude.
    """

    if not published:

        return None

    return min(
        published,
        key=lambda point:
            abs(
                point["altitude_km"]
                -
                model_point["altitude_km"]
            )
    )


def compare_trajectory(
    model,
    published
):
    """
    Compare model and published states
    at approximately matching altitudes.
    """

    comparisons = []

    for model_point in model:

        altitude = (
            model_point["altitude_km"]
        )

        if (
            altitude < 40.0
            or
            altitude > 85.0
        ):

            continue

        reference = (
            nearest_altitude_point(
                model_point,
                published
            )
        )

        if reference is None:

            continue

        altitude_difference = abs(
            altitude
            -
            reference["altitude_km"]
        )

        if altitude_difference > 1.5:

            continue

        velocity_error = abs(
            model_point["velocity_km_s"]
            -
            reference["velocity_km_s"]
        )

        geographic_error = (
            haversine_distance_km(
                model_point["latitude"],
                model_point["longitude"],
                reference["latitude"],
                reference["longitude"]
            )
        )

        comparisons.append({

            "altitude_km":
                altitude,

            "model_velocity_km_s":
                model_point[
                    "velocity_km_s"
                ],

            "published_velocity_km_s":
                reference[
                    "velocity_km_s"
                ],

            "velocity_error_km_s":
                velocity_error,

            "model_latitude":
                model_point[
                    "latitude"
                ],

            "model_longitude":
                model_point[
                    "longitude"
                ],

            "published_latitude":
                reference[
                    "latitude"
                ],

            "published_longitude":
                reference[
                    "longitude"
                ],

            "geographic_error_km":
                geographic_error

        })

    return comparisons


def calculate_statistics(
    comparisons
):

    if not comparisons:

        return None

    velocity_errors = [
        item["velocity_error_km_s"]
        for item in comparisons
    ]

    geographic_errors = [
        item["geographic_error_km"]
        for item in comparisons
    ]

    return {

        "count":
            len(comparisons),

        "mean_velocity_error":
            sum(velocity_errors)
            /
            len(velocity_errors),

        "max_velocity_error":
            max(velocity_errors),

        "mean_geographic_error":
            sum(geographic_errors)
            /
            len(geographic_errors),

        "max_geographic_error":
            max(geographic_errors)

    }


def print_checkpoint(
    model,
    published,
    target_altitude
):

    if not model or not published:

        return

    model_point = min(
        model,
        key=lambda point:
            abs(
                point["altitude_km"]
                -
                target_altitude
            )
    )

    reference = (
        nearest_altitude_point(
            model_point,
            published
        )
    )

    if reference is None:

        return

    altitude_difference = abs(
        model_point["altitude_km"]
        -
        reference["altitude_km"]
    )

    if altitude_difference > 2.0:

        return

    velocity_error = abs(
        model_point["velocity_km_s"]
        -
        reference["velocity_km_s"]
    )

    geographic_error = (
        haversine_distance_km(
            model_point["latitude"],
            model_point["longitude"],
            reference["latitude"],
            reference["longitude"]
        )
    )

    print(
        f"{target_altitude:>8.1f} km"
        f"{model_point['velocity_km_s']:>14.3f}"
        f"{reference['velocity_km_s']:>14.3f}"
        f"{velocity_error:>14.3f}"
        f"{model_point['latitude']:>13.4f}"
        f"{model_point['longitude']:>13.4f}"
        f"{geographic_error:>13.2f} km"
    )


def calculate_validation():

    mission = (
        get_falcon9_validation_mission()
    )

    print(
        "\nFALCON 9 TRAJECTORY VALIDATION"
    )

    print("=" * 125)

    print(
        f"Mission: {mission.name}"
    )

    print(
        "Reference: Published Falcon 9 "
        "ballistic-fit HDF5 trajectory"
    )

    print(
        "Validation method: Matching altitude "
        "and comparing velocity + geographic track"
    )

    print()

    model = (
        extract_model_trajectory(
            mission
        )
    )

    published = (
        extract_published_trajectory()
    )

    print(
        f"Our trajectory points: "
        f"{len(model)}"
    )

    print(
        f"Published trajectory points: "
        f"{len(published)}"
    )

    if not model:

        print(
            "\nERROR: Model trajectory "
            "contains no usable points."
        )

        return None

    if not published:

        print(
            "\nERROR: Published trajectory "
            "contains no usable points."
        )

        return None

    # ---------------------------------------------------------
    # Checkpoints
    # ---------------------------------------------------------

    print()

    print(
        "ALTITUDE CHECKPOINT VALIDATION"
    )

    print("-" * 125)

    print(
        f"{'Altitude':>10}"
        f"{'Model V':>14}"
        f"{'Ref V':>14}"
        f"{'V Error':>14}"
        f"{'Model Lat':>14}"
        f"{'Model Lon':>14}"
        f"{'Geo Error':>15}"
    )

    print("-" * 125)

    for altitude in [
        80.0,
        70.0,
        60.0,
        50.0,
        40.0
    ]:

        print_checkpoint(
            model,
            published,
            altitude
        )

    # ---------------------------------------------------------
    # Full comparison
    # ---------------------------------------------------------

    comparisons = (
        compare_trajectory(
            model,
            published
        )
    )

    statistics = (
        calculate_statistics(
            comparisons
        )
    )

    print()

    print(
        "PHYSICS VALIDATION"
    )

    print("-" * 125)

    if statistics is None:

        print(
            "No valid matching points found."
        )

    else:

        print(
            f"Valid altitude comparisons: "
            f"{statistics['count']}"
        )

        print(
            f"Mean velocity error: "
            f"{statistics['mean_velocity_error']:.3f} km/s"
        )

        print(
            f"Maximum velocity error: "
            f"{statistics['max_velocity_error']:.3f} km/s"
        )

        print(
            f"Mean geographic track error: "
            f"{statistics['mean_geographic_error']:.2f} km"
        )

        print(
            f"Maximum geographic track error: "
            f"{statistics['max_geographic_error']:.2f} km"
        )

    print()

    print(
        "VALIDATION INTERPRETATION"
    )

    print("-" * 125)

    print(
        "Velocity agreement evaluates the reduced-order "
        "atmospheric drag and gravity model."
    )

    print(
        "Geographic-track agreement evaluates how closely "
        "the simplified ground-track propagation follows "
        "the published ballistic-fit trajectory."
    )

    print(
        "The two metrics are reported separately so that "
        "geographic-track limitations do not get mistaken "
        "for atmospheric-drag accuracy."
    )

    print()

    print(
        "IMPORTANT:"
    )

    print(
        "The published trajectory is a reconstructed "
        "ballistic-fit product, not a direct measurement "
        "at every point."
    )

    print(
        "This remains a reduced-order engineering "
        "demonstration and is not certification-grade "
        "trajectory reconstruction."
    )

    return {

        "mission":
            mission,

        "model":
            model,

        "published":
            published,

        "comparisons":
            comparisons,

        "statistics":
            statistics

    }


if __name__ == "__main__":

    calculate_validation()
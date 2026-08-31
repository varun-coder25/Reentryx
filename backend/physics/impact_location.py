import math


EARTH_RADIUS_M = 6371000.0


def destination_point(
    latitude_deg,
    longitude_deg,
    bearing_deg,
    distance_m
):
    """
    Calculate destination coordinates on a spherical Earth.
    """

    lat1 = math.radians(latitude_deg)
    lon1 = math.radians(longitude_deg)
    bearing = math.radians(bearing_deg)

    angular_distance = (
        distance_m / EARTH_RADIUS_M
    )

    lat2 = math.asin(
        math.sin(lat1)
        * math.cos(angular_distance)
        +
        math.cos(lat1)
        * math.sin(angular_distance)
        * math.cos(bearing)
    )

    lon2 = (
        lon1
        +
        math.atan2(
            math.sin(bearing)
            * math.sin(angular_distance)
            * math.cos(lat1),

            math.cos(angular_distance)
            -
            math.sin(lat1)
            * math.sin(lat2)
        )
    )

    lon2 = (
        lon2 + 3.0 * math.pi
    ) % (
        2.0 * math.pi
    ) - math.pi

    return (
        math.degrees(lat2),
        math.degrees(lon2)
    )


def get_trajectory_points(
    parent_trajectory
):
    """
    Extract trajectory points from either a list
    or a dictionary containing history/trajectory.
    """

    if isinstance(
        parent_trajectory,
        list
    ):
        return parent_trajectory

    if isinstance(
        parent_trajectory,
        dict
    ):
        return parent_trajectory.get(
            "history",
            parent_trajectory.get(
                "trajectory",
                []
            )
        )

    return []


def get_parent_start_position(
    mission
):
    """
    Get geographic position from mission initial state.
    """

    state = mission.initial_state

    latitude = None
    longitude = None

    if hasattr(
        state,
        "latitude_deg"
    ):
        latitude = state.latitude_deg

    elif hasattr(
        state,
        "lat"
    ):
        latitude = state.lat

    if hasattr(
        state,
        "longitude_deg"
    ):
        longitude = state.longitude_deg

    elif hasattr(
        state,
        "lon"
    ):
        longitude = state.lon

    if (
        latitude is None
        or longitude is None
    ):
        raise AttributeError(
            "InitialState does not contain "
            "recognised latitude/longitude fields. "
            f"Available fields: {vars(state)}"
        )

    return (
        float(latitude),
        float(longitude)
    )


def calculate_initial_bearing(
    trajectory
):
    """
    Calculate the initial geographic ground-track bearing.
    """

    points = get_trajectory_points(
        trajectory
    )

    if len(points) < 2:
        return 90.0

    first = points[0]
    second = points[1]

    lat1 = float(first["latitude"])
    lon1 = float(first["longitude"])

    lat2 = float(second["latitude"])
    lon2 = float(second["longitude"])

    dlon = lon2 - lon1

    x = (
        math.sin(dlon)
        * math.cos(lat2)
    )

    y = (
        math.cos(lat1)
        * math.sin(lat2)
        -
        math.sin(lat1)
        * math.cos(lat2)
        * math.cos(dlon)
    )

    bearing = math.atan2(
        x,
        y
    )

    return (
        math.degrees(bearing)
        + 360.0
    ) % 360.0


def get_breakup_altitude_km(
    breakup_point
):
    """
    Extract breakup altitude from the breakup object.
    """

    possible_fields = [
        "altitude_km",
        "breakup_altitude_km",
        "height_km",
        "altitude"
    ]

    if isinstance(
        breakup_point,
        dict
    ):

        for field in possible_fields:

            if field not in breakup_point:
                continue

            value = breakup_point[field]

            if value is None:
                continue

            value = float(value)

            if abs(value) > 1000.0:
                value /= 1000.0

            return value

    else:

        for field in possible_fields:

            if not hasattr(
                breakup_point,
                field
            ):
                continue

            value = getattr(
                breakup_point,
                field
            )

            if value is None:
                continue

            value = float(value)

            if abs(value) > 1000.0:
                value /= 1000.0

            return value

    return None


def find_breakup_position(
    breakup_point,
    parent_trajectory
):
    """
    Find the parent trajectory point closest to the
    fragment breakup altitude.

    This is the trajectory-calibrated geographic anchor.
    """

    points = get_trajectory_points(
        parent_trajectory
    )

    breakup_altitude_km = (
        get_breakup_altitude_km(
            breakup_point
        )
    )

    if (
        not points
        or breakup_altitude_km is None
    ):
        return None

    closest = None
    smallest_error = float("inf")

    for point in points:

        if "altitude" not in point:
            continue

        altitude_km = (
            float(point["altitude"])
            / 1000.0
        )

        error = abs(
            altitude_km
            -
            breakup_altitude_km
        )

        if error < smallest_error:

            smallest_error = error
            closest = point

    if closest is None:
        return None

    latitude = math.degrees(
        float(
            closest["latitude"]
        )
    )

    longitude = math.degrees(
        float(
            closest["longitude"]
        )
    )

    return {
        "latitude": latitude,
        "longitude": longitude,
        "altitude_km":
            float(
                closest["altitude"]
            ) / 1000.0,
        "time":
            float(
                closest.get(
                    "time",
                    0.0
                )
            )
    }


def calculate_breakup_bearing(
    parent_trajectory,
    breakup_position
):
    """
    Calculate the local ground-track bearing near
    the breakup point.
    """

    points = get_trajectory_points(
        parent_trajectory
    )

    if len(points) < 2:
        return 90.0

    target_lat = math.radians(
        breakup_position["latitude"]
    )

    target_lon = math.radians(
        breakup_position["longitude"]
    )

    closest_index = 0
    smallest_error = float("inf")

    for index, point in enumerate(points):

        lat = float(
            point["latitude"]
        )

        lon = float(
            point["longitude"]
        )

        error = (
            abs(lat - target_lat)
            +
            abs(lon - target_lon)
        )

        if error < smallest_error:

            smallest_error = error
            closest_index = index

    first_index = max(
        0,
        closest_index - 2
    )

    last_index = min(
        len(points) - 1,
        closest_index + 2
    )

    if first_index == last_index:
        return calculate_initial_bearing(
            points
        )

    first = points[first_index]
    last = points[last_index]

    lat1 = float(
        first["latitude"]
    )

    lon1 = float(
        first["longitude"]
    )

    lat2 = float(
        last["latitude"]
    )

    lon2 = float(
        last["longitude"]
    )

    dlon = lon2 - lon1

    x = (
        math.sin(dlon)
        * math.cos(lat2)
    )

    y = (
        math.cos(lat1)
        * math.sin(lat2)
        -
        math.sin(lat1)
        * math.cos(lat2)
        * math.cos(dlon)
    )

    bearing = math.atan2(
        x,
        y
    )

    return (
        math.degrees(bearing)
        + 360.0
    ) % 360.0


def calculate_fragment_impact_location(
    fragment_result,
    breakup_position,
    bearing_deg
):
    """
    Project fragment downrange from the validated
    breakup position.
    """

    impact = fragment_result.get(
        "impact"
    )

    if not isinstance(
        impact,
        dict
    ):

        return {
            "component": "Unknown",
            "impact": False,
            "status": "INVALID RESULT",
            "latitude": None,
            "longitude": None
        }

    if not impact.get(
        "impact",
        False
    ):

        return {
            "component":
                impact.get(
                    "component",
                    "Unknown"
                ),

            "impact":
                False,

            "status":
                impact.get(
                    "status",
                    "NOT REACHED"
                ),

            "latitude":
                None,

            "longitude":
                None,

            "downrange_km":
                impact.get(
                    "downrange_km",
                    0.0
                )
        }

    downrange_km = float(
        impact.get(
            "downrange_km",
            0.0
        )
    )

    latitude, longitude = (
        destination_point(
            breakup_position["latitude"],
            breakup_position["longitude"],
            bearing_deg,
            downrange_km * 1000.0
        )
    )

    return {
        "component":
            impact.get(
                "component",
                "Unknown"
            ),

        "impact":
            True,

        "status":
            "IMPACT",

        "latitude":
            latitude,

        "longitude":
            longitude,

        "downrange_km":
            downrange_km,

        "impact_velocity_km_s":
            float(
                impact.get(
                    "impact_velocity_km_s",
                    0.0
                )
            ),

        "flight_time_s":
            float(
                impact.get(
                    "flight_time_s",
                    0.0
                )
            )
    }


def calculate_all_impact_locations(
    mission,
    fragment_results,
    parent_trajectory,
    breakup_point=None
):
    """
    Calculate geographic impact locations.

    breakup_point is optional only for backward compatibility.

    When supplied, the model uses the parent trajectory
    position at the breakup altitude.

    If it is not supplied, the function falls back to the
    mission initial position instead of crashing.
    """

    if breakup_point is not None:

        breakup_position = (
            find_breakup_position(
                breakup_point,
                parent_trajectory
            )
        )

    else:

        breakup_position = None

    # Compatibility fallback.

    if breakup_position is None:

        latitude, longitude = (
            get_parent_start_position(
                mission
            )
        )

        breakup_position = {
            "latitude":
                latitude,

            "longitude":
                longitude,

            "altitude_km":
                None,

            "time":
                0.0
        }

    bearing = (
        calculate_breakup_bearing(
            parent_trajectory,
            breakup_position
        )
    )

    locations = []

    for result in fragment_results:

        location = (
            calculate_fragment_impact_location(
                result,
                breakup_position,
                bearing
            )
        )

        locations.append(
            location
        )

    return {
        "locations":
            locations,

        "breakup_position":
            breakup_position,

        "bearing_deg":
            bearing
    }


if __name__ == "__main__":

    print(
        "Impact-location module loaded successfully."
    )
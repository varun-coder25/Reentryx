import math


EARTH_RADIUS = 6_371_000.0


def destination_point(
    latitude_deg,
    longitude_deg,
    distance,
    bearing_deg
):
    """
    Calculate a new latitude/longitude after travelling
    a given distance over a spherical Earth.

    latitude_deg:
        Starting latitude.

    longitude_deg:
        Starting longitude.

    distance:
        Distance travelled in metres.

    bearing_deg:
        Direction of travel in degrees.
        0 = north
        90 = east
        180 = south
        270 = west
    """

    latitude = math.radians(latitude_deg)
    longitude = math.radians(longitude_deg)
    bearing = math.radians(bearing_deg)

    angular_distance = distance / EARTH_RADIUS

    new_latitude = math.asin(
        math.sin(latitude)
        * math.cos(angular_distance)
        + math.cos(latitude)
        * math.sin(angular_distance)
        * math.cos(bearing)
    )

    new_longitude = longitude + math.atan2(
        math.sin(bearing)
        * math.sin(angular_distance)
        * math.cos(latitude),
        math.cos(angular_distance)
        - math.sin(latitude)
        * math.sin(new_latitude)
    )

    new_latitude = math.degrees(new_latitude)
    new_longitude = math.degrees(new_longitude)

    # Keep longitude between -180 and +180.
    new_longitude = (
        new_longitude + 540
    ) % 360 - 180

    return new_latitude, new_longitude


def calculate_ground_track(
    trajectory,
    initial_latitude,
    initial_longitude,
    bearing_deg=90.0
):
    """
    Add geographic coordinates to a trajectory.

    The current prototype assumes a constant heading.
    """

    if not trajectory:
        return []

    results = []

    latitude = initial_latitude
    longitude = initial_longitude

    previous_time = trajectory[0]["time"]
    previous_velocity = trajectory[0]["velocity"]

    for i, point in enumerate(trajectory):

        if i > 0:

            current_time = point["time"]
            current_velocity = point["velocity"]

            dt = current_time - previous_time

            # Average velocity during this timestep.
            average_velocity = (
                previous_velocity + current_velocity
            ) / 2.0

            distance = average_velocity * dt

            latitude, longitude = destination_point(
                latitude,
                longitude,
                distance,
                bearing_deg
            )

            previous_time = current_time
            previous_velocity = current_velocity

        result = point.copy()

        result["latitude"] = latitude
        result["longitude"] = longitude

        results.append(result)

    return results


def find_reentry_point(ground_track):
    """
    Return the final geographic point of the trajectory.
    """

    if not ground_track:
        return None

    return ground_track[-1]


if __name__ == "__main__":

    from missions import get_demo_mission
    from physics.trajectory import simulate_reentry

    mission = get_demo_mission()

    trajectory = simulate_reentry(
        mission
    )

    ground_track = calculate_ground_track(
        trajectory,
        mission.initial_state.latitude_deg,
        mission.initial_state.longitude_deg,
        bearing_deg=90.0
    )

    reentry = find_reentry_point(
        ground_track
    )

    print("\nGROUND TRACK ANALYSIS")
    print("-" * 60)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Initial position: "
        f"{mission.initial_state.latitude_deg:.4f}°, "
        f"{mission.initial_state.longitude_deg:.4f}°"
    )

    print(
        f"Predicted re-entry position: "
        f"{reentry['latitude']:.4f}°, "
        f"{reentry['longitude']:.4f}°"
    )

    print(
        f"Simulation time: "
        f"{reentry['time']:.1f} seconds"
    )
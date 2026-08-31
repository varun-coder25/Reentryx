import math

from physics.component_fragments import (
    run_component_fragmentation,
)


EARTH_RADIUS_M = 6_371_000.0
GRAVITY = 9.80665
EARTH_ROTATION_RATE = 7.2921159e-5


def atmospheric_density(altitude_m):
    altitude_m = max(altitude_m, 0.0)

    rho0 = 1.225
    scale_height = 8500.0

    return rho0 * math.exp(
        -altitude_m / scale_height
    )


def get_breakup_coordinate(breakup_point):

    latitude = breakup_point.get("latitude")
    longitude = breakup_point.get("longitude")

    if latitude is None or longitude is None:
        return None, None

    latitude = float(latitude)
    longitude = float(longitude)

    # Breakup coordinates from the physics pipeline
    # are normally stored in radians.
    if abs(latitude) <= math.pi / 2:
        latitude = math.degrees(latitude)

    if abs(longitude) <= math.pi:
        longitude = math.degrees(longitude)

    return latitude, longitude


def get_breakup_heading(breakup_point):

    heading = breakup_point.get("heading")

    if heading is None:
        return math.radians(90.0)

    heading = float(heading)

    if abs(heading) > 2.0 * math.pi:
        heading = math.radians(heading)

    return heading


def update_geographic_position(
    latitude,
    longitude,
    altitude,
    velocity,
    flight_path_angle,
    heading,
    dt
):
    """
    Propagate geographic position on a spherical Earth.
    """

    radius = (
        EARTH_RADIUS_M
        + max(altitude, 0.0)
    )

    horizontal_velocity = (
        velocity
        * math.cos(flight_path_angle)
    )

    north_velocity = (
        horizontal_velocity
        * math.cos(heading)
    )

    east_velocity = (
        horizontal_velocity
        * math.sin(heading)
    )

    latitude_rate = (
        north_velocity / radius
    )

    cos_latitude = math.cos(latitude)

    if abs(cos_latitude) < 1e-8:

        longitude_rate = 0.0

    else:

        longitude_rate = (
            east_velocity
            / (radius * cos_latitude)
        )

    longitude_rate -= EARTH_ROTATION_RATE

    new_latitude = (
        latitude
        + latitude_rate * dt
    )

    new_longitude = (
        longitude
        + longitude_rate * dt
    )

    new_latitude = max(
        -math.pi / 2,
        min(math.pi / 2, new_latitude)
    )

    new_longitude = (
        new_longitude
        + 3.0 * math.pi
    ) % (
        2.0 * math.pi
    ) - math.pi

    return new_latitude, new_longitude


def update_heading(
    heading,
    flight_path_angle,
    velocity,
    altitude,
    dt
):
    """
    Small spherical-Earth curvature correction.
    """

    if velocity <= 1.0:
        return heading

    radius = (
        EARTH_RADIUS_M
        + max(altitude, 0.0)
    )

    correction = (
        velocity
        / radius
        * math.sin(flight_path_angle)
        * dt
    )

    return heading + correction


def propagate_fragment(
    fragment,
    breakup_point,
    time_step=0.25,
    max_time=1800.0,
):
    """
    Propagate one fragment.

    In addition to the existing ballistic state,
    latitude, longitude and heading are propagated.
    """

    altitude = float(
        breakup_point["altitude"]
    )

    velocity = float(
        breakup_point["velocity"]
    )

    flight_path_angle = (
        breakup_point.get(
            "flight_path_angle"
        )
    )

    if flight_path_angle is None:

        flight_path_angle = math.radians(-2.8)

    elif abs(flight_path_angle) > math.pi:

        flight_path_angle = math.radians(
            flight_path_angle
        )

    latitude_deg, longitude_deg = (
        get_breakup_coordinate(
            breakup_point
        )
    )

    if (
        latitude_deg is None
        or longitude_deg is None
    ):

        latitude = None
        longitude = None

    else:

        latitude = math.radians(
            latitude_deg
        )

        longitude = math.radians(
            longitude_deg
        )

    heading = get_breakup_heading(
        breakup_point
    )

    downrange = 0.0
    elapsed = 0.0

    history = []

    termination_reason = "MAX_TIME"

    while (
        altitude > 0.0
        and elapsed < max_time
        and velocity > 10.0
    ):

        rho = atmospheric_density(
            altitude
        )

        drag_force = (
            0.5
            * rho
            * velocity
            * velocity
            * fragment.drag_coefficient
            * fragment.area_m2
        )

        drag_acceleration = (
            drag_force
            / max(
                fragment.mass_kg,
                0.001
            )
        )

        altitude_rate = (
            velocity
            * math.sin(
                flight_path_angle
            )
        )

        horizontal_velocity = (
            velocity
            * math.cos(
                flight_path_angle
            )
        )

        downrange_rate = (
            horizontal_velocity
        )

        velocity_rate = (
            -drag_acceleration
            - GRAVITY
            * math.sin(
                flight_path_angle
            )
        )

        if velocity > 1.0:

            angle_rate = (
                (
                    velocity
                    / (
                        EARTH_RADIUS_M
                        + altitude
                    )
                )
                - (
                    GRAVITY
                    / velocity
                )
            ) * math.cos(
                flight_path_angle
            )

        else:

            angle_rate = 0.0

        altitude += (
            altitude_rate
            * time_step
        )

        downrange += (
            downrange_rate
            * time_step
        )

        velocity += (
            velocity_rate
            * time_step
        )

        flight_path_angle += (
            angle_rate
            * time_step
        )

        velocity = max(
            velocity,
            10.0
        )

        if (
            latitude is not None
            and longitude is not None
        ):

            (
                latitude,
                longitude
            ) = update_geographic_position(
                latitude,
                longitude,
                altitude,
                velocity,
                flight_path_angle,
                heading,
                time_step
            )

            heading = update_heading(
                heading,
                flight_path_angle,
                velocity,
                altitude,
                time_step
            )

        elapsed += time_step

        if altitude <= 0.0:

            altitude = 0.0
            termination_reason = "IMPACT"

        history.append({

            "time": elapsed,

            "altitude": altitude,

            "velocity": velocity,

            "flight_path_angle":
                flight_path_angle,

            "heading":
                heading,

            "downrange_m":
                downrange,

            "density":
                rho,

            "drag_force_n":
                drag_force,

            "drag_acceleration_m_s2":
                drag_acceleration,

            "vertical_velocity_m_s":
                velocity
                * math.sin(
                    flight_path_angle
                ),

            "horizontal_velocity_m_s":
                horizontal_velocity,

            "latitude":
                latitude,

            "longitude":
                longitude,

            "latitude_deg":
                (
                    math.degrees(latitude)
                    if latitude is not None
                    else None
                ),

            "longitude_deg":
                (
                    math.degrees(longitude)
                    if longitude is not None
                    else None
                )

        })

        if termination_reason == "IMPACT":
            break

    if altitude <= 0.0:

        termination_reason = "IMPACT"

    elif elapsed >= max_time:

        termination_reason = "MAX_TIME"

    elif velocity <= 10.0:

        termination_reason = "LOW_VELOCITY"

    return {
        "history": history,
        "termination_reason":
            termination_reason
    }


def get_impact_result(
    fragment,
    propagation
):
    """
    Extract final fragment state.
    """

    trajectory = propagation["history"]

    termination_reason = (
        propagation["termination_reason"]
    )

    if not trajectory:

        return {
            "fragment":
                fragment.fragment_id,

            "component":
                fragment.component_name,

            "impact":
                False,

            "status":
                "NO TRAJECTORY"
        }

    final = trajectory[-1]

    impact = (
        termination_reason == "IMPACT"
    )

    if impact:

        status = "IMPACT"

    elif termination_reason == "LOW_VELOCITY":

        status = "LOW VELOCITY"

    else:

        status = "NOT REACHED"

    return {

        "fragment":
            fragment.fragment_id,

        "component":
            fragment.component_name,

        "impact":
            impact,

        "status":
            status,

        "termination_reason":
            termination_reason,

        "flight_time_s":
            final["time"],

        "impact_velocity_m_s":
            final["velocity"],

        "impact_velocity_km_s":
            final["velocity"] / 1000.0,

        "downrange_km":
            final["downrange_m"] / 1000.0,

        "final_altitude_km":
            final["altitude"] / 1000.0,

        "heading_deg":
            math.degrees(
                final["heading"]
            ),

        "latitude":
            final.get(
                "latitude_deg"
            ),

        "longitude":
            final.get(
                "longitude_deg"
            )
    }


def propagate_all_fragments(
    fragments,
    breakup_point
):
    """
    Propagate every fragment independently.
    """

    results = []

    for fragment in fragments:

        propagation = (
            propagate_fragment(
                fragment,
                breakup_point
            )
        )

        impact = (
            get_impact_result(
                fragment,
                propagation
            )
        )

        results.append({

            "fragment":
                fragment,

            "trajectory":
                propagation["history"],

            "propagation":
                propagation,

            "impact":
                impact

        })

    return results


if __name__ == "__main__":

    (
        mission,
        breakup_point,
        separation_results,
        fragments
    ) = run_component_fragmentation()

    results = propagate_all_fragments(
        fragments,
        breakup_point
    )

    print(
        "\nFRAGMENT TRAJECTORY ANALYSIS"
    )

    print("=" * 120)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Breakup altitude: "
        f"{breakup_point['altitude'] / 1000:.2f} km"
    )

    print(
        f"Breakup velocity: "
        f"{breakup_point['velocity'] / 1000:.3f} km/s"
    )

    print()

    print(
        f"{'Fragment':<42}"
        f"{'Final Vel.':>15}"
        f"{'Flight Time':>15}"
        f"{'Downrange':>15}"
        f"{'Final Alt.':>15}"
        f"  Status"
    )

    print("-" * 120)

    for result in results:

        impact = result["impact"]

        print(
            f"{impact['component']:<42}"
            f"{impact['impact_velocity_km_s']:>11.3f} km/s"
            f"{impact['flight_time_s']:>11.1f} s"
            f"{impact['downrange_km']:>11.1f} km"
            f"{impact['final_altitude_km']:>11.2f} km"
            f"  {impact['status']}"
        )

        if impact.get("latitude") is not None:

            print(
                f"{'':42}"
                f"Impact: "
                f"{impact['latitude']:.4f}°, "
                f"{impact['longitude']:.4f}°"
            )

    print("-" * 120)

    impact_count = sum(
        1
        for result in results
        if result["impact"]["impact"]
    )

    print(
        f"\nFragments propagated: "
        f"{len(results)}"
    )

    print(
        f"Ground impacts reached: "
        f"{impact_count}"
    )

    print(
        f"Fragments not reaching ground "
        f"within propagation limits: "
        f"{len(results) - impact_count}"
    )

    print(
        "\nNOTE:"
    )

    print(
        "Each fragment is propagated independently "
        "using its mass, effective aerodynamic area "
        "and drag coefficient."
    )

    print(
        "Each fragment also propagates its own "
        "latitude, longitude and heading."
    )

    print(
        "This remains a reduced-order demonstration "
        "model and does not include lift, winds, "
        "ablation, secondary fragmentation, or a "
        "high-fidelity atmospheric model."
    )
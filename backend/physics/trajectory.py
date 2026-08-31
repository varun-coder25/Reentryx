import math


# Earth constants
EARTH_RADIUS = 6_371_000.0          # metres
EARTH_MU = 3.986004418e14            # m^3/s^2
EARTH_ROTATION_RATE = 7.2921159e-5   # rad/s

# Atmosphere
SEA_LEVEL_DENSITY = 1.225            # kg/m^3
SCALE_HEIGHT = 8500.0                # metres


def atmospheric_density(altitude):
    """
    Simple exponential atmospheric density model.
    """

    if altitude < 0:
        altitude = 0

    return SEA_LEVEL_DENSITY * math.exp(
        -altitude / SCALE_HEIGHT
    )


def gravity_acceleration(altitude):
    """
    Gravitational acceleration at a given altitude.
    """

    radius = EARTH_RADIUS + altitude

    return EARTH_MU / (radius ** 2)


def drag_acceleration(
    altitude,
    velocity,
    mass,
    area,
    drag_coefficient
):
    """
    Aerodynamic drag acceleration.

    D = 0.5 * rho * V^2 * Cd * A
    """

    density = atmospheric_density(altitude)

    drag_force = (
        0.5
        * density
        * velocity ** 2
        * drag_coefficient
        * area
    )

    return drag_force / mass


def derivatives(
    state,
    mass,
    area,
    drag_coefficient
):
    """
    Calculate derivatives of:

    altitude
    velocity
    flight-path angle
    heading
    """

    altitude, velocity, gamma, heading = state

    radius = EARTH_RADIUS + altitude

    gravity = gravity_acceleration(
        altitude
    )

    drag = drag_acceleration(
        altitude,
        velocity,
        mass,
        area,
        drag_coefficient
    )

    # Vertical motion
    dh_dt = velocity * math.sin(gamma)

    # Velocity changes due to gravity and drag
    dv_dt = (
        -drag
        - gravity * math.sin(gamma)
    )

    # Flight-path angle changes because of
    # Earth curvature and gravity
    dgamma_dt = (
        (velocity / radius)
        - (gravity / velocity)
    ) * math.cos(gamma)

    # Simple curvature term for heading.
    # This is intentionally conservative for our prototype.
    dheading_dt = 0.0

    return (
        dh_dt,
        dv_dt,
        dgamma_dt,
        dheading_dt
    )


def rk4_step(
    state,
    dt,
    mass,
    area,
    drag_coefficient
):
    """
    Fourth-order Runge-Kutta integration.
    """

    k1 = derivatives(
        state,
        mass,
        area,
        drag_coefficient
    )

    state2 = [
        state[i] + 0.5 * dt * k1[i]
        for i in range(4)
    ]

    k2 = derivatives(
        state2,
        mass,
        area,
        drag_coefficient
    )

    state3 = [
        state[i] + 0.5 * dt * k2[i]
        for i in range(4)
    ]

    k3 = derivatives(
        state3,
        mass,
        area,
        drag_coefficient
    )

    state4 = [
        state[i] + dt * k3[i]
        for i in range(4)
    ]

    k4 = derivatives(
        state4,
        mass,
        area,
        drag_coefficient
    )

    return [
        state[i]
        + (dt / 6.0)
        * (
            k1[i]
            + 2 * k2[i]
            + 2 * k3[i]
            + k4[i]
        )
        for i in range(4)
    ]


def update_coordinates(
    latitude,
    longitude,
    altitude,
    velocity,
    gamma,
    heading,
    dt
):
    """
    Update latitude and longitude using the
    horizontal component of velocity.

    Earth is treated as a sphere.

    Earth rotation is included in longitude.
    """

    radius = EARTH_RADIUS + altitude

    horizontal_velocity = (
        velocity * math.cos(gamma)
    )

    north_velocity = (
        horizontal_velocity * math.cos(heading)
    )

    east_velocity = (
        horizontal_velocity * math.sin(heading)
    )

    latitude_rate = (
        north_velocity / radius
    )

    longitude_rate = (
        east_velocity
        / (radius * math.cos(latitude))
    )

    # Earth rotates eastward relative to inertial space.
    longitude_rate -= EARTH_ROTATION_RATE

    new_latitude = (
        latitude
        + latitude_rate * dt
    )

    new_longitude = (
        longitude
        + longitude_rate * dt
    )

    # Keep latitude within physical bounds.
    new_latitude = max(
        -math.pi / 2,
        min(math.pi / 2, new_latitude)
    )

    # Keep longitude between -pi and +pi.
    new_longitude = (
        new_longitude + 3 * math.pi
    ) % (2 * math.pi) - math.pi

    return (
        new_latitude,
        new_longitude
    )

def update_heading(
    heading,
    gamma,
    dt
):
    """
    Update heading during atmospheric flight.

    A spherical-Earth approximation is used. The
    heading naturally changes as the trajectory
    follows the curved Earth.

    This is a reduced-order approximation and is
    intended for demonstration/validation rather
    than high-fidelity orbital propagation.
    """

    # Approximate curvature-induced heading change.
    horizontal_speed_factor = math.cos(gamma)

    if horizontal_speed_factor < 1e-6:
        return heading

    turn_rate = (
        horizontal_speed_factor
        / EARTH_RADIUS
    )

    return heading + turn_rate * dt
def simulate_reentry(
    mission,
    dt=0.1,
    max_time=2000.0
):
    """
    Simulate atmospheric re-entry.

    The mission provides:

    Vehicle:
        mass
        area
        drag coefficient

    Initial state:
        altitude
        velocity
        entry angle
        latitude
        longitude
    """

    vehicle = mission.vehicle
    initial = mission.initial_state

    altitude = (
        initial.altitude_km * 1000.0
    )

    velocity = (
        initial.velocity_kms * 1000.0
    )

    gamma = math.radians(
        initial.entry_angle_deg
    )

    # Initial heading.
    # Eastward is used for the current
    # counterfactual demonstration.
    heading = math.radians(90.0)

    latitude = math.radians(
        initial.latitude_deg
    )

    longitude = math.radians(
        initial.longitude_deg
    )

    state = [
        altitude,
        velocity,
        gamma,
        heading
    ]

    results = []
    time = 0.0

    while (
        time <= max_time
        and state[0] > 0
        and state[1] > 10
    ):

        altitude = state[0]
        velocity = state[1]
        gamma = state[2]
        heading = state[3]

        results.append({
            "time": time,
            "altitude": altitude,
            "velocity": velocity,
            "flight_path_angle": gamma,
            "heading": heading,

            "latitude": latitude,
            "longitude": longitude,

            "density": atmospheric_density(
                altitude
            ),

            "gravity": gravity_acceleration(
                altitude
            ),

            "drag_acceleration": drag_acceleration(
                altitude,
                velocity,
                vehicle.mass,
                vehicle.area,
                vehicle.drag_coefficient
            )
        })

        # Integrate altitude / velocity / angle
        state = rk4_step(
            state,
            dt,
            vehicle.mass,
            vehicle.area,
            vehicle.drag_coefficient
        )

        # Update geographic position
        latitude, longitude = update_coordinates(
            latitude,
            longitude,
            state[0],
            state[1],
            state[2],
            state[3],
            dt
        )
        heading = update_heading(
    heading,
    state[2],
    dt
)

    state[3] = heading
    time += dt

    return results


if __name__ == "__main__":

    from missions import get_demo_mission

    mission = get_demo_mission()

    trajectory = simulate_reentry(
        mission
    )

    print("\nRE-ENTRY TRAJECTORY")
    print("-" * 70)

    print(
        f"Mission: {mission.name}"
    )

    print(
        f"Simulation object: "
        f"{mission.vehicle.name}"
    )

    print("-" * 70)

    print(
        f"{'Time':>8}"
        f"{'Altitude':>14}"
        f"{'Velocity':>14}"
        f"{'Latitude':>14}"
        f"{'Longitude':>14}"
    )

    print("-" * 70)

    for point in trajectory:

        if abs(point["time"] % 20.0) < 0.05:

            print(
                f"{point['time']:8.1f}"
                f"{point['altitude'] / 1000:14.2f}"
                f"{point['velocity'] / 1000:14.3f}"
                f"{math.degrees(point['latitude']):14.4f}"
                f"{math.degrees(point['longitude']):14.4f}"
            )

    print("-" * 70)

    final = trajectory[-1]

    print(
        f"\nSimulation ended at "
        f"{final['time']:.1f} seconds."
    )

    print(
        f"Final altitude: "
        f"{final['altitude'] / 1000:.2f} km"
    )

    print(
        f"Final velocity: "
        f"{final['velocity'] / 1000:.3f} km/s"
    )

    print(
        f"Predicted latitude: "
        f"{math.degrees(final['latitude']):.4f}°"
    )

    print(
        f"Predicted longitude: "
        f"{math.degrees(final['longitude']):.4f}°"
    )
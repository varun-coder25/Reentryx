from missions import get_demo_mission


mission = get_demo_mission()

print("\nMISSION CASE STUDY")
print("-" * 60)

print(f"Mission: {mission.name}")
print(f"Launch vehicle: {mission.launch_vehicle}")
print(f"Payload: {mission.payload}")
print(f"Date: {mission.mission_date}")
print(f"Scenario: {mission.scenario_type}")

print("\nSimulation Object")
print("-" * 60)

print(f"Mass: {mission.vehicle.mass} kg")
print(f"Area: {mission.vehicle.area} m²")
print(f"Drag coefficient: {mission.vehicle.drag_coefficient}")
print(f"Nose radius: {mission.vehicle.nose_radius} m")

print("\nInitial Re-entry State")
print("-" * 60)

print(f"Altitude: {mission.initial_state.altitude_km} km")
print(f"Velocity: {mission.initial_state.velocity_kms} km/s")
print(f"Entry angle: {mission.initial_state.entry_angle_deg}°")
print(f"Latitude: {mission.initial_state.latitude_deg}°")
print(f"Longitude: {mission.initial_state.longitude_deg}°")
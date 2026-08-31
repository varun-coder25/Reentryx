import matplotlib.pyplot as plt

from physics.trajectory import simulate_reentry
from physics.heating import calculate_heating_history


trajectory = simulate_reentry()

heated_trajectory = calculate_heating_history(
    trajectory,
    nose_radius=0.5
)

time = [p["time"] for p in heated_trajectory]
altitude = [p["altitude"] / 1000 for p in heated_trajectory]
heating = [p["heating_rate"] / 1_000_000 for p in heated_trajectory]


plt.figure()
plt.plot(time, heating)
plt.xlabel("Time (s)")
plt.ylabel("Heating Rate (MW/m²)")
plt.title("Re-entry Heating Rate")
plt.grid(True)
plt.show()


plt.figure()
plt.plot(altitude, heating)
plt.xlabel("Altitude (km)")
plt.ylabel("Heating Rate (MW/m²)")
plt.title("Heating Rate vs Altitude")
plt.grid(True)
plt.show()
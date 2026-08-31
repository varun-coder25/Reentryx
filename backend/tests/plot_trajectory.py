import matplotlib.pyplot as plt

from physics.trajectory import simulate_reentry


trajectory = simulate_reentry()

time = [point["time"] for point in trajectory]
altitude = [point["altitude"] / 1000 for point in trajectory]
velocity = [point["velocity"] / 1000 for point in trajectory]


plt.figure()
plt.plot(time, altitude)
plt.xlabel("Time (s)")
plt.ylabel("Altitude (km)")
plt.title("Re-entry Altitude")
plt.grid(True)
plt.show()


plt.figure()
plt.plot(time, velocity)
plt.xlabel("Time (s)")
plt.ylabel("Velocity (km/s)")
plt.title("Re-entry Velocity")
plt.grid(True)
plt.show()
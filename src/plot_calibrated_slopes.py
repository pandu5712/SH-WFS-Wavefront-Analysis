
import csv
import os
import numpy as np
import matplotlib.pyplot as plt

INPUT_FILE = "outputs/shwfs/calibrated_slopes.csv"
OUTPUT_FILE = "outputs/shwfs/calibrated_slope_vector_map.png"

rows, cols = [], []
slope_x, slope_y = [], []

# Read calibrated slopes
with open(INPUT_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for data in reader:
        rows.append(int(data["row"]))
        cols.append(int(data["col"]))
        slope_x.append(float(data["slope_x_rad"]))
        slope_y.append(float(data["slope_y_rad"]))

if not rows:
    raise ValueError("No slope data found.")

# Convert radians to microradians
u = np.array(slope_x) * 1e6
v = np.array(slope_y) * 1e6

magnitude = np.sqrt(u**2 + v**2)

# Plot slope vectors
plt.figure(figsize=(10, 8))

q = plt.quiver(
    cols, rows, u, v, magnitude,
    cmap="viridis",
    angles="xy",
    scale_units="xy",
    scale=None,
    width=0.004
)

plt.colorbar(q, label="Slope magnitude (µrad)")
plt.xlabel("Lenslet Column")
plt.ylabel("Lenslet Row")
plt.title("SH-WFS Calibrated Slope Vector Map")

plt.gca().invert_yaxis()
plt.gca().set_aspect("equal")
plt.grid(alpha=0.3)
plt.tight_layout()

os.makedirs("outputs/shwfs", exist_ok=True)
plt.savefig(OUTPUT_FILE, dpi=300)
plt.show()

print("Calibrated slope vector map generated.")
print("Valid lenslets:", len(rows))
print("Mean slope magnitude:", np.mean(magnitude), "µrad")
print("Output:", OUTPUT_FILE)


import csv
import os
import numpy as np
import matplotlib.pyplot as plt

from sensor_config import (
    WAVELENGTH,
    LENSLET_PITCH,
    LENSLET_ROWS,
    LENSLET_COLS
)

INPUT_FILE = "outputs/shwfs/calibrated_slopes.csv"
OUTPUT_DIR = "outputs/shwfs"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# 1. Load calibrated slopes
slopes = {}

with open(INPUT_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for item in reader:
        row = int(item["row"])
        col = int(item["col"])

        slopes[(row, col)] = (
            float(item["slope_x_rad"]),
            float(item["slope_y_rad"])
        )

if not slopes:
    raise ValueError("No calibrated slope data found.")

# 2. Create neighboring lenslet equations
positions = sorted(slopes.keys())
index = {pos: i for i, pos in enumerate(positions)}

A = []
b = []

for row, col in positions:

    sx1, sy1 = slopes[(row, col)]
    current = index[(row, col)]

    # Horizontal neighbor
    right = (row, col + 1)

    if right in index:
        sx2, sy2 = slopes[right]

        equation = np.zeros(len(positions))
        equation[current] = -1
        equation[index[right]] = 1

        A.append(equation)
        b.append(((sx1 + sx2) / 2) * LENSLET_PITCH)

    # Vertical neighbor
    below = (row + 1, col)

    if below in index:
        sx2, sy2 = slopes[below]

        equation = np.zeros(len(positions))
        equation[current] = -1
        equation[index[below]] = 1

        A.append(equation)
        b.append(((sy1 + sy2) / 2) * LENSLET_PITCH)

# 3. Remove piston ambiguity
anchor = np.zeros(len(positions))
anchor[0] = 1

A.append(anchor)
b.append(0.0)

A = np.array(A)
b = np.array(b)

# 4. Least-squares OPD reconstruction
opd_values, residuals, rank, singular_values = np.linalg.lstsq(
    A, b, rcond=None
)

# 5. Arrange OPD values into a 2D grid
opd_map = np.full(
    (LENSLET_ROWS, LENSLET_COLS),
    np.nan
)

for pos, value in zip(positions, opd_values):
    row, col = pos
    opd_map[row, col] = value

# 6. Convert OPD into phase radians
phase_map = (2 * np.pi / WAVELENGTH) * opd_map

# 7. Save OPD and phase separately
np.save(
    os.path.join(OUTPUT_DIR, "reconstructed_opd.npy"),
    opd_map
)

np.save(
    os.path.join(OUTPUT_DIR, "reconstructed_phase.npy"),
    phase_map
)

# 8. Save numerical results as CSV
with open(
    os.path.join(OUTPUT_DIR, "reconstructed_wavefront.csv"),
    "w",
    newline=""
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "row",
        "col",
        "opd_m",
        "phase_rad"
    ])

    for (row, col), opd, phase in zip(
        positions, opd_values,
        (2 * np.pi / WAVELENGTH) * opd_values
    ):
        writer.writerow([row, col, opd, phase])

# 9. Plot reconstructed phase map
masked_phase = np.ma.masked_invalid(phase_map)

plt.figure(figsize=(9, 7))

image = plt.imshow(
    masked_phase,
    origin="upper",
    cmap="jet",
    interpolation="nearest"
)

plt.colorbar(
    image,
    label="Reconstructed Phase (rad)"
)

plt.xlabel("Lenslet Column")
plt.ylabel("Lenslet Row")
plt.title("SH-WFS Reconstructed Wavefront Phase Map")

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "reconstructed_wavefront.png"),
    dpi=300
)

plt.show()

# 10. Calculate statistics
valid_opd = opd_map[np.isfinite(opd_map)]
valid_phase = phase_map[np.isfinite(phase_map)]

print("\nWAVEFRONT RECONSTRUCTION RESULTS")
print("--------------------------------")
print("Valid lenslets:", len(positions))
print("Matrix rank:", rank)

print("\nOPD Statistics:")
print("OPD minimum:", np.min(valid_opd), "m")
print("OPD maximum:", np.max(valid_opd), "m")
print("OPD RMS:", np.std(valid_opd), "m")

print("\nPhase Statistics:")
print("Phase minimum:", np.min(valid_phase), "rad")
print("Phase maximum:", np.max(valid_phase), "rad")
print("Phase RMS:", np.std(valid_phase), "rad")

print("\nWavelength:", WAVELENGTH, "m")
print("Output directory:", OUTPUT_DIR)


import csv
import os
import numpy as np

from sensor_config import (
    WAVELENGTH,
    PUPIL_SIZE,
    PUPIL_DIAMETER,
    LENSLET_ROWS,
    LENSLET_COLS
)

OUTPUT_DIR = "outputs/shwfs"

MEASURED_FILE = os.path.join(
    OUTPUT_DIR, "calibrated_slopes.csv"
)

ORIGINAL_FILE = os.path.join(
    OUTPUT_DIR, "original_coma_phase.npy"
)

# 1. Load original simulated phase
phase = np.load(ORIGINAL_FILE)


# 2. Calculate analytical coma gradients

coords = np.linspace(-1, 1, PUPIL_SIZE)
X, Y = np.meshgrid(coords, coords)

pupil_mask = (X**2 + Y**2) <= 1.0

COMA_STRENGTH = 1.0

# Analytical derivatives of vertical coma
dphi_dx_normalized = (
    COMA_STRENGTH * np.sqrt(8) * 6 * X * Y
)

dphi_dy_normalized = (
    COMA_STRENGTH * np.sqrt(8)
    * (3 * X**2 + 9 * Y**2 - 2)
)

# Convert normalized coordinates to physical coordinates
dphi_dx = dphi_dx_normalized * (2 / PUPIL_DIAMETER)
dphi_dy = dphi_dy_normalized * (2 / PUPIL_DIAMETER)

# Convert phase gradients into wavefront slopes
theoretical_x = (
    WAVELENGTH / (2 * np.pi)
) * dphi_dx

theoretical_y = (
    WAVELENGTH / (2 * np.pi)
) * dphi_dy


# 3. Recreate pupil mask and lenslet boundaries
coords = np.linspace(-1, 1, PUPIL_SIZE)
X, Y = np.meshgrid(coords, coords)

pupil_mask = (X**2 + Y**2) <= 1.0

y_bounds = np.linspace(
    0, PUPIL_SIZE, LENSLET_ROWS + 1, dtype=int
)

x_bounds = np.linspace(
    0, PUPIL_SIZE, LENSLET_COLS + 1, dtype=int
)

# 4. Calculate theoretical mean slope per lenslet
theory = {}

for row in range(LENSLET_ROWS):
    for col in range(LENSLET_COLS):

        y0, y1 = y_bounds[row], y_bounds[row + 1]
        x0, x1 = x_bounds[col], x_bounds[col + 1]

        mask = pupil_mask[y0:y1, x0:x1]

        if np.mean(mask) < 0.15:
            continue

        gx = theoretical_x[y0:y1, x0:x1][mask]
        gy = theoretical_y[y0:y1, x0:x1][mask]

        theory[(row, col)] = (
            np.mean(gx),
            np.mean(gy)
        )

# 5. Load measured calibrated slopes
measured = {}

with open(MEASURED_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for item in reader:
        key = (int(item["row"]), int(item["col"]))

        measured[key] = (
            float(item["slope_x_rad"]),
            float(item["slope_y_rad"])
        )

# 6. Match lenslets
common = sorted(set(theory) & set(measured))

if len(common) < 3:
    raise ValueError("Insufficient matching lenslets.")

tx = np.array([theory[p][0] for p in common])
ty = np.array([theory[p][1] for p in common])

mx = np.array([measured[p][0] for p in common])
my = np.array([measured[p][1] for p in common])

# 7. Calculate validation metrics
def calculate_metrics(reference, measured_values):

    error = measured_values - reference

    rmse = np.sqrt(np.mean(error**2))
    mae = np.mean(np.abs(error))
    bias = np.mean(error)

    if np.std(reference) > 0 and np.std(measured_values) > 0:
        correlation = np.corrcoef(
            reference, measured_values
        )[0, 1]
    else:
        correlation = np.nan

    reverse_correlation = np.corrcoef(
        reference, -measured_values
    )[0, 1]

    denominator = np.dot(reference, reference)

    gain = (
        np.dot(reference, measured_values) / denominator
        if denominator > 0 else np.nan
    )

    return rmse, mae, bias, correlation, reverse_correlation, gain


x_metrics = calculate_metrics(tx, mx)
y_metrics = calculate_metrics(ty, my)

# 8. Save comparison CSV
comparison_file = os.path.join(
    OUTPUT_DIR, "slope_consistency_results.csv"
)

with open(comparison_file, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "row", "col",
        "theoretical_x", "measured_x",
        "theoretical_y", "measured_y"
    ])

    for i, (row, col) in enumerate(common):
        writer.writerow([
            row, col, tx[i], mx[i], ty[i], my[i]
        ])

# 9. Print results
print("\nSLOPE CONSISTENCY VALIDATION")
print("--------------------------------")
print("Matching lenslets:", len(common))

for name, metrics in [
    ("X", x_metrics),
    ("Y", y_metrics)
]:
    rmse, mae, bias, corr, reverse_corr, gain = metrics

    print(f"\n{name} Slope:")
    print("RMSE:", rmse, "rad")
    print("MAE:", mae, "rad")
    print("Bias:", bias, "rad")
    print("Correlation:", corr)
    print("Reverse-sign correlation:", reverse_corr)
    print("Best-fit gain:", gain)

print("\nComparison CSV:", comparison_file)

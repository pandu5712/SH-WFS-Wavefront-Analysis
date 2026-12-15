
import os
import numpy as np
import matplotlib.pyplot as plt

from sensor_config import (
    WAVELENGTH,
    PUPIL_SIZE,
    LENSLET_ROWS,
    LENSLET_COLS
)

OUTPUT_DIR = "outputs/shwfs"

# 1. Load original and reconstructed data
original_phase = np.load(
    os.path.join(OUTPUT_DIR, "original_coma_phase.npy")
)

reconstructed_opd = np.load(
    os.path.join(OUTPUT_DIR, "reconstructed_opd.npy")
)


# 2. Recreate the original lenslet pupil mask
coords = np.linspace(-1, 1, PUPIL_SIZE)
X, Y = np.meshgrid(coords, coords)

pupil_mask = (X**2 + Y**2) <= 1.0

boundaries = np.linspace(
    0, PUPIL_SIZE, LENSLET_ROWS + 1, dtype=int
)

# 3. Calculate original mean OPD per lenslet
original_opd = np.full(
    (LENSLET_ROWS, LENSLET_COLS),
    np.nan
)

for row in range(LENSLET_ROWS):
    for col in range(LENSLET_COLS):

        y0, y1 = boundaries[row], boundaries[row + 1]
        x0, x1 = boundaries[col], boundaries[col + 1]

        local_mask = pupil_mask[y0:y1, x0:x1]

        if np.mean(local_mask) < 0.15:
            continue

        local_phase = original_phase[y0:y1, x0:x1]

        valid_phase = local_phase[local_mask]

        mean_phase = np.mean(valid_phase)

        original_opd[row, col] = (
            mean_phase * WAVELENGTH / (2 * np.pi)
        )

# 4. Select matching valid lenslets
valid = (
    np.isfinite(original_opd)
    & np.isfinite(reconstructed_opd)
)

if np.count_nonzero(valid) < 3:
    raise ValueError("Insufficient matching lenslets.")

original_values = original_opd[valid]
reconstructed_values = reconstructed_opd[valid]

# 5. Remove piston (mean offset)
original_centered = (
    original_values - np.mean(original_values)
)

reconstructed_centered = (
    reconstructed_values - np.mean(reconstructed_values)
)

# 6. Calculate validation metrics
error = reconstructed_centered - original_centered

rmse = np.sqrt(np.mean(error**2))
mae = np.mean(np.abs(error))

correlation = np.corrcoef(
    original_centered,
    reconstructed_centered
)[0, 1]

original_rms = np.sqrt(np.mean(original_centered**2))
reconstructed_rms = np.sqrt(
    np.mean(reconstructed_centered**2)
)

# 7. Prepare comparison maps in nanometres
original_map_nm = np.full_like(original_opd, np.nan)
reconstructed_map_nm = np.full_like(reconstructed_opd, np.nan)
error_map_nm = np.full_like(original_opd, np.nan)

original_map_nm[valid] = original_centered * 1e9
reconstructed_map_nm[valid] = reconstructed_centered * 1e9
error_map_nm[valid] = error * 1e9

# 8. Plot comparison
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

limit = max(
    np.max(np.abs(original_map_nm[valid])),
    np.max(np.abs(reconstructed_map_nm[valid]))
)

im1 = axes[0].imshow(
    np.ma.masked_invalid(original_map_nm),
    cmap="jet",
    vmin=-limit,
    vmax=limit
)
axes[0].set_title("Original OPD (nm)")
plt.colorbar(im1, ax=axes[0])

im2 = axes[1].imshow(
    np.ma.masked_invalid(reconstructed_map_nm),
    cmap="jet",
    vmin=-limit,
    vmax=limit
)
axes[1].set_title("Reconstructed OPD (nm)")
plt.colorbar(im2, ax=axes[1])

error_limit = max(np.max(np.abs(error_map_nm[valid])), 1e-12)

im3 = axes[2].imshow(
    np.ma.masked_invalid(error_map_nm),
    cmap="seismic",
    vmin=-error_limit,
    vmax=error_limit
)
axes[2].set_title("Reconstruction Error (nm)")
plt.colorbar(im3, ax=axes[2])

for ax in axes:
    ax.set_xlabel("Lenslet Column")
    ax.set_ylabel("Lenslet Row")

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "wavefront_validation.png"),
    dpi=300
)

plt.show()

# 9. Print results
print("\nWAVEFRONT VALIDATION RESULTS")
print("--------------------------------")
print("Matching lenslets:", np.count_nonzero(valid))
print("Original OPD RMS:", original_rms * 1e9, "nm")
print("Reconstructed OPD RMS:", reconstructed_rms * 1e9, "nm")
print("RMSE:", rmse * 1e9, "nm")
print("MAE:", mae * 1e9, "nm")
print("Correlation coefficient:", correlation)
print("Output: outputs/shwfs/wavefront_validation.png")

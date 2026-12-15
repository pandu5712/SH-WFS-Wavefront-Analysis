
import os
import numpy as np
import matplotlib.pyplot as plt


# ==========================================
# SH-WFS: Reference and Vertical Coma Test
# ==========================================

GRID_SIZE = 10
PUPIL_SIZE = 128
FFT_SIZE = 64
COMA_STRENGTH = 1.0  # radians

OUTPUT_DIR = "outputs/shwfs"


# 1. Create pupil coordinates

coords = np.linspace(-1, 1, PUPIL_SIZE)
X, Y = np.meshgrid(coords, coords)

R = np.sqrt(X**2 + Y**2)
THETA = np.arctan2(Y, X)

pupil_mask = R <= 1.0


# 2. Generate vertical coma Zernike mode
# Standard normalized vertical-coma form

Z_coma = (
    np.sqrt(8) *
    (3 * R**3 - 2 * R) *
    np.sin(THETA)
)

Z_coma[~pupil_mask] = 0


# 3. Define reference and aberrated phase

reference_phase = np.zeros(
    (PUPIL_SIZE, PUPIL_SIZE)
)

aberrated_phase = COMA_STRENGTH * Z_coma


# 4. Simulate lenslet focal-plane intensity

def generate_sensor_image(phase):

    sensor_size = GRID_SIZE * FFT_SIZE

    sensor = np.zeros(
        (sensor_size, sensor_size),
        dtype=np.float64
    )

    boundaries = np.linspace(
        0, PUPIL_SIZE, GRID_SIZE + 1, dtype=int
    )

    valid_count = 0

    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):

            y0, y1 = boundaries[row], boundaries[row + 1]
            x0, x1 = boundaries[col], boundaries[col + 1]

            mask = pupil_mask[y0:y1, x0:x1]
            local_phase = phase[y0:y1, x0:x1]

            # Ignore lenslets with insufficient illumination
            if np.mean(mask) < 0.15:
                continue

            # Complex optical field
            field = mask * np.exp(1j * local_phase)

            # Fraunhofer diffraction using zero-padded FFT
            focal_field = np.fft.fftshift(
                np.fft.fft2(
                    field,
                    s=(FFT_SIZE, FFT_SIZE)
                )
            )

            intensity = np.abs(focal_field)**2

            # Preserve relative intensity; no per-lenslet peak scaling
            tile_sum = intensity.sum()

            if tile_sum <= 0:
                continue

            intensity /= tile_sum

            sy = row * FFT_SIZE
            sx = col * FFT_SIZE

            sensor[
                sy:sy + FFT_SIZE,
                sx:sx + FFT_SIZE
            ] = intensity

            valid_count += 1

    return sensor, valid_count


# 5. Generate both images

reference_image, reference_count = generate_sensor_image(
    reference_phase
)

coma_image, coma_count = generate_sensor_image(
    aberrated_phase
)


# 6. Save results

os.makedirs(OUTPUT_DIR, exist_ok=True)

np.save(
    os.path.join(OUTPUT_DIR, "reference_coma_test.npy"),
    reference_image
)

np.save(
    os.path.join(OUTPUT_DIR, "vertical_coma_test.npy"),
    coma_image
)

plt.imsave(
    os.path.join(OUTPUT_DIR, "reference_coma_test.png"),
    reference_image,
    cmap="jet"
)

plt.imsave(
    os.path.join(OUTPUT_DIR, "vertical_coma_test.png"),
    coma_image,
    cmap="jet"
)

# Save original ground-truth phase maps
np.save(
    os.path.join(OUTPUT_DIR, "original_coma_phase.npy"),
    aberrated_phase
)

np.save(
    os.path.join(OUTPUT_DIR, "original_reference_phase.npy"),
    reference_phase
)

# Save original coma phase visualization
plt.imsave(
    os.path.join(OUTPUT_DIR, "original_coma_phase.png"),
    aberrated_phase,
    cmap="jet"
)

print("Original ground-truth phase maps saved.")

# 7. Display results

print("SH-WFS Coma Simulation Completed")
print("Pupil size:", PUPIL_SIZE)
print("Lenslet grid:", GRID_SIZE, "x", GRID_SIZE)
print("Coma strength:", COMA_STRENGTH, "radians")
print("Reference valid lenslets:", reference_count)
print("Aberrated valid lenslets:", coma_count)

fig, axes = plt.subplots(1, 2, figsize=(12, 6))

axes[0].imshow(reference_image, cmap="jet")
axes[0].set_title("Reference SH-WFS")

axes[1].imshow(coma_image, cmap="jet")
axes[1].set_title("Vertical Coma SH-WFS")

for ax in axes:
    ax.axis("off")

plt.tight_layout()
plt.show()

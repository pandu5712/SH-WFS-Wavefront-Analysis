
import os
import numpy as np
import matplotlib.pyplot as plt

from sensor_config import (
    WAVELENGTH,
    LENSLET_FOCAL_LENGTH,
    PUPIL_DIAMETER,
    PUPIL_SIZE,
    LENSLET_ROWS,
    LENSLET_COLS,
    FFT_SIZE
)


OUTPUT_DIR = "outputs/shwfs"

# Known input angular tilts
KNOWN_SLOPE_X = 100e-6   # radians
KNOWN_SLOPE_Y = -80e-6   # radians

# 1. Create pupil coordinates
coords = np.linspace(-1, 1, PUPIL_SIZE)
X, Y = np.meshgrid(coords, coords)

x_physical = X * PUPIL_DIAMETER / 2
y_physical = Y * PUPIL_DIAMETER / 2

pupil_mask = X**2 + Y**2 <= 1

# 2. Generate known linear-tilt phase
reference_phase = np.zeros((PUPIL_SIZE, PUPIL_SIZE))

tilted_phase = (
    2 * np.pi / WAVELENGTH
) * (
    KNOWN_SLOPE_X * x_physical
    + KNOWN_SLOPE_Y * y_physical
)

# 3. Generate SH-WFS image
def generate_sensor_image(phase):

    sensor = np.zeros(
        (LENSLET_ROWS * FFT_SIZE,
         LENSLET_COLS * FFT_SIZE)
    )

    y_bounds = np.linspace(
        0, PUPIL_SIZE, LENSLET_ROWS + 1, dtype=int
    )

    x_bounds = np.linspace(
        0, PUPIL_SIZE, LENSLET_COLS + 1, dtype=int
    )

    for row in range(LENSLET_ROWS):
        for col in range(LENSLET_COLS):

            y0, y1 = y_bounds[row], y_bounds[row + 1]
            x0, x1 = x_bounds[col], x_bounds[col + 1]

            mask = pupil_mask[y0:y1, x0:x1]

            if np.mean(mask) < 0.15:
                continue

            local_phase = phase[y0:y1, x0:x1]

            field = mask * np.exp(1j * local_phase)

            focal_field = np.fft.fftshift(
                np.fft.fft2(
                    field,
                    s=(FFT_SIZE, FFT_SIZE)
                )
            )

            intensity = np.abs(focal_field)**2
            total = intensity.sum()

            if total <= 0:
                continue

            intensity /= total

            sensor[
                row * FFT_SIZE:(row + 1) * FFT_SIZE,
                col * FFT_SIZE:(col + 1) * FFT_SIZE
            ] = intensity

    return sensor


# 4. Generate reference and tilted images
reference_image = generate_sensor_image(reference_phase)
tilted_image = generate_sensor_image(tilted_phase)

# 5. Calculate centroid
def calculate_centroid(image):

    total = np.sum(image)

    if total <= 0:
        return None

    height, width = image.shape

    y, x = np.indices(image.shape)

    center_x = width // 2
    center_y = height // 2

    phase_x = 2 * np.pi * (x - center_x) / width
    phase_y = 2 * np.pi * (y - center_y) / height

    complex_x = np.sum(image * np.exp(1j * phase_x))
    complex_y = np.sum(image * np.exp(1j * phase_y))

    dx = np.angle(complex_x) * width / (2 * np.pi)
    dy = np.angle(complex_y) * height / (2 * np.pi)

    return dx, dy


# Define lenslet boundaries for analysis
x_bounds = np.linspace(
    0, PUPIL_SIZE, LENSLET_COLS + 1, dtype=int
)

y_bounds = np.linspace(
    0, PUPIL_SIZE, LENSLET_ROWS + 1, dtype=int
)


# 6. Calculate individual lenslet centroid shifts

shifts_x = []
shifts_y = []
lenslet_widths = []

for row in range(LENSLET_ROWS):
    for col in range(LENSLET_COLS):

        y0 = row * FFT_SIZE
        x0 = col * FFT_SIZE

        ref_tile = reference_image[
            y0:y0 + FFT_SIZE,
            x0:x0 + FFT_SIZE
        ]

        tilt_tile = tilted_image[
            y0:y0 + FFT_SIZE,
            x0:x0 + FFT_SIZE
        ]

        if ref_tile.sum() <= 0 or tilt_tile.sum() <= 0:
            continue

        ref_center = calculate_centroid(ref_tile)
        tilt_center = calculate_centroid(tilt_tile)

        dx = tilt_center[0] - ref_center[0]
        dy = tilt_center[1] - ref_center[1]

        
        shifts_x.append(dx)
        shifts_y.append(dy)

        lenslet_widths.append(
            (
                x_bounds[col + 1] - x_bounds[col],
                y_bounds[row + 1] - y_bounds[row]
            )
        )

# Compare shifts by lenslet dimensions
print("\nINDIVIDUAL LENSLET ANALYSIS")


for width in sorted(set(lenslet_widths)):
    indices = [
        i for i, item in enumerate(lenslet_widths)
        if item == width
    ]

    print(
        f"\nLenslet dimensions {width}: "
        f"Count = {len(indices)}"
    )

    print(
        "Mean X shift:",
        np.mean(np.array(shifts_x)[indices]),
        "pixels"
    )

    print(
        "Mean Y shift:",
        np.mean(np.array(shifts_y)[indices]),
        "pixels"
    )


# 7. Convert FFT displacement to angular slope
pupil_sample_pitch = PUPIL_DIAMETER / (PUPIL_SIZE - 1)

focal_sample_pitch = (
    WAVELENGTH * LENSLET_FOCAL_LENGTH
    / (FFT_SIZE * pupil_sample_pitch)
)

measured_x = (
    np.mean(shifts_x) * focal_sample_pitch
    / LENSLET_FOCAL_LENGTH
)

measured_y = (
    np.mean(shifts_y) * focal_sample_pitch
    / LENSLET_FOCAL_LENGTH
)

# 8. Print results
print("\nKNOWN-TILT CALIBRATION TEST")
print("--------------------------------")
print("Valid lenslets:", len(shifts_x))

print("\nX Direction:")
print("Known slope:", KNOWN_SLOPE_X, "rad")
print("Measured slope:", measured_x, "rad")
print("X calibration gain:", measured_x / KNOWN_SLOPE_X)

print("\nY Direction:")
print("Known slope:", KNOWN_SLOPE_Y, "rad")
print("Measured slope:", measured_y, "rad")
print("Y calibration gain:", measured_y / KNOWN_SLOPE_Y)

print("\nMean centroid shift X:", np.mean(shifts_x), "pixels")
print("Mean centroid shift Y:", np.mean(shifts_y), "pixels")

print("\nFFT focal sampling:", focal_sample_pitch * 1e6, "um")

# 9. Save test images
os.makedirs(OUTPUT_DIR, exist_ok=True)

np.save(
    os.path.join(OUTPUT_DIR, "known_tilt_reference.npy"),
    reference_image
)

np.save(
    os.path.join(OUTPUT_DIR, "known_tilt_test.npy"),
    tilted_image
)

print("\nKnown-tilt test completed.")
print("Output:", OUTPUT_DIR)

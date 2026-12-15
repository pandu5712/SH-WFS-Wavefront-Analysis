
import numpy as np

GRID_SIZE = 10
TILE_SIZE = 64

reference = np.load(
    "outputs/shwfs/reference_coma_test.npy"
)

aberrated = np.load(
    "outputs/shwfs/vertical_coma_test.npy"
)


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

    return center_x + dx, center_y + dy

displacements = []

for row in range(GRID_SIZE):
    for col in range(GRID_SIZE):

        y0 = row * TILE_SIZE
        x0 = col * TILE_SIZE

        ref_tile = reference[
            y0:y0 + TILE_SIZE,
            x0:x0 + TILE_SIZE
        ]

        ab_tile = aberrated[
            y0:y0 + TILE_SIZE,
            x0:x0 + TILE_SIZE
        ]

        ref_center = calculate_centroid(ref_tile)
        ab_center = calculate_centroid(ab_tile)

        if ref_center is None or ab_center is None:
            continue

        dx = ab_center[0] - ref_center[0]
        dy = ab_center[1] - ref_center[1]

        displacement = np.hypot(dx, dy)

        displacements.append((row, col, dx, dy, displacement))


if displacements:
    values = np.array([item[4] for item in displacements])

    print("\n--- COMA DISPLACEMENT RESULTS ---")
    print("Valid lenslets:", len(values))
    print("Mean displacement:", np.mean(values), "pixels")
    print("Maximum displacement:", np.max(values), "pixels")
    print("Minimum displacement:", np.min(values), "pixels")
    print("Non-zero displacements:", np.count_nonzero(values > 1e-6))

    print("\nIndividual spot shifts:")
    for row, col, dx, dy, distance in displacements:
        print(
            f"Lenslet ({row},{col}): "
            f"dx={dx:.4f}, dy={dy:.4f}, "
            f"distance={distance:.4f}"
        )
else:
    print("No valid lenslets found.")

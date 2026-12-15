
import numpy as np

reference = np.load("outputs/shwfs/reference_spots.npy")
aberrated = np.load("outputs/shwfs/aberrated_frame_001.npy")

lenslet_count = 8
tile_size = 64


def find_centroid(image):
    total = image.sum()

    if total <= 0:
        return None

    y, x = np.indices(image.shape)

    cx = np.sum(x * image) / total
    cy = np.sum(y * image) / total

    return cx, cy


shifts = []

for row in range(lenslet_count):
    for col in range(lenslet_count):

        y0 = row * tile_size
        x0 = col * tile_size

        ref_tile = reference[
            y0:y0 + tile_size,
            x0:x0 + tile_size
        ]

        aberrated_tile = aberrated[
            y0:y0 + tile_size,
            x0:x0 + tile_size
        ]

        ref_center = find_centroid(ref_tile)
        aberrated_center = find_centroid(aberrated_tile)

        if ref_center is None or aberrated_center is None:
            continue

        dx = aberrated_center[0] - ref_center[0]
        dy = aberrated_center[1] - ref_center[1]

        shifts.append(np.hypot(dx, dy))


if shifts:
    print("Valid lenslets:", len(shifts))
    print("Mean displacement:", np.mean(shifts), "pixels")
    print("Maximum displacement:", np.max(shifts), "pixels")
    print("Minimum displacement:", np.min(shifts), "pixels")
else:
    print("No valid spots detected.")


import os
import csv
import numpy as np
import matplotlib.pyplot as plt

GRID_SIZE = 10
TILE_SIZE = 64
DISPLAY_GAIN = 8

OUTPUT_DIR = "outputs/shwfs"

reference = np.load(
    f"{OUTPUT_DIR}/reference_coma_test.npy"
)

aberrated = np.load(
    f"{OUTPUT_DIR}/vertical_coma_test.npy"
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

results = []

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

        magnitude = np.hypot(dx, dy)

        results.append({
            "row": row,
            "col": col,
            "reference_x": ref_center[0],
            "reference_y": ref_center[1],
            "aberrated_x": ab_center[0],
            "aberrated_y": ab_center[1],
            "dx_pixels": dx,
            "dy_pixels": dy,
            "magnitude_pixels": magnitude
        })


if not results:
    raise RuntimeError("No valid lenslets detected.")


# Save numerical results
os.makedirs(OUTPUT_DIR, exist_ok=True)

csv_path = os.path.join(
    OUTPUT_DIR, "coma_displacement_vectors.csv"
)

with open(csv_path, "w", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=list(results[0].keys())
    )
    writer.writeheader()
    writer.writerows(results)


# Prepare vector plot
x = np.array([r["col"] for r in results])
y = np.array([r["row"] for r in results])

u = np.array([r["dx_pixels"] for r in results])
v = np.array([r["dy_pixels"] for r in results])

magnitude = np.hypot(u, v)

# Convert detector-pixel shifts to lenslet-grid units.
# Amplify arrows for visualization only.
u_plot = (u / TILE_SIZE) * DISPLAY_GAIN
v_plot = (v / TILE_SIZE) * DISPLAY_GAIN

fig, ax = plt.subplots(figsize=(9, 8))

ax.quiver(
    x, y,
    u_plot, v_plot,
    magnitude,
    cmap="turbo",
    angles="xy",
    scale_units="xy",
    scale=1,
    pivot="middle"
)

ax.set_xlim(-0.5, GRID_SIZE - 0.5)
ax.set_ylim(GRID_SIZE - 0.5, -0.5)

ax.set_xticks(range(GRID_SIZE))
ax.set_yticks(range(GRID_SIZE))

ax.set_xlabel("Lenslet Column")
ax.set_ylabel("Lenslet Row")
ax.set_title("Vertical Coma - Spot Displacement Vector Map")

ax.grid(alpha=0.25)

colorbar = plt.colorbar(
    ax.collections[0],
    ax=ax
)
colorbar.set_label("Displacement (pixels)")

plt.tight_layout()

plot_path = os.path.join(
    OUTPUT_DIR, "coma_displacement_vectors.png"
)

plt.savefig(plot_path, dpi=200)
plt.show()


print("Vector map generated successfully.")
print("Valid lenslets:", len(results))
print("Mean displacement:", np.mean(magnitude), "pixels")
print("CSV saved:", csv_path)
print("Vector map saved:", plot_path)
print("Display amplification:", DISPLAY_GAIN, "x")

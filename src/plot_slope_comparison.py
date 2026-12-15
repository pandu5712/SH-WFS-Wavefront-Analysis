
import csv
import os
import numpy as np
import matplotlib.pyplot as plt

INPUT_FILE = "outputs/shwfs/slope_consistency_results.csv"
OUTPUT_FILE = "outputs/shwfs/slope_comparison.png"

# Read CSV without pandas
tx, mx = [], []
ty, my = [], []

with open(INPUT_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        tx.append(float(row["theoretical_x"]) * 1e6)
        mx.append(float(row["measured_x"]) * 1e6)

        ty.append(float(row["theoretical_y"]) * 1e6)
        my.append(float(row["measured_y"]) * 1e6)

tx = np.array(tx)
mx = np.array(mx)
ty = np.array(ty)
my = np.array(my)


def plot_comparison(ax, theoretical, measured, title):

    ax.scatter(
        theoretical,
        measured,
        alpha=0.75,
        label="Measured slopes"
    )

    minimum = min(theoretical.min(), measured.min())
    maximum = max(theoretical.max(), measured.max())

    ideal = np.linspace(minimum, maximum, 100)

    ax.plot(
        ideal, ideal,
        linestyle="--",
        label="Ideal agreement"
    )

    gain, intercept = np.polyfit(
        theoretical, measured, 1
    )

    fitted = gain * ideal + intercept

    ax.plot(
        ideal, fitted,
        label=f"Best fit: gain={gain:.3f}"
    )

    correlation = np.corrcoef(
        theoretical, measured
    )[0, 1]

    ax.set_title(
        f"{title}\nCorrelation = {correlation:.4f}"
    )

    ax.set_xlabel("Theoretical slope (µrad)")
    ax.set_ylabel("Measured slope (µrad)")
    ax.legend()
    ax.grid(alpha=0.3)


fig, axes = plt.subplots(1, 2, figsize=(14, 6))

plot_comparison(axes[0], tx, mx, "X Slope Comparison")
plot_comparison(axes[1], ty, my, "Y Slope Comparison")

plt.tight_layout()

os.makedirs("outputs/shwfs", exist_ok=True)

plt.savefig(OUTPUT_FILE, dpi=300)
plt.show()

print("Slope comparison plots generated.")
print("Valid lenslets:", len(tx))
print("Output:", OUTPUT_FILE)

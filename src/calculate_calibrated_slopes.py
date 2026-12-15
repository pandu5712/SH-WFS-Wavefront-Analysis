
import csv
import os

from check_optical_sampling import (
    focal_sample_pitch
)

from sensor_config import LENSLET_FOCAL_LENGTH

INPUT_FILE = "outputs/shwfs/coma_displacement_vectors.csv"
OUTPUT_FILE = "outputs/shwfs/calibrated_slopes.csv"

os.makedirs("outputs/shwfs", exist_ok=True)

results = []

with open(INPUT_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        dx_fft = float(row["dx_pixels"])
        dy_fft = float(row["dy_pixels"])

        # Convert FFT pixels into physical focal-plane displacement
        dx_m = dx_fft * focal_sample_pitch
        dy_m = dy_fft * focal_sample_pitch

        # Convert physical displacement into wavefront slopes
        slope_x = dx_m / LENSLET_FOCAL_LENGTH
        slope_y = dy_m / LENSLET_FOCAL_LENGTH

        results.append({
            "row": row["row"],
            "col": row["col"],
            "dx_fft_pixels": dx_fft,
            "dy_fft_pixels": dy_fft,
            "dx_micrometers": dx_m * 1e6,
            "dy_micrometers": dy_m * 1e6,
            "slope_x_rad": slope_x,
            "slope_y_rad": slope_y
        })

with open(OUTPUT_FILE, "w", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )
    writer.writeheader()
    writer.writerows(results)

print("Calibrated slope calculation completed.")
print("Valid lenslets:", len(results))
print("Mean X slope:", sum(r["slope_x_rad"] for r in results) / len(results))
print("Mean Y slope:", sum(r["slope_y_rad"] for r in results) / len(results))
print("Output:", OUTPUT_FILE)

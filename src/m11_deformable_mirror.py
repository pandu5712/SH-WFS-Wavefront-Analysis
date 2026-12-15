
# ============================================================
# Module 11 : Deformable Mirror Correction
# ============================================================

import numpy as np
import cv2
import os


def apply_deformable_mirror(
        wavefront,
        actuator_map,
        output_folder="outputs"):

    print("\n========== MODULE 11 ==========\n")

    if wavefront is None or actuator_map is None:
        raise ValueError("Wavefront or actuator map missing.")

    wavefront = np.asarray(wavefront, dtype=np.float64)
    actuator_map = np.asarray(actuator_map, dtype=np.float64)

    if wavefront.ndim != 2 or actuator_map.ndim != 2:
        raise ValueError("Inputs must be 2D arrays.")

    if not np.all(np.isfinite(wavefront)):
        raise ValueError("Invalid wavefront values.")

    if not np.all(np.isfinite(actuator_map)):
        raise ValueError("Invalid actuator values.")

    os.makedirs(output_folder, exist_ok=True)

    # Remove global piston
    wavefront = wavefront - np.mean(wavefront)

    # Interpolate actuator commands over wavefront grid
    actuator_surface = cv2.resize(
        actuator_map,
        (wavefront.shape[1], wavefront.shape[0]),
        interpolation=cv2.INTER_CUBIC
    )

    # Simplified ideal correction:
    # Assumes actuator surface directly matches OPD.
    corrected_wavefront = wavefront - actuator_surface

    # Remove residual piston for fair RMS comparison
    corrected_zero_mean = (
        corrected_wavefront - np.mean(corrected_wavefront)
    )

    before_rms = float(np.sqrt(np.mean(wavefront ** 2)))
    after_rms = float(np.sqrt(np.mean(corrected_zero_mean ** 2)))

    improvement = (
        (before_rms - after_rms) / before_rms * 100
        if before_rms > 0 else 0.0
    )

    # Visualization only
    normalized = cv2.normalize(
        corrected_zero_mean.astype(np.float32),
        None,
        0,
        255,
        cv2.NORM_MINMAX
    ).astype(np.uint8)

    corrected_image = cv2.applyColorMap(
        normalized,
        cv2.COLORMAP_JET
    )

    output_path = os.path.join(
        output_folder,
        "corrected_wavefront.png"
    )

    if not cv2.imwrite(output_path, corrected_image):
        raise IOError("Unable to save corrected wavefront.")

    print("Wavefront Size :", wavefront.shape)
    print("Actuator Grid :", actuator_map.shape)
    print("Before Correction RMS :", before_rms, "m")
    print("After Correction RMS  :", after_rms, "m")
    print("RMS Improvement :", improvement, "%")
    print("Corrected Image :", output_path)

    return corrected_zero_mean, output_path


if __name__ == "__main__":

    test_wavefront = np.random.default_rng(42).normal(
        0, 1e-7, (128, 128)
    )

    test_actuator_map = np.zeros((10, 10))

    corrected, output = apply_deformable_mirror(
        test_wavefront,
        test_actuator_map
    )

    print("Test Completed :", corrected.shape)
    print("Saved :", output)

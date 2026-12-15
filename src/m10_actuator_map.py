
# ============================================================
# Module 10 : Actuator Map Generation
# ============================================================

import numpy as np
import cv2
import os


def generate_actuator_map(
        wavefront,
        num_actuators=10,
        output_folder="outputs"):

    print("\n========== MODULE 10 ==========\n")

    if wavefront is None:
        raise ValueError("Wavefront not found.")

    wavefront = np.asarray(wavefront, dtype=np.float64)

    if wavefront.ndim != 2 or not np.all(np.isfinite(wavefront)):
        raise ValueError("Invalid wavefront data.")

    if num_actuators <= 0:
        raise ValueError("Invalid actuator count.")

    rows, cols = wavefront.shape

    if num_actuators > min(rows, cols):
        raise ValueError("Too many actuators for wavefront size.")

    # Remove global piston
    wavefront_zero_mean = wavefront - np.mean(wavefront)

    # Generate actuator commands in OPD units
    actuator_map = np.zeros(
        (num_actuators, num_actuators),
        dtype=np.float64
    )

    row_edges = np.linspace(
        0, rows, num_actuators + 1, dtype=int
    )

    col_edges = np.linspace(
        0, cols, num_actuators + 1, dtype=int
    )

    for i in range(num_actuators):
        for j in range(num_actuators):

            block = wavefront_zero_mean[
                row_edges[i]:row_edges[i + 1],
                col_edges[j]:col_edges[j + 1]
            ]

            actuator_map[i, j] = np.mean(block)

    print("Wavefront Size :", wavefront.shape)
    print("Actuator Grid :", actuator_map.shape)
    print("Actuator Units : OPD metres")
    print("Piston Removed : Yes")

    # Visualization only
    actuator_normalized = cv2.normalize(
        actuator_map,
        None,
        0,
        255,
        cv2.NORM_MINMAX
    ).astype(np.uint8)

    actuator_image = cv2.applyColorMap(
        actuator_normalized,
        cv2.COLORMAP_JET
    )

    os.makedirs(output_folder, exist_ok=True)

    output_path = os.path.join(
        output_folder,
        "actuator_map.png"
    )

    if not cv2.imwrite(output_path, actuator_image):
        raise IOError("Unable to save actuator map.")

    print("Actuator Map Generated")
    print("Command RMS :", float(np.sqrt(np.mean(actuator_map ** 2))), "m")
    print("Saved Image :", output_path)

    return actuator_map, output_path

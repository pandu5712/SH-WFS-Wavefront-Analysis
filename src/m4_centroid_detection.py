# ============================================================
# Module 4 : SH-WFS Spot Centroid Detection
# Detect ALL Bright Spots
# ============================================================

import cv2
import numpy as np
import os
import glob


def detect_centroids(
    image_path,
    output_folder="outputs",
    min_area=5,
    max_area=5000,
    blur_size=5,
    threshold_value=180
):
    """
    Detect all spot centroids from a SH-WFS image.

    Parameters
    ----------
    image_path : str
        Input SH-WFS image.

    output_folder : str
        Folder to save output image.

    min_area : int
        Minimum contour area.

    max_area : int
        Maximum contour area.

    blur_size : int
        Gaussian blur kernel size.

    threshold_value : int
        Binary threshold.

    Returns
    -------
    centroids : list
        [(x1,y1), (x2,y2), ...]

    output_path : str
        Saved centroid image.
    """

    # ----------------------------------------------------
    # Create Output Folder
    # ----------------------------------------------------

    os.makedirs(output_folder, exist_ok=True)

    # ----------------------------------------------------
    # Read Image
    # ----------------------------------------------------

    image = cv2.imread(image_path)

    if image is None:
        raise FileNotFoundError(
            f"Image not found : {image_path}"
        )

    output = image.copy()

    # ----------------------------------------------------
    # Convert to Gray
    # ----------------------------------------------------

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # ----------------------------------------------------
    # Gaussian Blur
    # ----------------------------------------------------

    blurred = cv2.GaussianBlur(
        gray,
        (blur_size, blur_size),
        0
    )

    # ----------------------------------------------------
    # Threshold
    # ----------------------------------------------------

    _, binary = cv2.threshold(
        blurred,
        threshold_value,
        255,
        cv2.THRESH_BINARY
    )

    # ----------------------------------------------------
    # Morphological Opening
    # Remove Noise
    # ----------------------------------------------------

    kernel = np.ones((3,3), np.uint8)

    opened = cv2.morphologyEx(
        binary,
        cv2.MORPH_OPEN,
        kernel
    )

    # ----------------------------------------------------
    # Morphological Closing
    # Fill Small Holes
    # ----------------------------------------------------

    cleaned = cv2.morphologyEx(
        opened,
        cv2.MORPH_CLOSE,
        kernel
    )

    # ----------------------------------------------------
    # Find Contours
    # ----------------------------------------------------

    contours, _ = cv2.findContours(
        cleaned,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    # ----------------------------------------------------
    # Storage
    # ----------------------------------------------------

    centroids = []

    spot_number = 1

    print("\n========== MODULE 4 ==========")
    print("Total Contours Found :", len(contours))

    # Continue in Part 2...
    
        # ----------------------------------------------------
    # Process Every Contour
    # ----------------------------------------------------

    for contour in contours:

        # Calculate contour area
        area = cv2.contourArea(contour)

        # Ignore very small or very large objects
        if area < min_area or area > max_area:
            continue

                # Calculate intensity-weighted centroid
        x, y, w, h = cv2.boundingRect(contour)

        roi = gray[y:y+h, x:x+w]

        mask = np.zeros(roi.shape, dtype=np.uint8)

        shifted_contour = contour - np.array([[[x, y]]])

        cv2.drawContours(
            mask,
            [shifted_contour],
            -1,
            255,
            -1
        )

        weights = roi.astype(np.float64) * (mask > 0)

        total = np.sum(weights)

        if total <= 0:
            continue

        yy, xx = np.indices(weights.shape)

        cx = np.sum(xx * weights) / total + x
        cy = np.sum(yy * weights) / total + y

        cx = float(cx)
        cy = float(cy)

        centroids.append((cx, cy))

        # Draw contour
        cv2.drawContours(
            output,
            [contour],
            -1,
            (255, 0, 0),
            1
        )

        # Draw centroid
        # Draw centroid
        cv2.circle(
    output,
    (int(round(cx)), int(round(cy))),
    4,
    (0, 0, 255),
    -1
)

        # Draw centroid coordinates
        cv2.putText(
            output,
            f"({cx},{cy})",
            (int(round(cx)) + 6, int(round(cy)) - 6),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.35,
            (0, 255, 255),
            1
        )

        # Draw spot number
        cv2.putText(
            output,
            str(spot_number),
            (int(round(cx)) - 8, int(round(cy)) - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 255, 0),
            1
        )

        print(
            f"Spot {spot_number:03d} : "
            f"X = {cx}   "
            f"Y = {cy}"
        )

        spot_number += 1

    print("\nDetected Spots :", len(centroids))

    # Continue in Part 3...
    
        # ----------------------------------------------------
    # Sort Centroids
    # Top-to-Bottom, Left-to-Right
    # ----------------------------------------------------

        # ----------------------------------------------------
    # Sort Centroids: Top-to-Bottom, Left-to-Right
    # ----------------------------------------------------

    centroids = sorted(
        centroids,
        key=lambda p: (p[1], p[0])
    )

    # Group into rows and sort each row left-to-right
    row_sorted = []

    for i in range(0, len(centroids), 10):
        row = centroids[i:i + 10]
        row.sort(key=lambda p: p[0])
        row_sorted.extend(row)

    centroids = row_sorted

    # ----------------------------------------------------
    # Save Output Image
    # ----------------------------------------------------

    output_path = os.path.join(
        output_folder,
        "centroid_detection.png"
    )
    
    cv2.imwrite(
        output_path,
        output
    )

    print("--------------------------------------")
    print("Centroid Detection Completed")
    print("Detected Spots :", len(centroids))
    print("Saved Output :", output_path)
    print("--------------------------------------")

    # ----------------------------------------------------
    # Return Results
    # ----------------------------------------------------

    return centroids, output_path


# ============================================================
# Test Module
# ============================================================

if __name__ == "__main__":

    reference_path = "data/spot_images/sample_reference.png"
    current_path = "data/spot_images/sample_current.png"

    reference_centroids, _ = detect_centroids(
        reference_path,
        output_folder="outputs/reference"
    )

    current_centroids, _ = detect_centroids(
        current_path,
        output_folder="outputs/current"
    )

    from m5_spot_shift import calculate_shift

    shifts = calculate_shift(
        reference_centroids,
        current_centroids,
        max_shift=20
    )

    print("\nFINAL MODULE 4 + MODULE 5 RESULTS")
    print("Reference:", len(reference_centroids))
    print("Current:", len(current_centroids))
    print("Matched shifts:", len(shifts))
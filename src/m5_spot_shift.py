
# ============================================================
# Module 5 : SH-WFS Spot Matching and Shift Calculation
# Spatial One-to-One Assignment with Grid Mapping
# ============================================================

import math


def _greedy_assignment(reference_centroids, current_centroids):

    candidates = []

    for ref_idx, (rx, ry) in enumerate(reference_centroids):
        for cur_idx, (cx, cy) in enumerate(current_centroids):

            distance = math.hypot(cx - rx, cy - ry)
            candidates.append((distance, ref_idx, cur_idx))

    candidates.sort(key=lambda item: item[0])

    assigned_ref = set()
    assigned_cur = set()
    matches = []

    for distance, ref_idx, cur_idx in candidates:

        if ref_idx in assigned_ref or cur_idx in assigned_cur:
            continue

        matches.append((ref_idx, cur_idx))
        assigned_ref.add(ref_idx)
        assigned_cur.add(cur_idx)

    return matches


def calculate_shift(
    reference_centroids,
    current_centroids,
    max_shift=None,
    grid_rows=10,
    grid_cols=10
):

    print("\n========== MODULE 5 ==========")

    if not reference_centroids:
        raise ValueError("Reference centroids not found.")

    if not current_centroids:
        raise ValueError("Current centroids not found.")

    if grid_rows <= 0 or grid_cols <= 0:
        raise ValueError("Grid dimensions must be positive.")

    if len(reference_centroids) != grid_rows * grid_cols:
        raise ValueError(
            f"Expected {grid_rows * grid_cols} reference spots, "
            f"received {len(reference_centroids)}."
        )

    if max_shift is not None and max_shift <= 0:
        raise ValueError("max_shift must be positive or None.")

    reference = [
        (float(x), float(y))
        for x, y in reference_centroids
    ]

    current = [
        (float(x), float(y))
        for x, y in current_centroids
    ]

    print("Reference Spots :", len(reference))
    print("Current Spots   :", len(current))
    print("Reference Grid  :", grid_rows, "x", grid_cols)

    # --------------------------------------------------------
    # One-to-One Matching
    # --------------------------------------------------------

    try:
        from scipy.optimize import linear_sum_assignment
        import numpy as np

        cost_matrix = np.zeros(
            (len(reference), len(current)),
            dtype=float
        )

        for i, (rx, ry) in enumerate(reference):
            for j, (cx, cy) in enumerate(current):
                cost_matrix[i, j] = math.hypot(
                    cx - rx,
                    cy - ry
                )

        ref_indices, cur_indices = linear_sum_assignment(
            cost_matrix
        )

        matches = list(zip(ref_indices, cur_indices))

        print("Matching Method : Hungarian Algorithm")

    except ImportError:

        matches = _greedy_assignment(reference, current)

        print("Matching Method : Greedy Assignment")

    # --------------------------------------------------------
    # Calculate Shifts and Preserve Grid Positions
    # --------------------------------------------------------

    shifts = []

    matched_ref = set()
    matched_cur = set()

    for ref_idx, cur_idx in sorted(matches):

        ref_x, ref_y = reference[ref_idx]
        cur_x, cur_y = current[cur_idx]

        dx = cur_x - ref_x
        dy = cur_y - ref_y

        distance = math.hypot(dx, dy)

        if max_shift is not None and distance > max_shift:
            continue

        row = ref_idx // grid_cols
        col = ref_idx % grid_cols

        shifts.append({
            "spot": ref_idx + 1,
            "row": row,
            "col": col,
            "reference": (ref_x, ref_y),
            "current": (cur_x, cur_y),
            "dx": round(dx, 4),
            "dy": round(dy, 4),
            "distance": round(distance, 3)
        })

        matched_ref.add(ref_idx)
        matched_cur.add(cur_idx)

    # --------------------------------------------------------
    # Unmatched Spots
    # --------------------------------------------------------

    unmatched_reference = [
        i for i in range(len(reference))
        if i not in matched_ref
    ]

    unmatched_current = [
        i for i in range(len(current))
        if i not in matched_cur
    ]

    # --------------------------------------------------------
    # Display Results
    # --------------------------------------------------------

    print("\n---------- MATCHED SPOTS ----------")

    for shift in shifts:
        print(
            f"Spot {shift['spot']:03d}"
            f" | Row={shift['row']}"
            f" | Col={shift['col']}"
            f" | dx={shift['dx']}"
            f" | dy={shift['dy']}"
            f" | Distance={shift['distance']} px"
        )

    print("\nMatched Spots :", len(shifts))
    print("Unmatched Reference :", len(unmatched_reference))
    print("Unmatched Current   :", len(unmatched_current))

    print("\nModule 5 Completed")
    print("----------------------------------")

    return shifts


# ============================================================
# TEST MODULE
# ============================================================

if __name__ == "__main__":

    reference_centroids = [
        (20, 20), (45, 20), (70, 20), (95, 20)
    ]

    current_centroids = [
        (22, 21), (47, 20), (69, 19), (96, 23)
    ]

    # Small 2x2 test grid
    # The reference list must contain grid_rows * grid_cols spots.
    # Use 2x2 for this standalone example.

    # For the actual project, use 10x10.
    reference_centroids = [
        (20, 20), (45, 20),
        (20, 45), (45, 45)
    ]

    current_centroids = [
        (22, 21), (47, 20),
        (21, 46), (46, 48)
    ]

    shifts = calculate_shift(
        reference_centroids,
        current_centroids,
        grid_rows=2,
        grid_cols=2
    )

    print("\nReturned Data:")
    for shift in shifts:
        print(shift)

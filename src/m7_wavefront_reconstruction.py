
# ============================================================
# Module 7 : Wavefront Reconstruction
# Least-Squares Gradient Integration
# Grid-Aware Reconstruction
# ============================================================

import numpy as np
import cv2
import os


def reconstruct_wavefront(
    slopes,
    grid_rows=10,
    grid_cols=10,
    grid_size=128,
    output_folder="outputs",
    pitch_x=300e-6,
    pitch_y=300e-6
):

    print("\n========== MODULE 7 ==========\n")

    if not slopes:
        raise ValueError("No slopes received.")

    if grid_rows <= 0 or grid_cols <= 0:
        raise ValueError("Invalid grid dimensions.")

    if pitch_x <= 0 or pitch_y <= 0:
        raise ValueError("Lenslet pitch must be positive.")

    if grid_size <= 0:
        raise ValueError("Grid size must be positive.")

    # --------------------------------------------------------
    # Validate and organize slopes by grid coordinates
    # --------------------------------------------------------

    slope_map = {}

    for item in slopes:

        if not all(k in item for k in ("row", "col", "sx", "sy")):
            raise ValueError(
                "Each slope must contain row, col, sx and sy."
            )

        row = int(item["row"])
        col = int(item["col"])

        sx = float(item["sx"])
        sy = float(item["sy"])

        if not (0 <= row < grid_rows and 0 <= col < grid_cols):
            raise ValueError("Invalid lenslet grid position.")

        if not np.isfinite(sx) or not np.isfinite(sy):
            raise ValueError("Non-finite slope detected.")

        if (row, col) in slope_map:
            raise ValueError("Duplicate lenslet grid position.")

        slope_map[(row, col)] = (sx, sy)

    print("Received Slopes :", len(slopes))
    print("Grid Dimensions :", grid_rows, "x", grid_cols)

    
    # --------------------------------------------------------
    # Build least-squares equations using VALID lenslets only
    # --------------------------------------------------------

    positions = list(slope_map.keys())

    node_ids = {
        position: index
        for index, position in enumerate(positions)
    }

    number_of_nodes = len(positions)

    equations = []
    measurements = []

    for row, col in positions:

        sx, sy = slope_map[(row, col)]

        # Horizontal neighbour
        right = (row, col + 1)

        if right in slope_map:

            next_sx, _ = slope_map[right]

            equation = np.zeros(number_of_nodes)
            equation[node_ids[(row, col)]] = -1.0
            equation[node_ids[right]] = 1.0

            equations.append(equation)
            measurements.append(
                0.5 * (sx + next_sx) * pitch_x
            )

        # Vertical neighbour
        below = (row + 1, col)

        if below in slope_map:

            _, next_sy = slope_map[below]

            equation = np.zeros(number_of_nodes)
            equation[node_ids[(row, col)]] = -1.0
            equation[node_ids[below]] = 1.0

            equations.append(equation)
            measurements.append(
                0.5 * (sy + next_sy) * pitch_y
            )

    # --------------------------------------------------------
    # Identify connected components
    # --------------------------------------------------------

    adjacency = {
        position: set()
        for position in positions
    }

    for row, col in positions:

        for neighbour in (
            (row, col + 1),
            (row + 1, col)
        ):

            if neighbour in slope_map:
                adjacency[(row, col)].add(neighbour)
                adjacency[neighbour].add((row, col))

    components = []
    visited = set()

    for position in positions:

        if position in visited:
            continue

        stack = [position]
        visited.add(position)
        component = []

        while stack:

            current = stack.pop()
            component.append(current)

            for neighbour in adjacency[current]:

                if neighbour not in visited:
                    visited.add(neighbour)
                    stack.append(neighbour)

        components.append(component)

    # Fix one piston reference per component
    for component in components:

        equation = np.zeros(number_of_nodes)
        equation[node_ids[component[0]]] = 1.0

        equations.append(equation)
        measurements.append(0.0)

    A = np.asarray(equations, dtype=np.float64)
    b = np.asarray(measurements, dtype=np.float64)

    # --------------------------------------------------------
    # Solve least-squares system
    # --------------------------------------------------------

    solution, residuals, rank, singular_values = np.linalg.lstsq(
        A, b, rcond=None
    )

    if rank < number_of_nodes:
        raise ValueError(
            "Reconstruction system is rank deficient. "
            "Check grid connectivity."
        )

    # --------------------------------------------------------
    # Create reconstructed grid
    # --------------------------------------------------------

    wavefront_grid = np.full(
        (grid_rows, grid_cols),
        np.nan,
        dtype=np.float64
    )

    for position, index in node_ids.items():
        row, col = position
        wavefront_grid[row, col] = solution[index]

    # --------------------------------------------------------
    # Interpolate only for visualization
    # --------------------------------------------------------

    valid_mask = np.isfinite(wavefront_grid)

    if not np.all(valid_mask):
        # Fill missing pixels using nearest valid grid values.
        # This is for display only, not measured reconstruction.
        from scipy.ndimage import distance_transform_edt

        indices = distance_transform_edt(
            ~valid_mask,
            return_distances=False,
            return_indices=True
        )

        display_grid = wavefront_grid[tuple(indices)]

    else:
        display_grid = wavefront_grid.copy()

    wavefront = cv2.resize(
        display_grid.astype(np.float32),
        (grid_size, grid_size),
        interpolation=cv2.INTER_CUBIC
    )

    # --------------------------------------------------------
    # Save visualization
    # --------------------------------------------------------

    os.makedirs(output_folder, exist_ok=True)

    minimum = float(np.min(wavefront))
    maximum = float(np.max(wavefront))

    if maximum > minimum:
        normalized = (
            (wavefront - minimum) /
            (maximum - minimum) * 255
        )
    else:
        normalized = np.zeros_like(wavefront)

    normalized = np.clip(
        normalized, 0, 255
    ).astype(np.uint8)

    phase_map = cv2.applyColorMap(
        normalized,
        cv2.COLORMAP_JET
    )

    output_path = os.path.join(
        output_folder,
        "phase_map.png"
    )

    if not cv2.imwrite(output_path, phase_map):
        raise IOError("Unable to save phase map.")

    # --------------------------------------------------------
    # Results
    # --------------------------------------------------------

    print("--------------------------------")
    print("Wavefront Reconstruction Completed")
    print("Valid Lenslets :", len(slopes))
    print("Connected Components :", len(components))
    print("Matrix Rank :", rank)
    print("Grid Shape :", wavefront_grid.shape)
    print("Wavefront Shape :", wavefront.shape)
    print("Minimum OPD :", float(np.nanmin(wavefront_grid)), "m")
    print("Maximum OPD :", float(np.nanmax(wavefront_grid)), "m")
    print("Saved Image :", output_path)
    print("--------------------------------")

    return wavefront_grid, wavefront, output_path

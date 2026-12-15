
# ============================================================
# Module 8 : Zernike Coefficient Calculation
# Research-oriented Least-Squares Zernike Fitting
# ============================================================

import numpy as np
from math import factorial


def zernike_radial(n, m, r):
    """Calculate the radial component of a Zernike polynomial."""

    m = abs(m)

    if (n - m) % 2 != 0:
        return np.zeros_like(r, dtype=np.float64)

    radial = np.zeros_like(r, dtype=np.float64)

    for k in range((n - m) // 2 + 1):

        numerator = (-1) ** k * factorial(n - k)

        denominator = (
            factorial(k)
            * factorial((n + m) // 2 - k)
            * factorial((n - m) // 2 - k)
        )

        radial += (
            numerator / denominator
        ) * r ** (n - 2 * k)

    return radial


def generate_zernike_modes(num_modes):
    """
    Generate Zernike modes in increasing radial order.

    Convention:
    Negative m -> sine terms
    Positive m -> cosine terms
    """

    modes = []
    n = 0

    while len(modes) < num_modes:

        for m in range(-n, n + 1, 2):

            modes.append((n, m))

            if len(modes) == num_modes:
                break

        n += 1

    return modes


def compute_zernike_coefficients(wavefront, num_modes=15):

    print("\n========== MODULE 8 ==========\n")

    if wavefront is None:
        raise ValueError("Wavefront not found.")

    wavefront = np.asarray(wavefront, dtype=np.float64)

    if wavefront.ndim != 2:
        raise ValueError("Wavefront must be a 2D array.")

    if not np.all(np.isfinite(wavefront)):
        raise ValueError("Wavefront contains NaN or infinite values.")

    if not isinstance(num_modes, int) or num_modes < 1:
        raise ValueError("num_modes must be a positive integer.")

    height, width = wavefront.shape

    print("Wavefront Shape :", wavefront.shape)
    print("Wavefront Mean  :", round(float(np.mean(wavefront)), 6))
    print("Wavefront Std   :", round(float(np.std(wavefront)), 6))
    print("--------------------------------")

    # --------------------------------------------------------
    # 1. Create normalized coordinate system
    # --------------------------------------------------------

    y, x = np.indices((height, width), dtype=np.float64)

    x = (2.0 * x / (width - 1)) - 1.0
    y = (2.0 * y / (height - 1)) - 1.0

    r = np.sqrt(x ** 2 + y ** 2)
    theta = np.arctan2(y, x)

    # Circular aperture mask
    mask = r <= 1.0

    r_valid = r[mask]
    theta_valid = theta[mask]
    wavefront_valid = wavefront[mask]

    if wavefront_valid.size < num_modes:
        raise ValueError(
            "Not enough valid aperture pixels for requested modes."
        )

    # --------------------------------------------------------
    # 2. Generate Zernike basis
    # --------------------------------------------------------

    modes = generate_zernike_modes(num_modes)

    basis = []

    for n, m in modes:

        radial = zernike_radial(n, m, r_valid)

        if m < 0:
            angular = np.sin(abs(m) * theta_valid)

        elif m > 0:
            angular = np.cos(m * theta_valid)

        else:
            angular = np.ones_like(theta_valid)

        # Orthonormal normalization over unit disk
        if m == 0:
            normalization = np.sqrt(n + 1)

        else:
            normalization = np.sqrt(2 * (n + 1))

        zernike = normalization * radial * angular

        basis.append(zernike)

    basis_matrix = np.column_stack(basis)

    # --------------------------------------------------------
    # 3. Least-Squares coefficient fitting
    # --------------------------------------------------------

    coefficients_array, residuals, rank, singular_values = (
        np.linalg.lstsq(
            basis_matrix,
            wavefront_valid,
            rcond=None
        )
    )

    if rank < num_modes:
        raise ValueError(
            "Zernike basis is rank deficient. "
            "Reduce num_modes or check the aperture."
        )

    # --------------------------------------------------------
    # 4. Store coefficients
    # --------------------------------------------------------

    coefficients = {}

    print("Calculated Zernike Coefficients\n")

    for index, value in enumerate(coefficients_array, start=1):

        coefficients[f"Z{index}"] = float(value)

        print(f"Z{index:02d} : {value:.8f}")

    print("--------------------------------")
    print("Total Modes :", len(coefficients))
    print("Matrix Rank :", rank)
    print("Zernike Calculation Completed")
    print("--------------------------------")

    return coefficients


# ============================================================
# Standalone Module Test
# ============================================================

if __name__ == "__main__":

    # Create a synthetic wavefront with known components
    size = 128

    y, x = np.indices((size, size), dtype=np.float64)

    x = (2.0 * x / (size - 1)) - 1.0
    y = (2.0 * y / (size - 1)) - 1.0

    r = np.sqrt(x ** 2 + y ** 2)

    wavefront = (
        0.5
        + 0.2 * x
        - 0.1 * y
        + 0.05 * (2 * r ** 2 - 1)
    )

    wavefront[r > 1] = 0.0

    coefficients = compute_zernike_coefficients(
        wavefront,
        num_modes=15
    )

    print("\n========== MODULE 8 OUTPUT ==========\n")

    for mode, value in coefficients.items():
        print(f"{mode} : {value:.8f}")

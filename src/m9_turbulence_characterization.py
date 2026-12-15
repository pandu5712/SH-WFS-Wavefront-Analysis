
# ============================================================
# Module 9 : Turbulence Characterization
# ============================================================

import numpy as np


def characterize_turbulence(
        wavefront,
        wavelength=500e-9,
        wind_speed=None):

    print("\n========== MODULE 9 ==========\n")

    if wavefront is None:
        raise ValueError("Wavefront not found.")

    wavefront = np.asarray(wavefront, dtype=np.float64)

    if wavefront.ndim != 2:
        raise ValueError("Wavefront must be a 2D array.")

    if not np.all(np.isfinite(wavefront)):
        raise ValueError("Invalid wavefront values.")

    if wavelength <= 0:
        raise ValueError("Wavelength must be positive.")

    # Remove global piston
    opd = wavefront - np.mean(wavefront)

    # OPD statistics
    opd_rms = float(np.sqrt(np.mean(opd ** 2)))
    opd_variance = float(np.var(opd))

    # Convert OPD into phase in radians
    phase = (2.0 * np.pi / wavelength) * opd

    phase_rms = float(np.sqrt(np.mean(phase ** 2)))
    phase_variance = float(np.var(phase))

    # Fried parameter cannot be estimated reliably
    # without calibrated spatial structure-function analysis.
    r0 = None

    # Coherence time requires wind velocity and r0.
    tau0 = None

    if wind_speed is not None:

        if wind_speed <= 0:
            raise ValueError("Wind speed must be positive.")

        print("Wind Speed :", wind_speed, "m/s")

    turbulence_strength = phase_variance

    print("--------------------------------")
    print("OPD RMS :", opd_rms, "m")
    print("OPD Variance :", opd_variance, "m^2")
    print("Phase RMS :", phase_rms, "rad")
    print("Phase Variance :", phase_variance, "rad^2")
    print("--------------------------------")

    print("Fried Parameter (r0) : Not estimated")
    print("Coherence Time (tau0) : Not estimated")
    print("Reason : Additional calibrated measurements required.")

    print("Turbulence Strength (phase variance) :",
          turbulence_strength, "rad^2")

    print("--------------------------------")
    print("Turbulence Characterization Completed")
    print("--------------------------------")

    return {
        "r0": r0,
        "tau0": tau0,
        "turbulence_strength": turbulence_strength,
        "opd_rms": opd_rms,
        "opd_variance": opd_variance,
        "phase_rms": phase_rms,
        "phase_variance": phase_variance
    }


if __name__ == "__main__":

    rng = np.random.default_rng(42)

    wavefront = rng.normal(
        0,
        100e-9,
        (128, 128)
    )

    results = characterize_turbulence(wavefront)

    print("\n========== MODULE 9 OUTPUT ==========")

    for key, value in results.items():
        print(key, ":", value)

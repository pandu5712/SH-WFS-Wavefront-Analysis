
"""
SH-WFS Sensor Configuration

These are illustrative simulation assumptions,
not measured hardware specifications.
"""

# Optical parameters
WAVELENGTH = 500e-9          # metres (500 nm)
LENSLET_PITCH = 300e-6       # metres (300 micrometres)
LENSLET_FOCAL_LENGTH = 10e-3 # metres (10 mm)

# Detector parameters
DETECTOR_PIXEL_PITCH = 5e-6  # metres (5 micrometres)

# Sensor geometry
LENSLET_ROWS = 10
LENSLET_COLS = 10
PUPIL_DIAMETER = 3e-3        # metres (3 mm)

# Simulation parameters
PUPIL_SIZE = 128
FFT_SIZE = 64


def validate_config():
    """Validate simulation configuration."""

    assert WAVELENGTH > 0
    assert LENSLET_PITCH > 0
    assert LENSLET_FOCAL_LENGTH > 0
    assert DETECTOR_PIXEL_PITCH > 0
    assert LENSLET_ROWS > 0
    assert LENSLET_COLS > 0
    assert PUPIL_DIAMETER > 0

    return True


if __name__ == "__main__":

    validate_config()

    print("SH-WFS Sensor Configuration")
    print("---------------------------")
    print("Wavelength:", WAVELENGTH, "m")
    print("Lenslet pitch:", LENSLET_PITCH, "m")
    print("Focal length:", LENSLET_FOCAL_LENGTH, "m")
    print("Detector pixel pitch:", DETECTOR_PIXEL_PITCH, "m")
    print("Lenslet grid:", LENSLET_ROWS, "x", LENSLET_COLS)
    print("Pupil diameter:", PUPIL_DIAMETER, "m")
    print("Configuration validation: PASSED")

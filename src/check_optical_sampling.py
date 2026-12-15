
from sensor_config import (
    WAVELENGTH,
    LENSLET_FOCAL_LENGTH,
    DETECTOR_PIXEL_PITCH,
    PUPIL_DIAMETER,
    PUPIL_SIZE,
    FFT_SIZE
)

# Pupil-plane sample spacing
pupil_sample_pitch = PUPIL_DIAMETER / (PUPIL_SIZE - 1)

# Focal-plane FFT sample spacing
focal_sample_pitch = (
    WAVELENGTH * LENSLET_FOCAL_LENGTH
    / (FFT_SIZE * pupil_sample_pitch)
)

# Detector sampling ratio
sampling_ratio = DETECTOR_PIXEL_PITCH / focal_sample_pitch

print("OPTICAL SAMPLING CALIBRATION")
print("----------------------------")
print(f"Pupil sampling: {pupil_sample_pitch * 1e6:.4f} um")
print(f"FFT focal sampling: {focal_sample_pitch * 1e6:.4f} um")
print(f"Detector pixel pitch: {DETECTOR_PIXEL_PITCH * 1e6:.4f} um")
print(f"Detector / FFT sampling ratio: {sampling_ratio:.4f}")

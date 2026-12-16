# SH-WFS Analysis System

A Python and Streamlit-based academic software prototype for Shack–Hartmann Wavefront Sensor (SH-WFS) image analysis, spot detection, wavefront reconstruction, Zernike coefficient calculation, turbulence characterization, actuator-map generation, and deformable-mirror correction simulation.

> **Research Prototype Notice:** This project demonstrates a computational SH-WFS processing pipeline. Some modules use simplified simulation and numerical methods. Outputs are not physically validated instrument measurements.

## Features

- Upload reference and current SH-WFS images.
- Detect multiple spot centroids.
- Calculate spot displacements using spot matching.
- Calculate wavefront slopes.
- Reconstruct the wavefront and generate phase-map visualizations.
- Calculate 15 Zernike coefficients.
- Calculate OPD and phase statistics.
- Display turbulence parameters when sufficient calibrated data is available.
- Generate a simulated actuator map.
- Demonstrate idealized deformable-mirror correction.
- View processing results through a Streamlit dashboard.

## Technology Stack

- Python 3.13.14 (tested environment)
- Streamlit
- NumPy
- SciPy
- OpenCV
- Matplotlib
- Pillow
- HCIPy (dataset-generation workflow; optional for running the existing image-analysis pipeline)

## Project Structure

```text
SHWFS/
├── app.py
├── main.py
├── requirements.txt
├── README.md
├── AUDIT_AND_VALIDATION.md
├── assets/
├── data/
│   └── spot_images/
├── dataset/
│   ├── 1.generate dataset.py
│   └── wavefront_dataset.npy
├── src/
│   ├── m2_read_frames.py
│   ├── m3_generate_spot_images.py
│   ├── m4_centroid_detection.py
│   ├── m5_spot_shift.py
│   ├── m6_slope_calculation.py
│   ├── m7_wavefront_reconstruction.py
│   ├── m8_zernike_coefficients.py
│   ├── m9_turbulence_characterization.py
│   ├── m10_actuator_map.py
│   └── m11_deformable_mirror.py
├── outputs/
└── uploads/
```

## Installation

Open a terminal in the project root and activate your Python virtual environment.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Dashboard

```bash
python -m streamlit run app.py
```

Upload a reference SH-WFS image and a current SH-WFS image, then select **Process Images**.

## Run the Complete Pipeline

```bash
python main.py
```

The main controller executes Modules 4–11 sequentially and generates the corresponding analysis outputs.

## Testing

The following tests have been performed in the Windows Python 3.13.14 environment:

- Python syntax compilation completed successfully.
- Streamlit dashboard execution tested with synthetic SH-WFS images.
- Modules 4–11 completed successfully in the command-line pipeline.
- 100 reference spots and 100 current spots detected.
- 100 spot shifts and 100 slopes generated.
- Wavefront reconstruction completed with a full-rank 10 × 10 system.
- 15 Zernike modes calculated.
- OPD RMS and phase statistics calculated.
- Actuator map and corrected-wavefront simulation generated.

These tests demonstrate software execution using synthetic images. They do not establish real-instrument accuracy or laboratory performance.

## Scientific Limitations

- Optical configuration values are illustrative and require actual instrument calibration.
- Synthetic FFT sampling and physical detector pixel sampling are distinct.
- Fried parameter (r₀) and coherence time (τ₀) require additional calibrated spatial and temporal measurements.
- The actuator map is a simplified zonal representation, not a calibrated deformable-mirror influence-function model.
- Deformable-mirror correction is an idealized simulation, not hardware control.
- Real SH-WFS sensor testing and experimental validation remain future work.

## Application Domains

Adaptive Optics, Wavefront Sensing, Optical Engineering, Image Processing, Computer Vision, and Scientific Computing.

## Project Screenshots

### SH-WFS Input and Processing
![Before Processing](assets/project_screenshots/before_processing.png)

![Processing Interface](assets/project_screenshots/before_process_button.png)

### Spot Centroid Detection
![Centroid Detection](assets/project_screenshots/centroid_detection.png)

### Wavefront Reconstruction
![Phase Map](assets/project_screenshots/phase_map.png)

### Dashboard Results
![Results Part 1](assets/project_screenshots/results_part1.png)

![Results Part 2](assets/project_screenshots/results_part2.png)

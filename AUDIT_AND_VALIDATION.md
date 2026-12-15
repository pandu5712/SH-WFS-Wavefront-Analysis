# SH-WFS Project Audit and Validation Notes

## Audit scope
The uploaded project archive was inspected excluding the bundled `.venv`. All Python source files passed a Python syntax-compilation scan during this audit. This is a static syntax check, not a complete end-to-end runtime test.

## Changes made during this audit

1. `main.py`
   - Replaced hard-coded optical constants with values imported from `src/sensor_config.py`.
   - Kept the numerical corrected wavefront array in `corrected_wavefront` and exposed its visualization path separately as `corrected_wavefront_image`.
   - Exposed OPD and phase statistics returned by Module 9.
2. `app.py`
   - Removed the direct pandas import and uses Streamlit's native table rendering with lists of dictionaries.
   - Displays `r0` and `tau0` as `Not estimated` when unavailable.
   - Displays OPD RMS and phase RMS/variance and uses the corrected-wavefront image path for visualization.
3. `requirements.txt`
   - Added `scipy`, which is imported by the spot-matching and wavefront-reconstruction modules.
   - Removed pandas because the dashboard no longer imports it.

## Existing synthetic validation evidence (from project work)

- Optical sampling: pupil sample pitch 23.6220 µm; FFT focal sample pitch 3.3073 µm; detector pitch assumption 5.0000 µm.
- Known-tilt calibration: X gain approximately 1.000; Y gain approximately 1.000.
- Coma slope consistency: 88 matching lenslets; X correlation 0.999987 and gain 0.997642; Y correlation 0.999999 and gain 1.000047.
- Wavefront reconstruction validation: 88 matching lenslets; RMSE 20.57 nm; MAE 12.24 nm; correlation 0.98025.
- Zernike standalone synthetic known-coefficient test was previously reported as passing.

These are results from synthetic simulation and code tests, not measurements from a calibrated physical SH-WFS instrument.

## Scientific and integration limitations still open

1. `sensor_config.py` values are illustrative assumptions, not measured hardware parameters.
2. Module 6 in the main upload-image pipeline uses the configured detector pixel pitch. The synthetic FFT validation path uses the calculated FFT focal-plane sample pitch. These are distinct acquisition paths and must not be mixed. For real images, detector pitch and focal length must match the actual instrument calibration.
3. Module 7 fills missing lenslet nodes by nearest-neighbour values for display interpolation. Those filled pixels are not measured data; Zernike fitting should ideally use a valid-aperture mask and only supported reconstructed samples.
4. Module 9 intentionally does not estimate Fried parameter `r0` or coherence time `tau0`. `r0` needs calibrated spatial turbulence statistics; `tau0` additionally needs temporal information and wind-speed data. The phase variance and OPD statistics are descriptive metrics, not substitutes for those parameters.
5. Module 10 is a block-average zonal actuator map, not a calibrated deformable-mirror influence-function model.
6. Module 11 assumes actuator surface directly equals OPD correction. A physical reflective DM model needs influence functions, actuator calibration, stroke limits, and reflection geometry (often a factor-of-two OPD/surface relation).
7. Module 3 is a fixed synthetic vertical-coma spot-image demonstration. It is not yet a general conversion pipeline from every frame in the HCIPy time-series dataset to sensor images.
8. Module 2 is currently a simple dataset display script rather than a reusable frame-reader API.
9. Subsequent runtime verification was completed in the target Windows environment using Python 3.13.14 and the project's virtual environment. The Streamlit dashboard launched successfully and processed the supplied reference/current sample images. Modules 4–11 completed successfully, detecting 100 reference and 100 current centroids, matching 100 spot shifts, calculating 100 slopes, reconstructing the wavefront, calculating 15 Zernike coefficients, characterizing available turbulence statistics, and generating actuator-map and corrected-wavefront outputs. The main pipeline was also executed successfully. These tests use synthetic/sample images and do not establish physical instrument accuracy or hardware validation.

## Setup

Use the project's virtual environment and install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the dashboard from the project root:

```powershell
python -m streamlit run app.py
```

Run the main sample pipeline:

```powershell
python main.py
```

## Acceptance Test Status

All planned software-level acceptance tests have been executed successfully.

- [x] Optical sampling verification
- [x] Known-tilt calibration test
- [x] Spot displacement vector generation
- [x] Calibrated slope calculation
- [x] Slope consistency validation
- [x] Slope comparison visualization
- [x] Wavefront reconstruction validation
- [x] Complete pipeline execution (`python main.py`)
- [x] Streamlit dashboard execution
- [x] Reference and current sample image processing
- [x] Modules 4–11 integration testing

**Validation Note:** Tests use synthetic and sample data. Physical SH-WFS instrument validation and real deformable-mirror testing have not been performed.
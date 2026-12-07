# SH-WFS Wavefront Analysis

An open-source Python and Streamlit research prototype for processing
Shack--Hartmann wavefront sensor (SH-WFS) images, estimating spot
displacements, reconstructing wavefronts, and exploring adaptive-optics
correction workflows.

[![GitHub
repository](https://img.shields.io/badge/GitHub-SH--WFS--Wavefront--Analysis-181717?logo=github)](https://github.com/pandu5712/SH-WFS-Wavefront-Analysis)
[![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit)](https://streamlit.io/)

> **Research status:** This repository is a developing scientific
> software prototype. Treat numerical outputs as exploratory until the
> relevant calibration, physical assumptions, uncertainty estimates, and
> validation against reference data or a laboratory SH-WFS setup have
> been completed. A displayed estimate is not automatically a physically
> validated measurement.

## Contents

-   [Overview](#overview)
-   [Motivation](#motivation)
-   [Workflow](#workflow)
-   [Current capabilities](#current-capabilities)
-   [Scientific scope and
    limitations](#scientific-scope-and-limitations)
-   [Repository structure](#repository-structure)
-   [Requirements](#requirements)
-   [Installation](#installation)
-   [Run the application](#run-the-application)
-   [Input data guidance](#input-data-guidance)
-   [Reproducibility and validation](#reproducibility-and-validation)
-   [Roadmap](#roadmap)
-   [Contributing](#contributing)
-   [Issues and support](#issues-and-support)
-   [Citation](#citation)
-   [License](#license)

## Overview

A Shack--Hartmann wavefront sensor uses a lenslet array to divide an
incoming wavefront into sub-apertures. Each illuminated lenslet produces
a spot on a detector. The displacement of each spot relative to a
reference position provides local wavefront-slope information.

This project aims to provide an accessible, modular workflow for
exploring that processing chain with Python and a Streamlit interface.
It is intended for students, developers, and researchers interested in
wavefront sensing, adaptive optics, optical instrumentation, and
scientific image analysis.

## Motivation

SH-WFS data processing involves several connected steps: identifying
spots, associating measured spots with reference lenslets, converting
displacements into calibrated slopes, reconstructing a wavefront, and
interpreting the result. Keeping these stages modular makes it easier to
inspect intermediate results, test algorithms, and replace simplified
methods with calibrated scientific implementations.

The project is being developed toward three goals:

1.  **Educational use:** make the processing stages easier to understand
    and experiment with.
2.  **Research prototyping:** provide a transparent starting point for
    testing algorithms on documented input data.
3.  **Reusable scientific software:** improve testing, calibration,
    documentation, and reproducibility so that other contributors can
    extend the code responsibly.

## Workflow

The intended high-level processing flow is:

``` mermaid
flowchart TD
    A[Reference SH-WFS image] --> C[Image preprocessing]
    B[Measurement SH-WFS image] --> C
    C --> D[Spot / centroid detection]
    D --> E[Reference-to-measurement spot matching]
    E --> F[Spot displacement calculation]
    F --> G[Calibrated wavefront slopes]
    G --> H[Wavefront reconstruction]
    H --> I[Wavefront and modal analysis]
    I --> J[Turbulence characterization]
    H --> K[Actuator-map generation]
    K --> L[Simulated deformable-mirror correction]
    L --> M[Result visualization]
    J --> M
```

The exact sequence and availability of stages depend on the current
implementation and input data. The diagram describes the intended
analysis pipeline, not a claim that every stage is already
experimentally validated.

## Current capabilities

The repository is organized around a Streamlit front end, a pipeline
entry point, and individual processing modules. The current project
scope includes:

  -----------------------------------------------------------------------
  Stage                               Purpose
  ----------------------------------- -----------------------------------
  Image input                         Load SH-WFS images for analysis

  Centroid detection                  Locate bright lenslet spots in an
                                      image

  Spot displacement                   Compare measured spot locations
                                      with reference locations

  Slope calculation                   Convert spot displacements into
                                      local slope estimates

  Wavefront reconstruction            Build a wavefront estimate from
                                      slope data

  Modal analysis                      Explore Zernike-related
                                      coefficients

  Turbulence analysis                 Calculate exploratory
                                      turbulence-related indicators

  Actuator map                        Generate a correction-map
                                      representation

  Deformable-mirror simulation        Explore a simulated correction
                                      workflow

  Streamlit interface                 Upload, process, and inspect
                                      results
  -----------------------------------------------------------------------

**Important:** The table describes project functionality and intended
processing stages. The numerical validity of each output depends on
calibration, assumptions, and validation. See [Scientific scope and
limitations](#scientific-scope-and-limitations).

## Scientific scope and limitations

A reliable SH-WFS analysis requires more than detecting bright spots.
Results can depend on, among other things:

-   Camera pixel pitch and image scale.
-   Lenslet pitch, focal length, and lenslet-grid geometry.
-   Reference spot positions and reference-image quality.
-   Pupil geometry, obscurations, and valid sub-apertures.
-   Exposure, background level, noise, saturation, and spot overlap.
-   Pixel-to-distance conversion and consistent physical units.
-   The reconstruction method, boundary conditions, and treatment of
    missing sub-apertures.
-   Temporal sampling and the atmospheric model used for turbulence
    estimates.
-   Deformable-mirror influence functions, actuator geometry, and
    calibration.

Until these factors are explicitly modelled and tested, outputs should
be described as **prototype estimates or simulations**, not calibrated
measurements or validated atmospheric parameters.

The project should not be used as the sole basis for operational
optical-system decisions. Experimental or scientific conclusions require
independent verification.

## Repository structure

The repository currently uses a Streamlit application, a pipeline entry
point, and numbered processing modules. The layout below is a conceptual
guide; filenames may evolve as the codebase is refactored.

``` text
SH-WFS-Wavefront-Analysis/
├── app.py                 # Streamlit user interface
├── main.py                # Processing pipeline entry point
├── src/                   # Processing modules
├── data/                  # Input or generated datasets (if included)
├── outputs/               # Generated results (if included)
├── requirements.txt       # Python dependencies
└── README.md
```

Please check the actual repository tree before relying on optional
folders or filenames.

## Requirements

-   Python 3
-   pip
-   Git
-   A supported operating system for the installed Python dependencies

The project dependencies are listed in
[`requirements.txt`](requirements.txt). Use a virtual environment to
keep the project dependencies isolated.

## Installation

### 1. Clone the repository

``` bash
git clone https://github.com/pandu5712/SH-WFS-Wavefront-Analysis.git
cd SH-WFS-Wavefront-Analysis
```

### 2. Create a virtual environment

**Windows (PowerShell):**

``` powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

``` bat
py -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

``` bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If installation fails, record the Python version, operating system, full
error message, and the command that failed before opening an issue.

## Run the application

From the repository root, with the virtual environment activated:

``` bash
streamlit run app.py
```

Streamlit normally prints a local URL in the terminal. Open that URL in
your browser.

If the application does not start, verify that dependencies installed
successfully and that `app.py` exists in the repository root.

## Input data guidance

For meaningful comparisons, retain the original input images and
document how each image was acquired or generated.

Where possible, record:

  Metadata                          Why it matters
  --------------------------------- ------------------------------------
  Image filename and format         Traceability
  Image dimensions                  Detector geometry
  Exposure and gain                 Intensity and noise interpretation
  Pixel pitch                       Pixel-to-distance calibration
  Lenslet pitch and focal length    Slope conversion
  Reference-image description       Spot displacement baseline
  Pupil / valid-sub-aperture mask   Correct lenslet selection
  Dataset origin                    Reproducibility and attribution

Do not publish confidential, personally identifying, or otherwise
restricted data. Check dataset licences and permissions before
redistributing sample data.

## Reproducibility and validation

A research-quality release should make it possible for another person to
understand the input, settings, algorithm, and expected output.

The validation plan for this project should include:

1.  **Unit tests:** test centroid detection, spot matching,
    displacement, unit conversion, and reconstruction components
    independently.
2.  **Synthetic ground-truth tests:** generate known spot shifts or
    wavefronts and compare recovered values with known inputs.
3.  **Noise and failure tests:** evaluate missing spots, false
    detections, background gradients, saturation, and noisy images.
4.  **Physical calibration:** document camera and lenslet parameters and
    verify the pipeline against calibrated measurements.
5.  **Uncertainty reporting:** quantify sensitivity to detection error,
    calibration error, and missing sub-apertures.
6.  **Reproducible examples:** publish small, permitted sample inputs
    with configuration details and expected outputs.

Do not describe an algorithm as validated until the relevant tests have
been implemented, run, and documented.

## Roadmap

The project roadmap is organized around scientific reliability and
community usability.

-   [ ] Document the full pipeline and its assumptions.
-   [ ] Add representative input and output examples.
-   [ ] Add calibration configuration and physical-unit handling.
-   [ ] Improve robust spot-to-lenslet matching.
-   [ ] Implement and test a documented wavefront reconstruction method.
-   [ ] Validate Zernike/modal analysis against known cases.
-   [ ] Replace heuristic turbulence indicators with documented
    estimators and required inputs.
-   [ ] Document deformable-mirror influence functions and correction
    assumptions.
-   [ ] Add automated tests and continuous integration.
-   [ ] Add contribution guidelines and issue templates.
-   [ ] Publish reproducible benchmarks and validation results.

## Contributing

Contributions, bug reports, scientific feedback, and documentation
improvements are welcome.

Before contributing:

1.  Check existing issues to avoid duplicating work.
2.  For substantial algorithm changes, open an issue describing the
    scientific motivation and proposed method.
3.  Include units, assumptions, references, and test cases for
    scientific calculations.
4.  Keep pull requests focused and explain how the change was tested.
5.  Do not include datasets unless redistribution is permitted.

A dedicated `CONTRIBUTING.md`, issue templates, and automated checks
will be added as the project community grows.

## Issues and support

Please use the GitHub issue tracker for reproducible bug reports,
feature requests, and scientific questions:

[Open an
issue](https://github.com/pandu5712/SH-WFS-Wavefront-Analysis/issues)

For a useful bug report, include:

-   A short description of the problem.
-   Steps to reproduce it.
-   Python and dependency versions.
-   A small sample input, if it can be shared legally.
-   Expected and actual behaviour.
-   Relevant error messages or screenshots.

## Citation

If you use this repository in academic work, please cite the repository
URL and the specific commit or release used. A formal citation file
(`CITATION.cff`) should be added when the preferred author, title, and
release metadata have been confirmed.

Repository: https://github.com/pandu5712/SH-WFS-Wavefront-Analysis

## License

No licence is asserted by this README. Before choosing and adding a
`LICENSE` file, the repository owner should select the terms under which
others may use, modify, and redistribute the code. Until then, do not
assume that the repository is open-licensed merely because it is
publicly visible.

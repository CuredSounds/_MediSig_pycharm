# MediSig

Real-time Physiological Data Acquisition and Visualization System using Lab Streaming Layer (LSL).

## Project Structure

- `simulation/mock_biosignals.py`: Generates synthetic ECG, Respiration, and 4-channel EEG streams.
- `visualization/dashboard.py`: Streamlit-based real-time dashboard for data visualization.
- `dsp/`:
  - `filters.py`: Python-based real-time signal processing (Bandpass, Moving Average).
  - `process_stream.m`: MATLAB script for advanced DSP analysis.
- `captured_data/`: Directory where snapshots (CSV and plots) are saved.

## Quick Start

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the Startup Script:**
    This script will launch both the simulation and the dashboard automatically.
    ```bash
    ./start.sh
    ```

3.  **Use the Dashboard:**
    - Open the URL provided by Streamlit.
    - Click **"Connect Streams"** in the sidebar.
    - Toggle **"Start Streaming"** to see real-time data.
    - (Optional) Toggle **"Apply Real-time Filtering"** to see the effect of the DSP pipeline.

## Recent Improvements

- **Precision Timing:** The mock generator now uses `time.perf_counter()` and cumulative wait times to prevent drift and ensure accurate sampling rates.
- **Enhanced Dashboard:** Added sidebar controls, stream disconnection, and optimized the update loop.
- **DSP Pipeline:** Added a Python-based DSP module for real-time filtering (Bandpass for ECG, Smoothing for Respiration).
- **EEG Support:** Full support for 4-channel EEG visualization and capture.

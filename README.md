# Video Sync CLI

A robust, Python-based command-line tool that automatically synchronizes multiple video clips to a master audio track using FFT (Fast Fourier Transform) cross-correlation. 

Built for machine learning engineers and video editors who want to bypass the manual syncing process or buggy cloud-based clippers.

## Features
* **Sample-Accurate Syncing:** Uses `scipy.signal.fftconvolve` to analyze the entire audio fingerprint of the room tone and speech, ensuring frame-perfect alignment without relying on fragile amplitude thresholds.
* **Batch Processing:** Seamlessly handles multiple consecutive video chunks (e.g., stopping and starting a camera) against a single continuous master audio track.
* **Timeline Compositing:** Automatically stitches synced clips onto a master timeline, preserving black space where cameras were turned off.
* **Modern Dependency Management:** Powered by `uv` for lightning-fast virtual environment creation and package resolution.

## Prerequisites
* Python 3.10+
* [uv](https://github.com/astral-sh/uv) installed on your system.
* FFmpeg installed and accessible in your system path.

## Installation

Clone the repository and install the dependencies using `uv`:

```bash
git clone [https://github.com/YOUR_USERNAME/video-sync-cli.git](https://github.com/YOUR_USERNAME/video-sync-cli.git)
cd video-sync-cli
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .
```

## Usage
## Generate Test Data
To verify the math and processing engine on your machine, run the test data generator. This creates a master audio track with synthetic "speech" and two claps, alongside two video chunks that require syncing.
```bash
uv run python video_sync_cli/generate_test_data.py
```
## Run the Sync Tool
Start the interactive CLI:
```bash
uv run python video_sync_cli/sync_cli.py
```
## Provide the paths when prompted:

* Master HQ Audio: test_data/hq_audio_1.wav

* Video Files: test_data/cam1A_red.mp4, test_data/cam1B_blue.mp4

* Output: test_data/synced_session1.mp4

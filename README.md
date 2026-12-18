# BioSync-AI v3.0: Predictive Edge AI Self-Healing Bioelectronic Wearable Patch

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Hardware: ESP32-S3](https://img.shields.io/badge/Hardware-ESP32--S3%20240MHz-green.svg)](firmware/v3_predictive_ai/sketch.ino)
[![TinyML: 212 Bytes INT8](https://img.shields.io/badge/Edge%20AI-212B%20INT8-orange.svg)](src/biosync/edge_ai.py)
[![CAD: OpenCASCADE Verified](https://img.shields.io/badge/CAD-19--Part%20STEP%200%20Overlaps-teal.svg)](cad/models/biosync_patch_v3.step)

**BioSync-AI v3.0** is an autonomous closed-loop bioelectronic wearable patch platform integrating **212-byte INT8 Edge AI**, **1,024-channel BioSync-Matrix (FFT + PCA + RF + MDP)**, a **2-compartment Pharmacokinetic Digital Twin**, an **IEC-62304 / ISO-14971 hardware-interlocked vitrimer safety architecture**, a **19-solid parametric 3D CAD/ECAD prototype**, a **live Clinical Digital Twin Web Studio**, and **50 verified engineering outputs**.

---

## Hardware Prototype (Parametric CAD & Blender Cycles Studio)

| Studio Hero (`62 × 44 × 14.2 mm`) | Exploded 19-Part Stack | Quarter Internal Cutaway |
| :---: | :---: | :---: |
| ![Hero](cad/renders/biosync_hero.png) | ![Exploded](cad/renders/biosync_exploded.png) | ![Cutaway](cad/renders/biosync_cutaway.png) |

- **3D CAD Assets:** [`cad/models/biosync_patch_v3.step`](cad/models/biosync_patch_v3.step), `.stl`, `.glb`, `.blend`, `.svg` — verified watertight/valid B-Rep with **0 colliding pairs** and **1 connected mechanical component** (`cad/CAD_DESIGN_REPORT.json`).
- **ECAD Power & AFE Sizing:** AP2112K-3.3V LDO (`65 dB` PSRR @ 1 kHz, `31.3 °C` thermal margin), MT3608 5V Boost (`L = 2.2 uH`, `RHPZ = 150.0 kHz`, `48.85 mVpp` ripple), I2C 400 kHz OLED (`238.9 ns` rise time), and MCP6001-buffered 50 Hz OECT anti-aliasing LPF (`cad/ecad/*.cir`).

---

## Major Defects Audited & Rectified in v3.0

1. **Bit-Exact INT8 Neural Engine (`src/biosync/edge_ai.py` & `firmware/v3_predictive_ai/biosync_weights.h`)**: Replaced placeholder/override logic with a real trained `8 -> 16 -> 4` (212 INT8 bytes) network exported directly to C++, with fixed mean-centered Zero-Crossing Rate (`v - mean`) and unclipped slope scaling.
2. **Fail-Closed Breach Priority (`sketch.ino`)**: Hardware breach ISR (`GPIO 7`) now unconditionally bypasses the 40 ms `Biological-Patience` refractory gate and commands `0°` immediately.
3. **Laminar Hagen-Poiseuille Microfluidics (`src/biosync/digital_twin.py`)**: Calibrated orifice geometry ($A_{\max} = 0.012\text{ mm}^2$, $L = 30\text{ mm}$, $\Delta P = 2.0\text{ kPa}$) to ensure true laminar transdermal delivery ($Q_{\max} = 9.17\ \mu\text{L/min}$, $\text{Re}_{\max} = 0.63 < 1.0$).
4. **OLED Telemetry & Safe GPIOs**: Fixed Celsius inverse scaling (`35 + tF/4095 * 7`), eliminated oscilloscope `x=127` wraparound, pre-seeded boot buffers, and moved legacy tank firmware off ESP32-S3 SPI-flash pins.

---

## Repository Architecture

```text
├── sketch.ino / diagram.json           # Rectified v3.0 Wokwi ESP32-S3 simulation
├── biosync_weights.h                   # Auto-generated 212-byte INT8 C++ weights
├── firmware/
│   ├── v3_predictive_ai/               # Production v3.0 firmware + weights header
│   └── v1_hackathon/                   # Rectified legacy v1.0 & tank-mode sketches
├── src/biosync/                        # Core Python engineering package
│   ├── edge_ai.py                      # BioSyncNetTiny (INT8) + BioSyncMatrixEngine (FFT/PCA/RF/MDP)
│   ├── digital_twin.py                 # OECT, Vitrimer, Microfluidics, Kalman, 2-Comp PK/PD, FMEA
│   ├── federated.py                    # FedAvg + (epsilon, delta)-Differential Privacy
│   ├── clinical_metrics.py             # Clarke Error Grid, MARD, Power Endurance, LMIC BOM
│   └── pipeline.py                     # Unified 50-output generator + manifest verifier
├── cad/                                # Build123d scripts, STEP/STL/GLB/BLEND, Cycles renders, SPICE .cir
├── backend/                            # Zero-dep HTTP/SSE server + optional FastAPI ASGI adapter
├── dashboard/index.html                # Interactive Clinical Digital Twin & Edge AI Studio
├── postman/                            # Git-native Postman v3 API collection & environment
├── mlops/                              # Hugging Face model card/exporter & Kaggle benchmark kernel
├── study_pdfs/                         # All 11 manuscripts, decks, extensions & reference papers
├── outputs/                            # 50 verified CSV, JSON, PNG & compliance artifacts
├── docs/                               # OpenAPI 3.1, Outputs Catalog, EGM Audit, NotebookLM Video Guide
└── tests/test_biosync_suite.py         # Automated unit, physics, FMEA & manifest test suite
```

---

## Quick Start

### 1. Run Verification Suite & Generate All 50 Outputs
```bash
pip install -r requirements.txt
python3 scripts/run_all_outputs.py
python3 tests/test_biosync_suite.py
```

### 2. Launch the Interactive Clinical Digital Twin Studio & REST/SSE API
```bash
python3 backend/server.py --port 8080
# Open http://127.0.0.1:8080 in your browser
```

### 3. Simulate Firmware on Wokwi
Upload `sketch.ino`, `biosync_weights.h`, `diagram.json`, and `libraries.txt` to [Wokwi](https://wokwi.com) (`AUTO_DEMO 1` runs a full 65-second deterioration, early-warning prediction, breach interlock, and recovery cycle).

---

## Documentation & Video Production
- **50-Output Registry:** [`docs/OUTPUTS_CATALOG.md`](docs/OUTPUTS_CATALOG.md) & [`outputs/OUTPUTS_MANIFEST.json`](outputs/OUTPUTS_MANIFEST.json)
- **6-Part Video & NotebookLM Prompts Guide:** [`docs/NOTEBOOKLM_VIDEO_PRODUCTION_GUIDE.md`](docs/NOTEBOOKLM_VIDEO_PRODUCTION_GUIDE.md)
- **EGM Technical Audit:** [`docs/EGM_AUDIT_REPORT.md`](docs/EGM_AUDIT_REPORT.md)
- **Study PDFs Index:** [`study_pdfs/INDEX.md`](study_pdfs/INDEX.md)

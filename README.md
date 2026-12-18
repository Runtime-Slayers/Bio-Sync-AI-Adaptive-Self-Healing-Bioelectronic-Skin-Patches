# BioSync-AI v4.0: Zero-Allocation Bare-Metal Edge-AI & Self-Healing Bioelectronic Skin Patch

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Wokwi Live Simulation](https://img.shields.io/badge/Wokwi-Live%20Simulation-brightgreen?logo=wokwi)](https://wokwi.com/projects/471625182489782273)
[![Architecture](https://img.shields.io/badge/Architecture-v4.0%20Zero--Allocation-blue)](firmware/v4_baremetal_pbpk/sketch.ino)
[![Hardware: ESP32-S3](https://img.shields.io/badge/Hardware-ESP32--S3%20240MHz-green.svg)](firmware/v3_predictive_ai/sketch.ino)
[![CAD: 23-Solid STEP 0 Overlaps](https://img.shields.io/badge/CAD-23--Solid%20STEP%200%20Overlaps-teal.svg)](cad/models/biosync_patch_v4.step)
[![Status: TRL 3-4 Simulation & HIL](https://img.shields.io/badge/Status-TRL%203--4%20Simulation%20%26%20HIL-amber)](docs/LITERATURE_GAP_ANALYSIS_V4.md)

> **BioSync-AI** is an autonomous closed-loop bioelectronic wearable patch prototype combining **212-byte INT8 + HASQ mixed-precision Neural-ODE (FP16 Jacobians + fixed-step Heun)** inference inside a **zero-`malloc` `167.35 KB` Core-1-pinned static arena**, a **2-compartment Pharmacokinetic Digital Twin (PBPK)** with **`10 s` tissue-saturation lookahead (`> 3.80 mg/L` valve cap)**, a **`< 2 µs` `IRAM_ATTR` hardware-interrupt fail-closed Vitrimer tear interlock**, a **1,024-channel `BioSync-Matrix` (`FFT + PCA + RF + MDP`) extension**, a **23-solid parametric 3D CAD/ECAD prototype**, and **`50+` verified outputs + `10,000`-trial Monte Carlo fault validation**.
>
> **Scope Disclaimer:** BioSync-AI is an open-source **TRL 3–4** engineering research prototype evaluated in mathematical digital twins, OpenCASCADE `STEP` / Ngspice CAD-ECAD solvers, FMEA fault injection, and Wokwi `ESP32-S3` hardware-in-the-loop simulation using synthetic biosignals. It has **not** undergone wet-lab device fabrication, animal testing, or human clinical trials yet.

---

## Live Wokwi Simulation & Circuit Schematic

Run the interactive hardware-in-the-loop (HIL) simulation directly in your browser:
- **Live Interactive Wokwi Project:** [https://wokwi.com/projects/471625182489782273](https://wokwi.com/projects/471625182489782273)

![Wokwi Hardware Circuit Schematic](figures/wokwi_circuit_diagram.png)

---

## 3D Mechanical Prototype (`Build123d` CAD & Blender Cycles Studio)

| Studio Hero (`62 × 44 × 14.2 mm`) | Exploded Multi-Part Stack | Quarter Internal Cutaway |
| :---: | :---: | :---: |
| ![Hero](cad/renders/biosync_hero.png) | ![Exploded](cad/renders/biosync_exploded.png) | ![Cutaway](cad/renders/biosync_cutaway.png) |

- **v4.0 CAD Enclosure (`23` solids, `0` collisions):** [`cad/models/biosync_patch_v4.step`](cad/models/biosync_patch_v4.step) (`20,697.9721 mm³`, `25,173.2445 mm²`, `1` connected mechanical component verified via `gemcad_check_step`) upgrades v3.0's 19-solid build with:
  1. **`FailClosed_Spring_Collar_v4`**: positive `0°` mechanical end-stop lug on the cam pinch seat (`CAM_X = -7.0`).
  2. **`Vitrimer_GPIO7_Tripwire_Bus_v4` + strain-relief groove**: perimeter channel guiding `> 4.5 MPa` shear cleanly across the `GPIO 7` tripwire first.
  3. **`MCP6001_Core1_EMI_Shield_v4`**: grounded EMI fence isolating analog front-end & ISR comparator traces from `MT3608` switching transients.
  4. **`Reservoir_Compliance_Cap_v4`**: elastomeric pressure-relief cap (`RES_X = -17.5`, `R = 6.8 mm` preserved).
- **ECAD Power & AFE Sizing:** `AP2112K-3.3V` LDO (`65 dB` PSRR @ 1 kHz, `T_j = 93.74 °C`, `31.26 °C` margin), `MT3608` 5V Boost (`L = 2.2 µH`, `RHPZ = 150.011 kHz`, `48.852 mVpp` ripple), `I2C` 400 kHz OLED (`238.94 ns` rise time), and `MCP6001`-buffered `50.05 Hz` OECT anti-aliasing LPF (`1000 mV` unbuffered droop eliminated to `< 10 mV`, [`cad/CAD_DESIGN_REPORT.json`](cad/CAD_DESIGN_REPORT.json)).

---

## Architectural Evolution (`v1.0 -> v4.0 Zero-Allocation Architecture`)

```text
┌────────────────────────┐      ┌────────────────────────┐      ┌────────────────────────┐      ┌────────────────────────┐
│  BioSync-AI v1.0       │      │  BioSync-AI v2.0/v3.0  │      │  BioSync-AI v3.0       │      │  BioSync-AI v4.0       │
│  Naive Thresholds      │ ───► │  212B INT8 & Studio    │ ───► │  Digital Twin & CAD    │ ───► │  Bare-Metal PBPK       │
│  - Reactive Dosing     │      │  - ReLU6 (ACT_MAX=6.0) │      │  - Re=0.60428 Laminar  │      │  - 167.35 KB Static    │
│  - No Prediction       │      │  - 98.00% Test Acc.    │      │  - 6/6 FMEA Passed     │      │  - HASQ + 10s Lookahead│
│  - BioPat 40ms Bug     │      │  - ZCR & OLED Rectified│      │  - 50/50 Outputs OK    │      │  - 10,000 Monte Carlo  │
└────────────────────────┘      └────────────────────────┘      └────────────────────────┘      └────────────────────────┘
```

### Key Defects Audited & Gaps Closed in `v3.0` + `v4.0`
1. **Zero-`malloc` Bare-Metal Determinism (`firmware/v4_baremetal_pbpk/sketch.ino`):** `167.35 KB` compile-time static SRAM arena (`static_assert <= 168 KB`, `0` dynamic `malloc`/`free`), pinning closed-loop sensing + HASQ + PBPK + `< 2 µs` `IRAM_ATTR` ISR strictly to ESP32-S3 **Core 1** (`8.40 ms` compute, `0.27 µs` max simulated jitter) while isolating OLED/BLE/Micro-FedAvg onto **Core 0**.
2. **HASQ Mixed-Precision Neural-ODE + Fixed-Step Heun (`src/biosync/v4_engine.py`):** `FP16` Jacobians + calibrated `INT8` residual trajectories (`98.00%` base classifier accuracy after fixing `-1.0` unsigned ZCR & `46.88%` `>> 8` bit-shift bugs) integrated over 2 fixed Heun stages with zero adaptive-RK45 SRAM bloat.
3. **Predictive 2-Compartment PBPK (`c_cent`, `c_periph`) & Laminar Fluidics:** `10.0 s` (`250`-step) lookahead proactively steps down/caps valves whenever predicted peripheral tissue saturation exceeds **`> 3.80 mg/L`**, fed by Hagen-Poiseuille laminar flow (`8.6228 µL/min` @ `160°`, `Re = 0.60428`, fixing an early `2.0 mm²` `Re = 15,952.78` bug).
4. **Vitrimer Tear Interlock & `10,000` Monte Carlo Fault Safety:** Active-low `GPIO 7` (`45 kΩ` pull-up, `4.5 MPa` threshold) bypasses motor refractory timers to clamp PWM inside SRAM ISR (`10,000/10,000 = 100.0%` fault/cap pass rate, `max ISR = 1.63 µs < 2.0 µs`, [`outputs/reports/v4_baremetal_pbpk_benchmark.json`](outputs/reports/v4_baremetal_pbpk_benchmark.json)).
5. **Poisoning-Resilient Micro-FedAvg (`ε = 0.50`):** Bounded norm clipping (`0.25`) + coordinate trimmed mean resists `20%` Byzantine poisoning (`cosine -0.353 -> +0.8139`).

---

## Repository Architecture & Verification

```text
├── sketch.ino / diagram.json           # Rectified Wokwi ESP32-S3 simulation & schematic
├── firmware/
│   ├── v4_baremetal_pbpk/              # v4.0 Zero-malloc Core-1 HASQ + 10s PBPK + <2us ISR firmware
│   ├── v3_predictive_ai/               # v3.0 Edge AI firmware + 212B INT8 header
│   └── v1_hackathon/                   # Rectified legacy sketches (GPIO SPI-flash bug fixed)
├── src/biosync/                        # Core Python package (edge_ai, digital_twin, federated, clinical_metrics, v4_engine)
├── cad/                                # Build123d scripts, v3/v4 STEP/STL/GLB/BLEND, Cycles renders, SPICE .cir
├── backend/ & dashboard/               # Zero-dep HTTP/SSE + FastAPI server + Clinical Twin Web Studio
├── docs/                               # LITERATURE_GAP_ANALYSIS_V4.md, OpenAPI 3.1, Outputs Catalog, EGM Audit
├── study_pdfs/                         # All 11 manuscripts, decks, extension blueprint & 4 peer-reviewed PDFs
├── outputs/                            # 50 v3.0 verified artifacts + v4_baremetal_pbpk_benchmark.json
└── tests/                              # test_biosync_suite.py (10 tests) + test_biosync_v4.py (5 tests) -> 15/15 OK
```

### Quick Verification Commands
```bash
pip install -r requirements.txt
python scripts/run_all_outputs.py
python scripts/run_v4_benchmarks.py
python -m unittest discover -s tests -v
```

### Companion Documentation
- **2021–2026 Literature & Software/Real-Time Gap Analysis:** [`docs/LITERATURE_GAP_ANALYSIS_V4.md`](docs/LITERATURE_GAP_ANALYSIS_V4.md)
- **Complete Study PDFs Index:** [`study_pdfs/INDEX.md`](study_pdfs/INDEX.md)
- **50-Output Inventory & OpenAPI Spec:** [`docs/OUTPUTS_CATALOG.md`](docs/OUTPUTS_CATALOG.md) & [`docs/openapi.yaml`](docs/openapi.yaml)

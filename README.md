# BioSync-AI v4.0: Adaptive Self-Healing Bioelectronic Skin Patch Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Wokwi Live Simulation](https://img.shields.io/badge/Wokwi-Live%20Simulation-brightgreen?logo=wokwi)](https://wokwi.com/projects/471625182489782273)
[![Architecture](https://img.shields.io/badge/Architecture-v4.0%20Bare--Metal%20167.35KB-22d3ee)](firmware/v4_baremetal_pbpk/sketch.ino)
[![Edge AI](https://img.shields.io/badge/Edge%20AI-212B%20INT8%20%2B%20HASQ%20ODE-orange)](src/biosync/v4_engine.py)
[![CAD: 23-Solid STEP](https://img.shields.io/badge/CAD-23--Solid%20STEP%200%20Collisions-teal)](cad/models/biosync_patch_v4.step)
[![Tests: 15/15 OK](https://img.shields.io/badge/Tests-15%2F15%20Passing%20%2B%2050%20Outputs-34d399)](outputs/OUTPUTS_MANIFEST.json)
[![Status: TRL 3-4 Honest Audit](https://img.shields.io/badge/Scope-TRL%203--4%20Simulation%20%26%20HIL-amber)](docs/LITERATURE_GAP_ANALYSIS_V4.md)

> **BioSync-AI** transforms a passive bandage into an autonomous **closed-loop dermal reflex arc**: an organic electrochemical transistor (**OECT**) reads interstitial fluid shifts without drawing blood, a dynamic covalent **Vitrimer** substrate monitors & heals mechanical strain while wiring a **`< 2 µs` hardware-interrupt (`ISR`) fail-closed interlock**, and a **bare-metal dual-core `ESP32-S3`** controller runs deterministic Edge AI, tissue pharmacokinetic forecasting (**2-compartment PBPK**), and **Federated Privacy (`ε = 0.50`)** inside **`167.35 KB` zero-`malloc` static SRAM**.
>
> **Strict Scientific Honesty Boundary:** BioSync-AI is an open-source **Technology Readiness Level (TRL) 3–4** research platform validated across mathematical twins, OpenCASCADE `STEP` / Ngspice CAD-ECAD solvers, `10,000`-trial Monte Carlo fault injection, and Wokwi `ESP32-S3` hardware-in-the-loop simulation using synthetic biosignals. It has **not** undergone wet-lab polymer fabrication, animal trials, or human clinical studies yet.

---

## 1. End-to-End System Connection & Bare-Metal Dual-Core Diagram

Every analog, mechanical, safety, power, and dual-core parallel interface in **v4.0** is isolated explicitly so slow Wi-Fi/OLED/FedAvg tasks (`Core 0`) can never introduce jitter or block emergency fail-closed shutdown (`Core 1` + `IRAM_ATTR GPIO 7`):

![BioSync-AI v4.0 System Connection Diagram](figures/system_connection_diagram.png)

### Live Wokwi Hardware-in-the-Loop (HIL) Wiring & Schematic
- **Interactive Wokwi Project:** [https://wokwi.com/projects/471625182489782273](https://wokwi.com/projects/471625182489782273)

![Wokwi Hardware Circuit Schematic](figures/wokwi_circuit_diagram.png)

---

## 2. Version-by-Version Evolution (`v1.0` -> `v4.0` Forensic Story)

Rather than hiding early prototype flaws, this repository documents every iteration transparently from a hackathon proof-of-concept into a medically audited bare-metal architecture:

| Version | Architecture Stage | Key Capabilities Added | Critical Flaws Audited & Rectified | Primary Code |
| :--- | :--- | :--- | :--- | :--- |
| **v1.0** *(Baseline)* | **Reactive Hackathon Prototype** | Initial ESP32 analog threshold triggers (`analogRead > T`), OLED display, micro-servo pinch actuation, and LED tank monitor. | **4 Firmware Bugs Fixed:** (1) `bioPat()` 40 ms anti-chatter timer blocked emergency tear closure; (2) `tF*0.04+36` displayed `~78 °C`; (3) LED tank sketch wired to ESP32-S3 SPI-flash pins `35–37`; (4) dry tank silently auto-refilled to `200 mL`. | [`firmware/v1_hackathon/`](firmware/v1_hackathon/) |
| **v2.0 / v3.0** *(Audited TinyML)* | **212-Byte INT8 AI + Digital Twin + CAD** | True quantized `8 -> 16 -> 4` neural network (`212 INT8 bytes`), 1D Kalman smoother, Hagen-Poiseuille valve equations, `6/6` ISO 14971 FMEA checks, and 19-solid Build123d CAD. | **Fixed 4 Core Bugs:** (1) Mean-centered ZCR (unipolar `[0..4095]` check locked `feat[5]=-1.0`); (2) Removed fake weightless `if/else` Python stub; (3) `ReLU6 (ACT_MAX=6.0)` fixed `46.88% -> 98.00%` INT8 shift crash (`0` HIGH/CRITICAL missed as STABLE); (4) Fixed `A_max=2.0 mm²` `Re=15,952.78` turbulence to `Re=0.60428`; inserted `MCP6001` buffer eliminating `-1,000 mV` RC droop; retired unverified `8h / 15W` battery guess (`1.84 h` mixed). | [`firmware/v3_predictive_ai/`](firmware/v3_predictive_ai/) & [`src/biosync/`](src/biosync/) |
| **v3.5** *(Spatial)* | **`BioSync-Matrix` (1,024-Ch Extension)** | Extends 1-spot sensing to a `32 × 32` (`1,024`-ch) grid via 2D-FFT + `12` PCA axes (`99.93%` variance), RF/SVM comparison, MDP RL (`0°/40°/100°/160°`), and asynchronous LangGraph FHIR alert routing. | Explicitly qualified `100.0%` RF/SVM classification strictly as a **structured synthetic spatial-field proof** under `Walsh et al. (2020)` DOME validation ethics—preventing overclaiming live human wound readiness. | [`src/biosync/edge_ai.py`](src/biosync/edge_ai.py) & [`src/biosync/pipeline.py`](src/biosync/pipeline.py) |
| **v4.0** *(Production Ref)* | **Bare-Metal Core-1 HASQ + PBPK + 23-Solid CAD** | **Zero-`malloc` `167.35 KB` static arena**, Core 1 pinning (`8.40 ms`, `<0.27 µs` jitter), **HASQ Neural-ODE** (`FP16` Jacobians + `INT8` residuals + fixed 2-stage Heun), **2-Comp PBPK `10 s` lookahead (`>3.80 mg/L` cap)**, **`<2 µs` `IRAM_ATTR GPIO 7` ISR**, **`10,000/10,000` Monte Carlo pass**, Byzantine-resilient `ε=0.50` FedAvg, and **23-solid CAD**. | Eliminates FreeRTOS/heap fragmentation, adaptive-RK45 SRAM overflow, delayed tissue drug-stacking toxicity, `30 min–24 h` unguarded vitrimer tear exposure, and `20%` federated poisoning (`cosine -0.353 -> +0.8139`). | [`firmware/v4_baremetal_pbpk/`](firmware/v4_baremetal_pbpk/) & [`src/biosync/v4_engine.py`](src/biosync/v4_engine.py) |

---

## 3. Interactive Companion Web App (`companion_app/` — Vercel Ready)

Explore the entire hardware, software, CAD, and simulation stack visually inside the zero-dependency static **BioSync-AI v4.0 Interactive Sandbox** ([`companion_app/index.html`](companion_app/index.html) + [`companion_app/vercel.json`](companion_app/vercel.json)):

- **Tab 1 — 23-Solid 3D/2.5D CAD Layer Explorer:** Slide vertical **Z-Explode spacing (`0–16 mm`)**, toggle **Isometric Stack vs. X-Z Cross-Section vs. v4.0 Upgrade Highlight**, and click any physical layer (`Vitrimer_Substrate`, `FailClosed_Spring_Collar_v4`, `MCP6001_Core1_EMI_Shield_v4`, `Reservoir_Compliance_Cap_v4`, `Carrier_PCB`, etc.) to inspect exact bounding heights, volumes (`mm³`), power rails, and C++/Python bindings.
- **Tab 2 — Interactive Animated Connection & Dual-Core Diagram:** Isolate live electron/packet flow across **OECT → MCP6001 → ADC**, **Vitrimer Tear → `<2 µs` GPIO 7 ISR**, **3.3V LDO vs 5V 2.2 µH Boost**, and **Core 1 ↔ Core 0 Parallelism**.
- **Tab 3 — Live Physics & PBPK Simulators:** Pull tensile stress past `4.5 MPa`, toggle the `MCP6001` `-1,000 mV` droop fix, trigger the `Re = 15,952` microfluidic turbulence bug vs `0.60428`, inject `+3,000 ADC` EMI spikes into the adaptive Kalman filter, test `10 s` PBPK `>3.80 mg/L` valve capping, and scale `1K / 100K / 10M` LMIC BOM pricing.
- **Tab 4–6 — Evolution Library (`8` Study PDFs), Forensic Bug-vs-Fix Vault & Two Truths and a Lie Arcade.**

```bash
# Deploy companion app cleanly to Vercel (or preview locally via Python http.server)
cd companion_app && vercel --prod
```

---

## 4. 23-Solid CAD Layer Stack & Blender Cycles Hardware Studio

| Exploded Z-Stack & Software Mapping | Studio Hero (`62 × 44 × 14.2 mm`) | Internal Quarter Cutaway |
| :---: | :---: | :---: |
| ![CAD Layer Stack](figures/cad_layer_stack_diagram.png) | ![Hero](cad/renders/biosync_hero.png) | ![Cutaway](cad/renders/biosync_cutaway.png) |

- **Parametric B-Rep Metrology (`cad/models/biosync_patch_v4.step`):** `23` valid solids, `62.0 × 44.0 × 14.2 mm`, `20,697.9721 mm³`, `25,173.2445 mm²`, **`0` colliding pairs**, **`1` connected component** (`gemcad_check_step` verified; [`cad/CAD_DESIGN_REPORT.json`](cad/CAD_DESIGN_REPORT.json)).
- **4 Structural v4.0 CAD Additions:** (1) `FailClosed_Spring_Collar_v4` (`0°` hard end-stop lug), (2) `Vitrimer_GPIO7_Tripwire_Bus_v4` + perimeter strain groove, (3) `MCP6001_Core1_EMI_Shield_v4`, and (4) `Reservoir_Compliance_Cap_v4`.
- **ECAD Power & AFE Sizing (`cad/ecad/*.cir`):** `AP2112K-3.3V` LDO (`65 dB PSRR`, `Tj = 93.74 °C`), `MT3608` 5V Boost (`L = 2.2 µH -> 150.011 kHz` RHPZ, `48.852 mVpp` ripple), `I2C` 400 kHz (`238.94 ns` rise time), `MCP6001` buffered `50.05 Hz` LPF.

---

## 5. Explaining Every Repository Output & Artifact (`50` v3 + v4 + PDF Guides)

Every benchmark CSV, JSON, PNG, and compliance file is deterministically regenerated and verified against strict schema checks (`outputs/OUTPUTS_MANIFEST.json`, `docs/OUTPUTS_CATALOG.md`):

| Category | Exact Artifacts Generated | What They Prove & Honest Boundary |
| :--- | :--- | :--- |
| **1. Edge AI & XAI (`outputs/models/`, `outputs/reports/`)** | `biosyncnet_tiny_weights.json`, `edge_ai_confusion_matrix.csv`, `edge_ai_training_history.csv`, `edge_ai_xai_shap_summary.csv`, `outputs/figures/fig_edge_ai_*.png`, `fig_xai_shap_attribution.png` | `212` `INT8` params (`98.00%` on `1,200` held-out synthetic windows; `0` HIGH/CRITICAL misclassified downward as STABLE); XAI ranks signal magnitude/dispersion/tear above noise. |
| **2. `1,024`-Ch Matrix (`outputs/reports/`)** | `matrix_hpc_pca_rf_svm_benchmark.json`, `matrix_mdp_optimal_policy.json`, `outputs/figures/fig_matrix_pca_mdp.png` | `22` 2D-FFT+spatial clues -> `12` PCA components (`99.93%` variance); RF/SVM (`100.0%` synthetic grid proof); MDP converged angles `0°/40°/100°/160°`. |
| **3. Digital Twin & Fluidics (`outputs/data/`, `outputs/reports/`)** | `digital_twin_summary.json`, `digital_twin_closed_loop.csv`, `kalman_denoising_benchmark.csv`, `hagen_poiseuille_flow_profile.csv`, `oect_nernstian_calibration.csv`, `vitrimer_strain_rupture_curve.csv` | `65 s` (`1,625`-step) closed-loop trajectory (`429` proactive early warnings, `50` zero-leak breach locks); `8.6228 µL/min` laminar flow (`Re=0.60428`); Kalman `3900 -> 1399.95` EMI damping. |
| **4. FMEA & v4.0 10K Monte Carlo (`outputs/compliance/`, `outputs/reports/`)** | `iso14971_iec62304_fmea_matrix.csv`, `fmea_fault_injection_results.json`, `v4_baremetal_pbpk_benchmark.json` | `6/6` FMEA invariants passed (`all RPN <= 60`); v4.0 `167.35 KB` static arena (`0` malloc), **`10,000/10,000` Monte Carlo fail-closed + `>3.80 mg/L` PBPK cap passes (`100.0%`)**, `max ISR = 1.63 µs < 2.0 µs`, `20%` Byzantine FedAvg (`cos +0.8139`). |
| **5. Clinical Grid, Power & LMIC BOM (`outputs/reports/`)** | `clarke_mard_validation.json`, `power_battery_endurance.json`, `bom_lmic_cost_analysis.json`, `federated_learning_report.json` | `500`-pair synthetic Clarke (`5.75%` MARD, `99.8%` Zone A+B — explicitly contrasted with Zhang 2026 `285`-day human cohort); `0.74 Wh` battery (`1.84 h` mixed / `5.34 h` idle); `$16.83 -> $3.70` BOM; `FedAvg ε=0.5` (`64.04% -> 97.92%`). |
| **6. 8 Generated Scratch-to-Advanced PDFs (`study_pdfs/generated_guides/`)** | `01_Foundation...pdf` through `08_Clinical_Truth...pdf` (+ `study_pdfs/INDEX.md`) | Illustrated zero-to-hero study textbooks covering layman/Feynman intuition, hardware physics, Edge AI/HASQ, Digital Twin/PBPK, **4-tier Parallelization**, FMEA/Monte Carlo, 23-solid CAD/wiring, and Clinical/BOM truth — with **zero manuscript drafts**. |

---

## 6. Working Directory Structure & File Split (`127` Tracked Files)

To keep firmware execution, 3D CAD geometry, Python modeling, compliance verification, API services, and educational PDFs decoupled and easy to navigate, the working directory is split into the following Markdown hierarchy:

```text
Bio-Sync-AI-Adaptive-Self-Healing-Bioelectronic-Skin-Patches/
├── README.md                          # Master documentation, evolution ledger & directory map
├── .gitignore                         # Ignores OS/cache junk & local-only video_scripts/
├── requirements.txt                   # Python runtime dependencies
├── sketch.ino                         # Root Wokwi ESP32-S3 interactive HIL firmware (v3.0 sync)
├── biosync_weights.h                  # Exported 212-byte INT8 C++ model weight header
├── diagram.json                       # Wokwi circuit schematic netlist
├── libraries.txt                      # Wokwi Arduino library manifest
├── wokwi-project.txt                  # Upstream Wokwi project reference link
│
├── firmware/                          # Microcontroller C++ firmware split by milestone
│   ├── v1_hackathon/                  # Rectified legacy sketches (sketch_v1_fixed.ino, sketch_tank_fixed.ino, diagram-2.json)
│   ├── v3_predictive_ai/              # Production v3.0 Edge AI sketch + biosync_weights.h
│   └── v4_baremetal_pbpk/             # v4.0 Zero-malloc 167.35 KB Core-1 arena, HASQ Heun, 10s PBPK & <2 us ISR
│
├── src/biosync/                       # Core installable Python engineering package
│   ├── __init__.py                    # Package exports & version surface
│   ├── edge_ai.py                     # BioSyncNetTiny (212B INT8, ZCR fix) + BioSync-Matrix (FFT/PCA/RF/SVM/MDP)
│   ├── digital_twin.py                # OECTTransducer, VitrimerSubstrate, MicrofluidicValve, Kalman1D, 2-Comp PK
│   ├── federated.py                   # FedAvg + (epsilon, delta)-Differential Privacy simulator
│   ├── clinical_metrics.py            # Clarke Error Grid, MARD, 0.74 Wh Battery Budget & LMIC BOM scaling
│   ├── pipeline.py                    # End-to-end 50-output orchestrator + LangGraph FHIR telemetry schema
│   └── v4_engine.py                   # v4.0 SRAM profiler, HASQNeuralODEHeun, 10s PBPK cap, 10K Monte Carlo & FL defense
│
├── cad/                               # Mechanical 3D CAD, Cycles studio renders & Ngspice ECAD
│   ├── CAD_DESIGN_REPORT.json         # Metrology (23 solids, 0 overlaps) + LDO/Boost/I2C/AFE verification
│   ├── scripts/build_biosync_patch.py # Parametric Build123d generator (v4.0 23-solid assembly)
│   ├── ecad/                          # SPICE netlists (biosync_ldo_3v3.cir, biosync_boost_5v.cir, biosync_oect_afe_lpf.cir)
│   ├── models/                        # Verified v3 & v4 STEP, STL, GLB, BLEND, SVG & multi-view/cutaway PNGs
│   └── renders/                       # Blender Cycles photorealistic renders (hero, exploded, cutaway)
│
├── backend/                           # Local telemetry & inference server layer
│   ├── server.py                      # Zero-dependency HTTP/SSE streaming server
│   └── fastapi_app.py                 # Optional FastAPI ASGI interface matching OpenAPI 3.1
├── dashboard/                         # Real-time clinical digital twin web studio (index.html)
├── companion_app/                     # Vercel-deployable 6-tab interactive sandbox (index.html + vercel.json)
│
├── data/                              # Raw benchmark CSVs & Monte Carlo safety summary JSON
├── figures/                           # System connection diagram, CAD stack diagram, Wokwi schematic & summary plots
├── outputs/                           # Deterministic verification suite artifacts (50 v3 + v4 benchmark)
│   ├── OUTPUTS_MANIFEST.json          # Master verification registry
│   ├── compliance/                    # ISO 14971 / IEC 62304 FMEA matrix CSV & 6/6 fault-injection JSON
│   ├── data/                          # 8 physics/PK/Clarke/FL time-series CSV datasets
│   ├── figures/                       # 10 publication-grade analytical figures
│   ├── models/                        # Quantized weights JSON (biosyncnet_tiny_weights.json)
│   └── reports/                       # Confusion matrix, XAI SHAP, power, BOM, Clarke, MDP & v4 10K MC JSONs
│
├── scripts/                           # Stand-alone generators, verifiers & plotters (15 scripts)
│   ├── run_all_outputs.py             # Regenerates all 50 v3 artifacts
│   ├── run_v4_benchmarks.py           # Runs v4 SRAM, HASQ, 10,000 Monte Carlo & Byzantine FL checks
│   ├── generate_architecture_diagrams.py # Renders system_connection_diagram.png & cad_layer_stack_diagram.png
│   ├── generate_study_pdfs.py         # Builds all 8 illustrated scratch-to-advanced study guide PDFs
│   └── ...                            # Synthetic dataset, flow dynamics, FL, safety & plotting scripts
│
├── study_pdfs/                        # Educational textbooks & peer-reviewed citations (zero manuscript drafts)
│   ├── INDEX.md                       # Complete curriculum guide across all 8 volumes + 4 papers
│   ├── generated_guides/              # 8 self-contained PDFs (Vol 01..08 incl. Layman Parallelization & CAD Wiring)
│   └── reference_papers/              # 4 external PDFs (Liu2025, Zhang2026, Walsh2020 DOME, Talasila2023 DTaaS)
│
├── docs/                              # Technical audit specs & gap analysis
│   ├── LITERATURE_GAP_ANALYSIS_V4.md  # 2021–2026 SOTA synthesis, Comparative Gap Matrix & paper positioning
│   ├── EGM_AUDIT_REPORT.md            # Engineering bug-hunt & rectification log
│   ├── OUTPUTS_CATALOG.md             # Explanations for every output artifact
│   └── openapi.yaml                   # OpenAPI 3.1 contract for backend telemetry routes
│
├── postman/                           # Git-native Postman v3 API collection & local environment YAML
├── mlops/                             # Hugging Face model card exporter & Kaggle benchmark kernel
└── tests/                             # Automated verification suite (15/15 passing tests)
    ├── test_biosync_suite.py          # 10 v3 physics, INT8, ZCR, FMEA, Clarke & manifest tests
    └── test_biosync_v4.py             # 5 v4 static SRAM, HASQ Heun, 10s PBPK cap, 10K MC & poisoning tests
```

*(Note: Optional local media files inside `video_scripts/` are intentionally excluded from Git via `.gitignore`.)*

### Quick Directory Split Responsibility Matrix

| Directory Group | Purpose & Audience | Separation Rule |
| :--- | :--- | :--- |
| `firmware/` + `sketch.ino` | **On-Device Execution (ESP32-S3)** | Deterministic `C++` split cleanly across `Core 1` real-time safety (`< 2 µs` ISR) and `Core 0` comms; isolated from Python simulators. |
| `src/biosync/` + `scripts/` + `tests/` | **Simulation, Digital Twin & CI Verification** | Pure testable Python math (`edge_ai`, `digital_twin`, `v4_engine`) with automated pass/fail assertions in `tests/`. |
| `cad/` + `figures/` | **Physical Packaging, SPICE & Wiring Blueprints** | Parametric `Build123d` solid geometry (`STEP`/`STL`), Ngspice analog front-end netlists, Cycles renders, and system diagrams. |
| `backend/` + `dashboard/` + `companion_app/` + `postman/` | **Clinician Studio & Interactive Playground** | Asynchronous HTTP/SSE telemetry, OpenAPI/Postman tests, and Vercel static web app decoupled from the real-time skin control loop. |
| `outputs/` + `data/` | **Reproducible Artifacts & Audit Proof** | Generated datasets, confusion matrices, compliance FMEA logs, and `10,000`-trial Monte Carlo evidence tracked via `OUTPUTS_MANIFEST.json`. |
| `study_pdfs/` + `docs/` | **Scratch-to-Advanced Learning & Research Audits** | Self-contained 8-volume illustrated Study PDFs, 4 external literature PDFs, and 2021–2026 SOTA gap documentation (zero manuscript drafts). |

---

## 7. Literature Gap Analysis, API & Quick Verification

- **2021–2026 Literature & Software/Real-Time Gap Analysis:** [`docs/LITERATURE_GAP_ANALYSIS_V4.md`](docs/LITERATURE_GAP_ANALYSIS_V4.md)
- **Live Clinical Backend, OpenAPI & Postman v3:** [`backend/fastapi_app.py`](backend/fastapi_app.py), [`backend/server.py`](backend/server.py), [`dashboard/index.html`](dashboard/index.html), [`docs/openapi.yaml`](docs/openapi.yaml), [`postman/`](postman/)

```bash
pip install -r requirements.txt
python scripts/run_all_outputs.py
python scripts/run_v4_benchmarks.py
python -m unittest discover -s tests -v   # Runs all 15 unit/physics/CAD/safety tests
```

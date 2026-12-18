"""Generate 8 Beautiful Multi-Page Study Guide PDFs (Scratch to Advanced + Layman Parallelization).

Writes clean, self-contained illustrated engineering textbooks into
`study_pdfs/generated_guides/` using verified repository metrics, CAD renders,
and diagrams—zero manuscript/deck drafts included.
"""

import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT, "study_pdfs", "generated_guides")
os.makedirs(OUT_DIR, exist_ok=True)


def _header_footer(fig, ax, vol_tag, title, page_num, total_pages, accent="#22d3ee"):
    fig.patch.set_facecolor("#070b14")
    ax.set_facecolor("#070b14")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    # Top bar
    bar = FancyBboxPatch((2, 91.5), 96, 6.5, boxstyle="round,pad=0.3,rounding_size=1.2",
                         facecolor="#0f172a", edgecolor=accent, linewidth=1.3)
    ax.add_patch(bar)
    ax.text(4, 96.2, vol_tag, fontsize=8.5, fontweight="bold", color=accent, va="center")
    ax.text(4, 93.4, title, fontsize=11.5, fontweight="bold", color="#f8fafc", va="center")
    ax.text(96, 94.8, f"Page {page_num} / {total_pages}", fontsize=8.5, color="#94a3b8", ha="right", va="center")
    # Footer
    ax.plot([2, 98], [4.2, 4.2], color="#1e293b", linewidth=0.9)
    ax.text(2.5, 2.2, "BioSync-AI v4.0 Engineering Textbook Series  |  Verified TRL 3-4 Simulation, CAD & HIL Audit  |  Zero Clinical Trial Overclaims",
            fontsize=7.2, color="#64748b", va="center")


def _card(ax, x, y, w, h, title, bullets, fc="#0f172a", ec="#334155", title_c="#38bdf8", body_fs=8.3, wrap_chars=74):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.1",
                         facecolor=fc, edgecolor=ec, linewidth=1.2)
    ax.add_patch(box)
    ax.text(x + 2.0, y + h - 2.3, title, fontsize=10.0, fontweight="bold", color=title_c, va="top")
    ax.plot([x + 1.8, x + w - 1.8], [y + h - 4.7, y + h - 4.7], color="#1e293b", linewidth=0.8)
    lines = []
    for b in bullets:
        clean_b = b.replace("**", "").replace("`", "")
        wrapped = textwrap.wrap(clean_b, width=wrap_chars)
        if not wrapped:
            lines.append("")
        else:
            lines.append("• " + wrapped[0])
            for extra in wrapped[1:]:
                lines.append("  " + extra)
    text_block = "\n".join(lines)
    ax.text(x + 2.0, y + h - 6.0, text_block, fontsize=body_fs, color="#e2e8f0",
            va="top", linespacing=1.42, family="sans-serif")


def _embed_image(fig, img_rel_path, rect, caption=""):
    full_p = os.path.join(ROOT, img_rel_path)
    if not os.path.exists(full_p):
        return
    im_ax = fig.add_axes(rect)
    im = Image.open(full_p)
    im_ax.imshow(im)
    im_ax.axis("off")
    if caption:
        im_ax.set_title(caption, fontsize=8.0, color="#94a3b8", pad=4)


VOLUMES = [
    {
        "filename": "01_Scratch_to_Advanced_Foundation_and_Evolution.pdf",
        "vol_tag": "VOLUME 01  |  SCRATCH TO ADVANCED FOUNDATION",
        "title": "From Passive Gauze to Bare-Metal Bioelectronics (v1.0 -> v4.0)",
        "accent": "#22d3ee",
        "img_cover": "figures/fig5_radar_comparison.png",
        "img_detail": "figures/fig6_latency_power.png",
        "layman": [
            "Imagine wearing a waterproof band-aid over a deep cut. You cannot see bacteria growing underneath until fever, redness, or swelling forces a clinic trip—sometimes days too late.",
            "Modern fitness smartwatches track heart rate or optical sweat/PPG trends, then ship numbers over Bluetooth to a phone or remote cloud (~320 ms round-trip) and buzz your wrist.",
            "BioSync-AI replaces passive waiting with a 'local spinal-cord reflex arc': the patch senses wound chemistry right on your skin, classifies risk in tiny on-chip memory in 8.40 ms, and micro-doses safely—stopping within microseconds if torn.",
        ],
        "evolution": [
            "v1.0 Hackathon Prototype: Reactive `analogRead > threshold` with rigid 40 ms `bioPat()` delay (which accidentally blocked emergency tear closure), `~78 C` OLED scaling bug, ESP32-S3 SPI-flash pin 35-37 wiring crash, and fake 200 mL silent tank refill.",
            "v2.0/v3.0 Audited Edge AI: Fixed mean-centered ZCR (`feat[5] != -1.0`), quantized `8->16->4` (`212` INT8 bytes) with ReLU6 (`ACT_MAX=6.0`, jumping 46.88% -> 98.00%), fixed laminar microfluidics (`Re=0.60428`), built 19-solid CAD & 50 verified outputs.",
            "v3.5 BioSync-Matrix Extension: Expanded simulation to 32x32 (`1,024` spatial channels), compressed via 2D-FFT + 12 PCA axes (`99.93%` variance), RF/SVM (`100%` synthetic caveat), MDP RL (`0/40/100/160 deg`), and LangGraph FHIR alerts.",
            "v4.0 Bare-Metal Real-Time Architecture: Eliminated heap `malloc` inside a `167.35 KB` Core-1 static arena (`<0.27 us` jitter), upgraded MLP to HASQ `FP16+INT8` Neural-ODE Heun solver, added `10 s` PBPK `>3.80 mg/L` cap, 10,000-trial Monte Carlo (`100%`), and 23-solid CAD interlocks.",
        ],
        "specs": [
            "Latency Comparison (HIL Simulation): BioSync-AI ESP32-S3 Wokwi HIL averages `8.40 ms` vs `320 ms` typical cloud IoT round-trip (38x faster) and `480 ms` rigid pump baseline (57x faster).",
            "Literature Grounding: Optical wearables such as Liu et al. (2025) `638 nm` Ag/SiNW sweat watch (`0.052 mM` LOD) and Zhang et al. (2026) `285`-day `183`-subject PPG cohort (`97.69%` A+B) inspire non-invasive sensing, yet remain passive observers without local closed-loop micro-dosing.",
            "Honesty Scope (TRL 3-4): Every benchmark in Volumes 01-08 stems from physics twins, CAD/SPICE checks, Wokwi HIL simulations, and synthetic physiology—zero animal or human patient trials have been executed yet.",
        ],
        "files": [
            "README.md — Full v1.0->v4.0 architectural narrative & Wokwi link",
            "firmware/v4_baremetal_pbpk/sketch.ino — Production v4.0 Core-1 pinned code",
            "src/biosync/pipeline.py — 50-output verification generator",
            "docs/LITERATURE_GAP_ANALYSIS_V4.md — 2021-2026 SOTA gap synthesis",
        ],
    },
    {
        "filename": "02_Hardware_Physics_OECT_Vitrimer_and_Analog_AFE.pdf",
        "vol_tag": "VOLUME 02  |  ELECTROCHEMISTRY, POLYMER MECHANICS & AFE",
        "title": "Needle-Free OECT Sensing, Vitrimer Armor & The 1,000 mV Filter Trap",
        "accent": "#34d399",
        "img_cover": "outputs/figures/fig_oect_vitrimer_physics.png",
        "img_detail": "figures/wokwi_circuit_diagram.png",
        "layman": [
            "Plain metal electrodes sit flat on the surface, pulling tiny micro-volt signals easily drowned out by static noise or sweaty motion.",
            "An Organic Electrochemical Transistor (OECT) using PEDOT:PSS acts like a 3D sponge: ions in dermal interstitial fluid drift inside the whole polymer volume, turning chemistry directly into amplified electrical current—with zero blood-drawing needles.",
            "Meanwhile, instead of brittle plastic that breaks permanently across bending joints, Vitrimer elastomers use 'associative dynamic bonds' that swap partners to heal micro-cracks—while aPerimeter wire snaps `GPIO 7` LOW in <2 us if a major tear occurs.",
        ],
        "evolution": [
            "OECT Nernstian Governing Law: At human body temperature `T = 310 K` (`36.85 C`), theoretical response scales with `RT/(zF) ~ 26.7/z mV/decade` (empirical `~61.5 mV/decade`), sampled across `0..4095` 12-bit ADC integers (`~0.806 mV/LSB` at `3.3 V`).",
            "Biofouling & Drift Awareness: Model (`OECTTransducer`) explicitly simulates surface protein attenuation so downstream Kalman/Neural filters never assume pristine laboratory buffer.",
            "Vitrimer Tripwire & GPIO 7 ISR: Pristine perimeter resistance `R0 = 100 Ohm` stays well below tensile rupture limit `sigma_crit = 4.5 MPa`. Cracking >4.5 MPa triggers `45 kOhm` pull-up `GPIO 7` falling edge -> `IRAM_ATTR onBreachISR()` locks PWM to `0 deg` within `< 2 us`.",
            "Forensic ECAD Catch (-1,000 mV Droop): Placing a `50.05 Hz` passive RC anti-aliasing filter (`10 kOhm`, `0.318 uF`) directly on a low-Z ADC caused `-1,000 mV` DC collapse! Inserting an `MCP6001` unity buffer (`Z_in > 10 MOhm`) BEFORE the RC network cut droop `< 10 mV`.",
        ],
        "specs": [
            "Literature Contrast (Self-Healing Polymers): Dynamic covalent graphene/CNT vitrimer sensors (*Small* 2025, `10.1002/smll.202500481`; *Appl. Sci.* 2024) require `30 min-4 h` thermal (`50-180 C`) or `1-24 h` ambient self-healing, omitting instant hardware valve shutoff.",
            "Dual-Rail Noise Isolation: `AP2112K-3.3V` LDO (`65 dB PSRR @ 1 kHz`, `Tj = 93.74 C`) isolates OECT/MCP6001 from `MT3608` 5V servo switching spikes.",
            "Physical Grounding Boundary: Nernst equations and Ngspice `.cir` AFE nets are validated in simulation; wet-lab PEDOT:PSS spin-coating and bench shear peeling tests are next pre-clinical milestones.",
        ],
        "files": [
            "src/biosync/digital_twin.py — OECTTransducer & VitrimerSubstrate models",
            "cad/ecad/biosync_oect_afe_lpf.cir — Buffered 50.05 Hz LPF SPICE deck",
            "cad/CAD_DESIGN_REPORT.json — Audited LDO/Boost/AFE sizing metrics",
            "outputs/data/oect_nernstian_calibration.csv — Calibration curve table",
        ],
    },
    {
        "filename": "03_Edge_AI_Quantization_HASQ_NeuralODE_and_Matrix1024.pdf",
        "vol_tag": "VOLUME 03  |  TINYML, MIXED-PRECISION NEURAL-ODE & MATRIX",
        "title": "From 212 INT8 Bytes to HASQ Neural-ODEs & 1,024-Ch BioSync-Matrix",
        "accent": "#38bdf8",
        "img_cover": "outputs/figures/fig_edge_ai_training_and_cm.png",
        "img_detail": "outputs/figures/fig_matrix_pca_mdp.png",
        "layman": [
            "Feeding 80 raw voltage readings straight into a miniature chip wastes memory and panics whenever baseline salt shifts. Instead, we condense each 80-sample (`3.2 s`) window into 8 crisp clues (level, spread, slope, range, RMS, ZCR, temp, tear state).",
            "Our tiny neural triage brain (`8 -> 16 -> 4`) uses only `212` integer numbers (`212 bytes`)—fitting inside a chip's fastest cache like an instant reflex cheat sheet.",
            "Because skin injuries don't always erupt beneath one center dot, BioSync-Matrix scales conceptually to a `32 x 32` (`1,024`-channel) sheet compressed by 2D-FFT + PCA (`12` axes keeping `99.93%` variance).",
        ],
        "evolution": [
            "Forensic Bug #1 (-1.0 ZCR Lock): Early C++/Python counted crossings around `0.0` on unsigned `[0..4095]` ADC integers! Since unsigned voltage never drops below zero, `feat[5]` stayed locked at `-1.0` until fixed to mean-centered ZCR (`sample - window_mean`).",
            "Forensic Bug #2 & #3 (Fake Stub & 46.88% Crash): Old `simulate_biobert_inference.py` discarded loaded `weights_int8` for hardcoded `if/else` rules; when genuine INT8 multiplication ran without `ReLU6 (ACT_MAX = 6.0)`, scale mismatches crashed accuracy to `46.88%` before restoring `98.00%` (`1,176/1,200` windows, `0` HIGH/CRITICAL missed as STABLE).",
            "v4.0 HASQ Neural-ODE + Fixed Heun Solver: Instead of SRAM-bloating adaptive RK45 ODE solvers, v4.0 pairs `FP16` continuous state Jacobians (`32 B`) with `INT8` residual updates solved across 2 deterministic Heun substeps per 40 ms tick (`0` WCET jitter).",
            "BioSync-Matrix (`1,024` Channels): Extracts `22` spatial/FFT features -> `12` PCA components (`99.93%` variance) -> RF/SVM (`100.0%` framed strictly on synthetic spatial grids under Walsh et al., 2020 DOME rules) + MDP optimal valve table (`0 / 40 / 100 / 160 deg`).",
        ],
        "specs": [
            "Confusion Matrix Safety Profile (`1,200` synthetic held-out windows): STABLE `295/295` (`F1=1.0`), MILD `283/283` (`F1=1.0`), HIGH `318/321` (`F1=0.9636`), CRITICAL `280/301` (`F1=0.9589`, all `21` errors classified upward as HIGH).",
            "XAI Attribution Verification: Permutation/SHAP summary (`edge_ai_xai_shap_summary.csv`) confirms signal magnitude, dispersion, slope, and Vitrimer integrity dominate predictions.",
            "Academic Alignment: Addresses quantization error near clinical bounds (Abushahla et al., 2025, `arXiv:2508.15008`) & explicit RK Neural ODE bounds (Ehrhardt et al., 2025, `arXiv:2503.10729`).",
        ],
        "files": [
            "src/biosync/edge_ai.py — BioSyncNetTiny INT8 & BioSyncMatrixEngine",
            "src/biosync/v4_engine.py — HASQNeuralODEHeun mixed-precision solver",
            "outputs/reports/edge_ai_confusion_matrix.csv — 4x4 verified confusion matrix",
            "outputs/reports/matrix_mdp_optimal_policy.json — Converged RL dosing angles",
        ],
    },
    {
        "filename": "04_Digital_Twin_Microfluidics_and_Predictive_PBPK.pdf",
        "vol_tag": "VOLUME 04  |  PHARMACOKINETICS, KALMAN & LAMINAR FLUIDICS",
        "title": "Predictive 2-Compartment PBPK Digital Twin & Fixing Re=15,952 Turbulence",
        "accent": "#60a5fa",
        "img_cover": "outputs/figures/fig_digital_twin_trajectory.png",
        "img_detail": "outputs/figures/fig_microfluidic_flow_reynolds.png",
        "layman": [
            "Pouring water continuously onto potted soil while checking only the top dust floods the roots before water finishes soaking down. Skin works identically: surface drug needs minutes to diffuse into deeper effect-site tissue.",
            "If static electricity zaps a wire for one millisecond, a naive patch panics and fires medication. A `1D` adaptive Kalman filter blends prior trajectory momentum against noisy readings to shrug off isolated spikes.",
            "Gentle wound dosing must glide silently as parallel ribbons (`Stokes laminar flow Re < 1`) rather than jetting chaotically against healing tissue.",
        ],
        "evolution": [
            "DTaaS Architecture Distinction (Talasila et al., 2023): Separates static Digital Model (CAD) and one-way Digital Shadow (OLED/FastAPI) from BioSync-AI's true bi-directional Digital Twin driving real-time actuation every `40 ms`.",
            "Adaptive 25 Hz 1D Kalman (`q=0.5, r=15.0` adaptive `45.0` on jump): Verified in FMEA-06 to suppress an abrupt `+3,000 ADC` EMI transient (`3900 raw`) down to `1399.95` (`0` false valve openings).",
            "v4.0 2-Compartment PBPK + `10 s` Lookahead: Integrates Central (`C_cent`) and Peripheral Tissue (`C_periph`) concentrations (`Vd=0.30 L`, `t_half=1800 s`, `k_transfer=0.08`, Hill `ec50=0.45`) 250 steps (`10.0 s`) into the future per cycle, stepping down valve opening whenever predicted `C_periph > 3.80 mg/L` (`3,236/3,236` capped safely).",
            "Forensic Flow Bug (`Re = 15,952.78 -> 0.60428`): Early standalone fluid math used `A_max = 2.0 mm2`, computing `Re = 15,952.78` turbulent rapids! Rectifying channel dimensions (`A_max = 0.012 mm2`, `L = 30 mm`, `dP = 2.0 kPa`, `mu = 2.5 mPa*s`) yields `8.6228 uL/min` @ `160 deg` (`Re = 0.60428 < 1.0`).",
        ],
        "specs": [
            "65-Second (`1,625-step`) Closed-Loop Verification (`digital_twin_summary.json`): Logged `429` proactive early-warning cycles and `50` zero-leakage Vitrimer tear protection cycles.",
            "Microfluidic Safety Bounds: Maximum flow `8.6228 uL/min` at `160 deg` (`9.17 uL/min`, `Re = 0.6327` at theoretical `180 deg`) cleanly preserves `1.80 mL` drug reservoir endurance.",
            "Next Bench Step: Physical micropump droplet gravimetry and optical confocal velocimetry across hydrogel wound phantoms.",
        ],
        "files": [
            "src/biosync/digital_twin.py — Kalman, PK Twin, Early Warning & Valve",
            "src/biosync/v4_engine.py — TwoCompartmentPBPKTwin 10s >3.80 mg/L cap",
            "scripts/calculate_flow_dynamics.py — Rectified Hagen-Poiseuille script",
            "outputs/reports/digital_twin_summary.json — Verified 65s rollout log",
        ],
    },
    {
        "filename": "05_Layman_Guide_to_Parallelization_Core0_Core1_HPC_and_FedAvg.pdf",
        "vol_tag": "VOLUME 05  |  LAYMAN INTUITION & 4-TIER PARALLELIZATION ARCHITECTURE",
        "title": "Feynman/Layman Guide to Parallelization: Dual-Core MCU, SIMD, Matrix & FL",
        "accent": "#a78bfa",
        "img_cover": "figures/system_connection_diagram.png",
        "img_detail": "outputs/figures/fig_federated_dp_convergence.png",
        "layman": [
            "Why does a single-core smartwatch stutter? Imagine one overworked chef trying simultaneously to flip burgers on a hot grill (real-time safety), answer phone orders (Wi-Fi/BLE), and paint menu signs (OLED screen). When a rush call arrives, the burger burns!",
            "BioSync-AI v4.0 puts an armored glass wall between two chefs inside one ESP32-S3 chip: **Core 1** owns ONLY real-time dermal sensing, Kalman/HASQ/PBPK math, and tear safety (`<0.27 us` jitter); **Core 0** handles slow Wi-Fi/BLE telemetry, OLED charts, and Federated Learning.",
            "Just as Feynman taught decomposing complex machines into clean decoupled blocks, our parallel hierarchy scales cleanly across 4 independent levels—from nanosecond CPU vector lanes to 10 global clinics learning in parallel without sharing raw patient files.",
        ],
        "evolution": [
            "Level 1 — Hardware Dual-Core Bare-Metal Pinning (`firmware/v4_baremetal_pbpk/sketch.ino`): `xTaskCreatePinnedToCore(..., 1)` runs `core1_realtime_control_task` at `configMAX_PRIORITIES - 1` (`167.35 KB` static arena, `0 malloc`), completely immune to `core0_fed_telemetry_task` BLE bursts. Critical `onBreachISR` executes directly in `IRAM_ATTR` bypass.",
            "Level 2 — Instruction & Fixed-Step Parallelism (ESP-NN / INT8 MACs & 2-Stage Heun): `212` `INT8` weights (`8x16 + 16x4`) evaluate inside tight fixed loops alongside `FP16` 4x4 Jacobian state updates in `8.40 ms` without branch-heavy RK45 step loops.",
            "Level 3 — Spatial Multi-Channel Parallelism (`BioSync-Matrix`): Processes `32 x 32` (`1,024` simultaneous spatial pixels) via vectorized 2D-FFT + batched SVD/PCA (`22 -> 12` axes, `99.93%` variance) and parallel ensemble trees (`Random Forest` + `SVM`).",
            "Level 4 — Federated Cross-Clinic Data Parallelism (`10` Clients, `20` Rounds): Clinics compute local `212B` updates in parallel on private data (`0` raw trace uploads!), apply Differential Privacy (`eps=0.50`) + `0.25` norm clipping, and combine via coordinate-wise trimmed-mean aggregation.",
        ],
        "specs": [
            "Timing Determinism Achieved: Mean Core-1 loop compute `8.40 ms` (`max_core1_jitter_us = 0.27 us < 0.30 us`); Core-0 network traffic cannot starve or delay drug valve actuation.",
            "Byzantine Parallel Robustness (`evaluate_poisoning_resilient_micro_fedavg`): Even when `2` out of `10` parallel clinics (`20%`) transmit malicious poisoned gradients, coordinate trimmed mean rescues alignment from `-0.353` (naive FedAvg failure) to **`+0.8139`** (`L2 error 3.9373 -> 1.0352`).",
            "Why Async Boundaries Matter: LangGraph FHIR JSON webhooks and FastAPI/SSE live dashboards sit downstream of Core 0 IPC queues—zero internet dependency for emergency wound care.",
        ],
        "files": [
            "firmware/v4_baremetal_pbpk/sketch.ino — Core 1 vs Core 0 pinned tasks",
            "src/biosync/v4_engine.py — Static arena + Byzantine FedAvg verifier",
            "src/biosync/federated.py — FedAvg DP training across 10 clients",
            "src/biosync/pipeline.py — Parallel BioSync-Matrix + LangGraph router",
        ],
    },
    {
        "filename": "06_BareMetal_Safety_Firmware_and_ISO14971_FMEA.pdf",
        "vol_tag": "VOLUME 06  |  EMBEDDED SAFETY, 4 CAUGHT BUGS & 10K MONTE CARLO",
        "title": "Fail-Safe Firmware Auditing: ISO 14971 FMEA & 10,000 Monte Carlo Checks",
        "accent": "#fb7185",
        "img_cover": "outputs/figures/fig_kalman_snr_comparison.png",
        "img_detail": "figures/fig7_monte_carlo_safety.png",
        "layman": [
            "Winning a 48-hour hackathon trophy means your demo survived 2 minutes on stage; medical safety engineering asks: what happens on Day 4 at 3:00 AM when a wire rips, an OLED graph wraps backward, or the fluid bottle hits zero?",
            "During our honest v3.0/v4.0 code audit, we hunted down 4 real bugs inside our own early sketches—bugs any FDA/ISO reviewer would reject immediately—and fixed every single one.",
            "We then stressed the v4.0 interlock across `10,000` randomized fault trials (simulating sudden tears, tissue saturation spikes, and static bursts) verifying a `100.0%` fail-safe shutoff rate.",
        ],
        "evolution": [
            "Bug #1 (`bioPat()` 40 ms Refractory Trap): Early servo code checked its anti-chatter 40 ms timer BEFORE checking Vitrimer breach—delaying emergency closure up to 40 ms! Fixed via `IRAM_ATTR GPIO 7` unconditional interrupt (`max 1.63 us < 2.0 us`).",
            "Bug #2 (`~78 C` Fever Math & Reversed Plot): `tF * 0.04 + 36` displayed boiling `~78 C` skin on OLED, while `drawGraphPage()` wrapped newest sample next to oldest at `x=127`. Fixed to physiological `adcToCelsius(32..42 C)` + circular ring offset.",
            "Bug #3 (ESP32-S3 SPI Flash Pin Collision): Legacy LED tank sketch drove GPIOs `35, 36, 37`, which wire internally to SPI program flash on octal ESP32-S3 modules! Remapped safely to `{15, 16, 17, 18, 21}` (`sketch_tank_fixed.ino`).",
            "Bug #4 (`200 mL` Phantom Auto-Refill): Trade-show convenience line silently reset empty drug tank back to `200 mL`! Replaced by strict `TANK_EMPTY` persistent safety lock (`0 deg`).",
        ],
        "specs": [
            "ISO 14971 / IEC 62304 FMEA Matrix (`6/6` Passed, All Residual `RPN <= 60`): `FM-01` Tear (`RPN 18`), `FM-02` Lead Fault (`RPN 36`), `FM-03` Thermal `>40.5 C` (`RPN 48`), `FM-04` Servo Jam (`RPN 60`), `FM-05` Empty Lock (`RPN 45`), `FM-06` EMI `3000 ADC` (`RPN 42`).",
            "v4.0 `10,000`-Trial Monte Carlo Suite (`v4_baremetal_pbpk_benchmark.json`): `6,764/6,764` randomized Vitrimer tears locked closed (`mean ISR 1.148 us`, `max 1.63 us < 2.0 us`) + `3,236/3,236` tissue-saturation cases capped `< 3.80 mg/L` = **`100.0%` (`10,000/10,000`) pass**.",
            "Static Arena Compile Guard: `static_assert(sizeof(BioSyncStaticArena) <= 168*1024)` enforces `167.35 KB` (`171,364 B`) zero-`malloc` memory footprint at compile time.",
        ],
        "files": [
            "firmware/v4_baremetal_pbpk/sketch.ino — Bare-metal <2 us ISR & static arena",
            "firmware/v1_hackathon/sketch_tank_fixed.ino — Safe GPIOs & TANK_EMPTY lock",
            "outputs/compliance/fmea_fault_injection_results.json — 6/6 FMEA proof",
            "tests/test_biosync_v4.py — Automated 10,000 Monte Carlo unit test",
        ],
    },
    {
        "filename": "07_Mechanical_CAD_ECAD_Power_and_System_Wiring.pdf",
        "vol_tag": "VOLUME 07  |  23-SOLID BUILD123D CAD, SPICE ECAD & HONEST BATTERY",
        "title": "3D CAD Mechanical Packaging, ECAD Power Integrity & Honest Watt-Hours",
        "accent": "#fbbf24",
        "img_cover": "figures/cad_layer_stack_diagram.png",
        "img_detail": "cad/renders/biosync_exploded.png",
        "layman": [
            "Components spaced comfortably apart on a plastic workbench crash violently the instant you squeeze them into a slim `62 x 44 x 14.2 mm` wearable housing.",
            "Unlike cosmetic 3D art that ignores intersecting meshes, parametric `Build123d` exports real mathematical `STEP` solids checked by OpenCASCADE—revealing physical clashes before molding a single gram of plastic.",
            "On the electrical side, running a hungry `5 V` servo motor inches away from a microvolt bio-sensor requires two isolated power converters—and brutal honesty about what a tiny `200 mAh` battery can actually sustain.",
        ],
        "evolution": [
            "Resolving the `4.8046 mm3` CAD Crash: First build intersected the fluid cartridge and servo shaft (`4.8046 mm3`). Shifting `RES_X` (`-15.0 -> -17.5 mm`) and trimming outer radius (`7.8 -> 6.8 mm`) cleared interference to `0` across v3 (`19` solids).",
            "v4.0 Mechanical & EMI CAD Upgrades (`23` Solids, `0` Collisions): Added `FailClosed_Spring_Collar_v4` (`0 deg` positive stop), `Vitrimer_GPIO7_Tripwire_Bus_v4` + strain groove, `MCP6001_Core1_EMI_Shield_v4` at `(23.6, 2.0)`, and `Reservoir_Compliance_Cap_v4` (`20,697.9721 mm3`, `25,173.2445 mm2`).",
            "ECAD MT3608 Boost Stability Fix: Switching converters suffer Right-Half-Plane Zero (`RHPZ`) phase reversal under heavy load. Initial `4.7 uH` inductor failed (`RHPZ = 70.22 kHz`); swapping to `2.2 uH` doubled stability (`150.011 kHz`) at `48.852 mVpp` ripple (`< 50 mVpp`).",
            "Retiring Fake `8-Hour` Battery Claims: Audited `3.7 V, 200 mAh` (`0.74 Wh`) LiPo across modes (`power_battery_endurance.json`): Idle = `0.1386 W` (`5.34 hrs`), Heavy Mixed (`8%` servo + `2%` stall + radio) = `0.402 W` (**`1.84 hrs`**), Worst Stall = `5.75 W` (not `15 W`!).",
        ],
        "specs": [
            "OpenCASCADE B-Rep Audit (`gemcad_check_step`): `23/23` valid closed solids, `0` colliding pairs, `1` connected mechanical assembly (`spatial_audit_passed: true`).",
            "Thermal & Bus Integrity: `AP2112K-3.3V` junction temp `93.74 C` (`31.26 C` thermal safety margin), `I2C` 400 kHz rise time `238.94 ns` (`< 300 ns` limit).",
            "Artifact Fidelity: Verified `.STEP`, `.STL`, `.SVG`, 6-angle orthos, X-Z section views, and Blender Cycles renders (`hero`, `exploded`, `cutaway`).",
        ],
        "files": [
            "cad/scripts/build_biosync_patch.py — Parametric 23-solid Build123d generator",
            "cad/models/biosync_patch_v4.step — Verified interference-free v4 STEP",
            "cad/CAD_DESIGN_REPORT.json — Full CAD metrology + ECAD calculations",
            "outputs/reports/power_battery_endurance.json — Verified 0.74 Wh power budget",
        ],
    },
    {
        "filename": "08_Clinical_Truth_LMIC_Economics_and_API_Companion_Guide.pdf",
        "vol_tag": "VOLUME 08  |  CLINICAL BENCHMARKS, LMIC SCALING & WEB STUDIO",
        "title": "Clarke Clinical Validation, LMIC BOM Economics & Live Telemetry Ecosystem",
        "accent": "#34d399",
        "img_cover": "outputs/figures/fig_clarke_error_grid.png",
        "img_detail": "outputs/figures/fig_cost_and_power_budget.png",
        "layman": [
            "Average percentage accuracy hides life-or-death geometry: guessing `180` instead of `155 mg/dL` matters little, whereas missing hypoglycemia (`55` predicted as `140 mg/dL`) puts patients in danger. That is why clinicians insist on the 5-Zone Clarke Error Grid.",
            "Healthcare equity demands commodity engineering: even brilliant biomedical tech fails low- and middle-income communities (LMICs) if a disposable dressing costs `$150`.",
            "Wait—what separates our TRL 3-4 simulation results from real hospital adoption? Honest comparisons against real human cohorts like Zhang et al. (2026) chart the exact regulatory journey ahead.",
        ],
        "evolution": [
            "Clarke Error Grid Evaluation (`clarke_mard_validation.json`): Across `500` synthetic glucose pairs, BioSync-AI records **`5.75%` MARD** (`MAE 11.37 mg/dL`, `RMSE 15.57 mg/dL`) with **`99.8%` Zone A+B** (`496` A, `3` B, `0` C, `1` D, `0` E).",
            "Honest Literature Contrast (Zhang et al., 2026): Explicitly distinguish our `500`-pair synthetic check from Zhang et al.'s real `183`-participant, `285`-day human PPG trial (`5,224` windows: `97.69 +/- 1.63%` A+B, `86.48 +/- 3.10%` Zone A, `MAE 0.64 +/- 0.01 mmol/L`).",
            "LMIC Bill-of-Materials Scaling (`bom_lmic_cost_analysis.json`): `1K` pilot (`$16.83` BOM / `$20.20` COGS / `$50.49` retail) -> `100K` regional (`$8.08` BOM / `$9.69` COGS / `$24.24` retail) -> `10M` scale (`$3.70` BOM / `$4.44` COGS / `$11.11` retail), excluding hospital distribution & clinical amortization.",
            "Live Companion & API Ecosystem: `backend/fastapi_app.py` + `docs/openapi.yaml` + Postman v3 collection + Vercel-ready `companion_app/` featuring live physics canvases, 23-solid CAD explorer, and interactive wiring diagrams.",
        ],
        "specs": [
            "Clinical Translation Roadmap (TRL 3-4 -> FDA Class III): (1) Wet-bench PEDOT:PSS OECT + Vitrimer synthesis -> (2) Physical microfluidic gravimetry + oscilloscope `<2 us` ISR verify -> (3) ISO 10993 biocompatibility & animal trials -> (4) IRB multi-month human cohorts & FDA Class III SaMD review.",
            "Full Automated Verification: `50/50` v3 manifest artifacts + v4 `10,000`-trial Monte Carlo + `15/15` unit tests (`test_biosync_suite.py` + `test_biosync_v4.py`) pass cleanly.",
        ],
        "files": [
            "src/biosync/clinical_metrics.py — Clarke Error Grid, MARD & BOM engine",
            "outputs/reports/clarke_mard_validation.json — 500-pair metrics breakdown",
            "outputs/reports/bom_lmic_cost_analysis.json — 1K / 100K / 10M cost model",
            "companion_app/index.html — Interactive Vercel Companion Web App",
        ],
    },
]


def build_pdf(spec):
    out_path = os.path.join(OUT_DIR, spec["filename"])
    with PdfPages(out_path) as pdf:
        # PAGE 1: Layman Foundation + Cover Overview Plot
        fig = plt.figure(figsize=(11.0, 8.5), dpi=180)
        ax = fig.add_axes([0, 0, 1, 1])
        _header_footer(fig, ax, spec["vol_tag"], spec["title"], 1, 4, spec["accent"])
        _card(ax, 2.5, 49.0, 95.0, 40.5,
              "1. Start From Scratch — Layman / Feynman Intuition (Zero Jargon)",
              spec["layman"], fc="#0f172a", ec=spec["accent"], title_c=spec["accent"], body_fs=8.5, wrap_chars=96)
        _embed_image(fig, spec["img_cover"], [0.06, 0.07, 0.88, 0.39],
                     caption="Verified Architecture & Quantitative Output Reference")
        pdf.savefig(fig, facecolor="#070b14")
        plt.close(fig)

        # PAGE 2: Engineering Mechanics & Deep Evolution
        fig = plt.figure(figsize=(11.0, 8.5), dpi=180)
        ax = fig.add_axes([0, 0, 1, 1])
        _header_footer(fig, ax, spec["vol_tag"], spec["title"], 2, 4, spec["accent"])
        _card(ax, 2.5, 8.0, 95.0, 81.0,
              "2. Engineering Architecture, Bug-to-Fix Evolution & Exact Governing Math",
              spec["evolution"], fc="#0b1324", ec="#38bdf8", title_c="#38bdf8", body_fs=8.7, wrap_chars=96)
        pdf.savefig(fig, facecolor="#070b14")
        plt.close(fig)

        # PAGE 3: Secondary Visual Schematic / Verification Plot
        fig = plt.figure(figsize=(11.0, 8.5), dpi=180)
        ax = fig.add_axes([0, 0, 1, 1])
        _header_footer(fig, ax, spec["vol_tag"], spec["title"], 3, 4, spec["accent"])
        _embed_image(fig, spec["img_detail"], [0.05, 0.14, 0.90, 0.72],
                     caption="System Evidence: Verified CAD / ECAD / Simulation / Compliance Artifact")
        pdf.savefig(fig, facecolor="#070b14")
        plt.close(fig)

        # PAGE 4: Honest Benchmarks, Boundaries & Source File Map
        fig = plt.figure(figsize=(11.0, 8.5), dpi=180)
        ax = fig.add_axes([0, 0, 1, 1])
        _header_footer(fig, ax, spec["vol_tag"], spec["title"], 4, 4, spec["accent"])
        _card(ax, 2.5, 45.0, 95.0, 44.0,
              "3. Verified Benchmarks, Literature Positioning & Strict TRL 3-4 Honesty Boundaries",
              spec["specs"], fc="#11192e", ec="#fbbf24", title_c="#fbbf24", body_fs=8.5, wrap_chars=96)
        _card(ax, 2.5, 8.0, 95.0, 34.5,
              "4. Exact Repository Modules & Verification Traceability",
              spec["files"], fc="#0d1f1d", ec="#34d399", title_c="#34d399", body_fs=8.6, wrap_chars=96)
        pdf.savefig(fig, facecolor="#070b14")
        plt.close(fig)

    print(f"Generated {out_path} ({os.path.getsize(out_path) // 1024} KB)")


def main():
    for v in VOLUMES:
        build_pdf(v)


if __name__ == "__main__":
    main()

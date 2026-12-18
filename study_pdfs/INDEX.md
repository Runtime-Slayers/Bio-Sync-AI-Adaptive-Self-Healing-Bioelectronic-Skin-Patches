# Study PDFs & Reference Library

All project manuscripts and presentation decks have been removed from the repository per workspace guidelines. In their place, `study_pdfs/` provides **8 self-contained, illustrated Study Guide PDFs** generated directly from verified code, CAD/ECAD reports, and benchmark outputs—taking learners from zero background to bare-metal `v4.0` real-time execution and parallelization—alongside **4 external peer-reviewed reference papers**.

---

## 1. Generated Scratch-to-Advanced Engineering Guides (`study_pdfs/generated_guides/`)

| Volume | PDF File | Core Coverage (Scratch -> Advanced + TRL 3–4 Honesty) |
| :--- | :--- | :--- |
| **Vol 01** | `generated_guides/01_Scratch_to_Advanced_Foundation_and_Evolution.pdf` | Layman/Feynman reflex arc intuition; full `v1.0 -> v2.0 -> v3.0 -> v3.5 Matrix -> v4.0 Bare-Metal` evolution; `8.40 ms` HIL vs `320 ms` cloud & `480 ms` pumps |
| **Vol 02** | `generated_guides/02_Hardware_Physics_OECT_Vitrimer_and_Analog_AFE.pdf` | `PEDOT:PSS` OECT Nernstian physics (`~26.7/z mV/dec @ 310 K`), dynamic Vitrimers (`R0=100 Ω, 4.5 MPa`), `GPIO 7` tear wire, and `MCP6001` buffer fix for `-1,000 mV` filter droop |
| **Vol 03** | `generated_guides/03_Edge_AI_Quantization_HASQ_NeuralODE_and_Matrix1024.pdf` | `212B` `INT8` MLP (`98.00%` after fixing `-1.0 ZCR` & `46.88% >> 8` bugs), `v4.0 HASQ (FP16+INT8)` fixed Heun Neural-ODE, and `1,024-ch BioSync-Matrix` (`12 PCA = 99.93%` + MDP) |
| **Vol 04** | `generated_guides/04_Digital_Twin_Microfluidics_and_Predictive_PBPK.pdf` | `Talasila 2023 DTaaS` loop, `25 Hz` adaptive 1D Kalman (`3900->1399.95`), `v4.0` 2-compartment PBPK (`10 s` lookahead + `>3.80 mg/L` cap), fixing `Re=15,952.78 -> 0.60428` |
| **Vol 05** | `generated_guides/05_Layman_Guide_to_Parallelization_Core0_Core1_HPC_and_FedAvg.pdf` | **Feynman/Layman Parallelization Deep Dive:** ESP32-S3 Core 1 bare-metal vs Core 0 comms (`<0.27 us` jitter), `INT8`/Heun SIMD loops, `1,024`-ch SVD/PCA parallelism, and `20%`-Byzantine-resilient `ε=0.50` FedAvg |
| **Vol 06** | `generated_guides/06_BareMetal_Safety_Firmware_and_ISO14971_FMEA.pdf` | `167.35 KB` zero-`malloc` static arena (`static_assert`), 4 rectified firmware bugs (`bioPat`, `~78 °C`, GPIO `35-37`, `200 mL` tank), `6/6` FMEA (`<= RPN 60`), `10,000/10,000` Monte Carlo `<2 us` ISR |
| **Vol 07** | `generated_guides/07_Mechanical_CAD_ECAD_Power_and_System_Wiring.pdf` | `23`-solid `Build123d` `62x44x14.2 mm` enclosure (`0` collisions), fixing `4.8046 mm3` & EMI overlaps, `MT3608 2.2 uH` RHPZ (`150.01 kHz`), system connection diagrams, and honest `1.84 h` mixed / `5.34 h` idle battery math |
| **Vol 08** | `generated_guides/08_Clinical_Truth_LMIC_Economics_and_API_Companion_Guide.pdf` | `500`-pair synthetic Clarke Error Grid (`5.75%` MARD, `99.8%` A+B) contrasted against `Zhang 2026` 285-day human PPG cohort, `$16.83 -> $3.70` BOM tiers, FastAPI/SSE/Vercel Companion App, FDA Class III roadmap |

---

## 2. Published Peer-Reviewed Reference Papers (`study_pdfs/reference_papers/`)

1. `reference_papers/Paper1_NonInvasive_Sweat_Glucose_OECT_Liu2025.pdf` — Liu et al. (2025), *Optical `638 nm` Ag/SiNW 4-MPBA SPR & SERS Sweat Glucose Watch* (`0.052 mM` Polar Watch SPR LOD).
2. `reference_papers/Paper2_NonInvasive_Glucose_Wearable_PPG_Zhang2026.pdf` — Zhang et al. (2026), *PPG Incremental Glucose Learning* (`arXiv:2607.04414v1`, `183` participants over `285` days, `97.69 ± 1.63%` Zone A+B).
3. `reference_papers/Paper3_DOME_ML_Validation_Biology_Walsh2020.pdf` — Walsh et al. (2020), *DOME Recommendations for Supervised Machine Learning Validation in Biology*.
4. `reference_papers/Paper4_DigitalTwin_Framework_Talasila2023.pdf` — Talasila et al. (2023), *Digital Twin as a Service (DTaaS)* (`arXiv:2305.07244v2`).

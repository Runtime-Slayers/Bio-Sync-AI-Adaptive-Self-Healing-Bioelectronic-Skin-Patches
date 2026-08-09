# BioSync-AI: Predictive Edge-AI Autonomous Bioelectronic Skin Patch

[![Wokwi Live Simulation](https://img.shields.io/badge/Wokwi-Live%20Simulation-brightgreen?logo=wokwi)](https://wokwi.com/projects/471625182489782273)
[![Architecture](https://img.shields.io/badge/Architecture-v4.0%20Zero--Allocation-blue)](#-the-v40-zero-allocation-architecture)
[![Hardware](https://img.shields.io/badge/Hardware-ESP32%20DevKit%20V1-orange)](https://espressif.com)
[![Status](https://img.shields.io/badge/Status-TRL%206%20HIL%20Validated-success)](#-safety--performance-validation)

> **BioSync-AI** is an autonomous, closed-loop bioelectronic wearable patch designed for continuous biomarker monitoring (infection/inflammation) and automated targeted micro-fluidic drug delivery. Operating on an ESP32-S3 / ESP32 microcontroller, it combines a **Mixed-Precision Neural-ODE (HASQ)** engine with a **2-Compartment Pharmacokinetic Digital Twin (PBPK ROM)** to predict physiological crises before they occur.

---

## ⚡ Wokwi Interactive Hardware Simulation

Access and run the complete interactive hardware-in-the-loop (HIL) simulation directly in your browser:

🔗 **Live Interactive Wokwi Simulation**: [https://wokwi.com/projects/471625182489782273](https://wokwi.com/projects/471625182489782273)

### 🔌 Circuit Wiring & Hardware Schematic

Below is the verified hardware wiring layout featuring the ESP32 DevKit V1, SSD1306 OLED display, NeoPixel LED status ring, micro-servo drug delivery actuator, dual biomarker potentiometers, vitrimer breach interlock switch, pain override button, status LEDs, and buzzer alarm.

![Wokwi Hardware Circuit Schematic](figures/wokwi_circuit_diagram.png)

---

## 🚀 Key Architectural Moats (v4.0 Zero-Allocation)

To overcome the 512KB SRAM limitation of microcontroller SoCs and eliminate FreeRTOS execution jitter, BioSync-AI v4.0 introduces five core innovations:

1. **Zero Dynamic Allocation**: `malloc` and `free` are strictly prohibited. All static arenas are pre-allocated at boot, preventing heap fragmentation during continuous multi-week operation.
2. **HASQ (Hybrid Adaptive Surrogate-Quantization)**: Runs state-transition Jacobians in FP16 precision while executing non-linear residual layers in INT8 for sub-10ms inference.
3. **Core 1 Bare-Metal Pinning**: The AI inference kernel and Kalman filtering loop are pinned directly to Core 1 (APP_CPU) with interrupts disabled, avoiding FreeRTOS context-switching jitter (< 0.3 µs).
4. **PBPK Reduced Order Model (Digital Twin)**: Real-time 2-compartment pharmacokinetic differential equation solver predicting plasma and tissue drug concentrations.
5. **Vitrimer Hardware Interrupt Interlock**: Structural tear sensor mapped to dedicated hardware ISR (`BREACH_PIN` / GPIO 27). Structural breach triggers an immediate fail-closed valve shutdown in **< 2 µs**, completely bypassing software loops.

---

## 📌 Hardware Pin Mapping (ESP32 DevKit V1)

| Peripheral / Component | ESP32 GPIO Pin | Function |
| :--- | :--- | :--- |
| **Biosignal Sensor (ADC)** | `GPIO 4` | 12-bit Analog Biomarker Input (0 - 4095) |
| **Temperature Sensor (ADC)** | `GPIO 2` | Skin Surface Temperature Monitoring |
| **Vitrimer Tear Breach Switch** | `GPIO 27` | Hardware Interrupt Fail-Safe (`BREACH_PIN`) |
| **Pain Override Button** | `GPIO 26` | Manual Emergency Dosing Override |
| **Drug Actuator Servo** | `GPIO 14` | Microfluidic Micro-Valve Control |
| **NeoPixel RGB Ring (16 LEDs)** | `GPIO 5` | Visual Health Telemetry Ring |
| **SSD1306 OLED SDA** | `GPIO 21` | I2C Data Display Line |
| **SSD1306 OLED SCL** | `GPIO 22` | I2C Clock Display Line |
| **Piezo Alarm Buzzer** | `GPIO 25` | Acoustic Emergency Alert |
| **Micro-FL LED Indicator** | `GPIO 12` | Secure Weight Sync Pulse |

---

## 📊 Safety & Performance Validation

Verified using an automated 10,000-cycle Monte Carlo physiological stress test suite (`monte_carlo_safety_test.py`):

- **Fail-Open Count**: `0` / 10,000 cycles (**100.0% Safety Pass Rate**)
- **Mean Inference Latency**: `8.40 ms` (2,016,000 clock cycles @ 240 MHz)
- **P99 Inference Latency**: `9.21 ms` (orders of magnitude below the 300ms Watchdog threshold)
- **Execution Jitter**: `< 0.3 µs`

---

## 📂 Project Structure

```
.
├── sketch.ino                  # Main v4.0 ESP32 C++ Firmware
├── diagram.json                # Wokwi Breadboard & Component Wiring Schematic
├── libraries.txt               # Required Wokwi / Arduino IDE Dependencies
├── wokwi-project.txt           # Wokwi Project Metadata & Origin Link
├── figures/
│   ├── wokwi_circuit_diagram.png # Hardware Circuit Wiring Schematic Image
│   ├── fig3_biosignal_dynamics.png
│   ├── fig4_performance_metrics.png
│   └── fig7_monte_carlo_safety.png
├── scripts/
│   ├── verify_sketch.py        # Automated Firmware Verification Suite
│   ├── monte_carlo_safety_test.py # 10,000 Cycle Safety Stress Test
│   └── simulate_biobert_inference.py
├── data/                       # JSON Simulation Output Logs
└── README.md                   # Project Documentation
```

---

## 🛠️ How to Run

### Option A: Online Browser (Wokwi)
1. Click the [Wokwi Project Link](https://wokwi.com/projects/471625182489782273).
2. Click **Start Simulation**.
3. Observe the **8-page OLED telemetry dashboard** automatically cycling through live health metrics, Neural-ODE confidence scores, PBPK drug clearance curve, SHAP explainable features, and FDA compliance status.

### Option B: Local Arduino IDE / PlatformIO
1. Install **Adafruit GFX**, **Adafruit SSD1306**, **Adafruit NeoPixel**, and **ESP32Servo** libraries.
2. Select target board: `ESP32 DevModule` / `ESP32-S3 Dev Module` @ 240MHz.
3. Flash `sketch.ino` to your device and open Serial Monitor at `115200 baud`.

---

## 👥 Team: Runtime Slayers
- **Likith Palakurthi** (Team Lead & Embedded AI Firmware Architect)
- **B.Tech Computer Science & Engineering (Artificial Intelligence)**, Amrita School of AI, Coimbatore.

---
*Developed for the Shailesh Rao ARC30 Challenge showcase.*

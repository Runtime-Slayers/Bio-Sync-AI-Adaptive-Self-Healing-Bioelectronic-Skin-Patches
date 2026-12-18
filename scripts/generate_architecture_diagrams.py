"""Generate publication-grade BioSync-AI v4.0 Connection & CAD Layer Stack Diagrams."""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT, "figures")
os.makedirs(OUT_DIR, exist_ok=True)


def _box(ax, x, y, w, h, title, body, fc="#0f172a", ec="#22d3ee", title_color="#22d3ee", lw=1.6, title_fs=8.8, body_fs=7.3):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.06,rounding_size=0.28",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h - 0.25, title, ha="center", va="top",
            fontsize=title_fs, fontweight="bold", color=title_color, zorder=4)
    ax.text(x + w / 2, y + (h - 0.48) / 2, body, ha="center", va="center",
            fontsize=body_fs, color="#e2e8f0", linespacing=1.32, zorder=4)


def _arrow(ax, x1, y1, x2, y2, label="", color="#38bdf8", rad=0.0, ls="-", lw=1.6, label_offset=(0.0, 0.24)):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=5,head_width=3.2",
        color=color, linestyle=ls, linewidth=lw, zorder=5
    )
    ax.add_patch(arr)
    if label:
        mx = (x1 + x2) / 2 + label_offset[0]
        my = (y1 + y2) / 2 + label_offset[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=6.9,
                color=color, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.14", fc="#070b14", ec="none", alpha=0.92), zorder=6)


def generate_system_connection_diagram():
    fig, ax = plt.subplots(figsize=(16.0, 9.6), dpi=220)
    fig.patch.set_facecolor("#070b14")
    ax.set_facecolor("#070b14")
    ax.set_xlim(0, 25.0)
    ax.set_ylim(0, 14.5)
    ax.axis("off")

    ax.text(12.5, 14.1, "BioSync-AI v4.0 — End-to-End Hardware, Bare-Metal Dual-Core & Safety Connection Diagram",
            ha="center", va="top", fontsize=14, fontweight="bold", color="#f8fafc")
    ax.text(12.5, 13.55, "Zero-Malloc 167.35 KB Static Arena  |  Core 1 Deterministic RT (8.40 ms, <0.27 us Jitter)  |  GPIO 7 <2 us ISR Fail-Closed  |  TRL 3-4 Simulation & HIL",
            ha="center", va="top", fontsize=8.8, color="#94a3b8")

    # Left Column: Dermal Sensing & AFE
    _box(ax, 0.4, 9.6, 4.3, 2.7, "OECT 4x4 Dermal Sensor",
         "PEDOT:PSS ISF Transducer\n~26.7/z mV/dec @ 310 K\n12-bit ADC: ~0.806 mV/LSB",
         fc="#0f1d32", ec="#38bdf8", title_color="#38bdf8")

    _box(ax, 5.5, 9.6, 4.3, 2.7, "MCP6001 + 50.05 Hz LPF",
         "Unity Buffer (Z_in > 10 MOhm)\nBefore RC (10 kOhm, 0.318 uF)\nFixes -1000 mV -> <10 mV Droop",
         fc="#0f1d32", ec="#34d399", title_color="#34d399")

    # Vitrimer Safety Path
    _box(ax, 0.4, 5.7, 4.3, 2.8, "Vitrimer Strain Tripwire",
         "Dynamic CANs (R0 = 100 Ohm)\nTear Stress > 4.5 MPa\nPerimeter Groove -> Bus Riser",
         fc="#231426", ec="#fb7185", title_color="#fb7185")

    _box(ax, 5.5, 5.7, 4.3, 2.8, "45 kOhm Pull-Up -> GPIO 7",
         "Active-Low Hardware Trigger\nEMI Shielded (MCP6001_v4)\nZero OS Polling Delay",
         fc="#231426", ec="#fb7185", title_color="#fb7185")

    # Dual Power Subsystem (Bottom Left)
    _box(ax, 0.4, 1.4, 4.3, 3.1, "LiPo 3.7V 200mAh (0.74 Wh)",
         "Idle: 0.1386 W (5.34 hrs)\nHeavy Mixed: 0.402 W (1.84 hrs)\nWorst Peak Stall: 5.75 W",
         fc="#1c1917", ec="#fbbf24", title_color="#fbbf24")

    _box(ax, 5.5, 3.1, 4.3, 1.7, "AP2112K-3.3V LDO",
         "65 dB PSRR @ 1 kHz | Tj=93.74 C\nPowers MCU, OECT, MCP6001",
         fc="#1c1917", ec="#fbbf24", title_color="#fbbf24")

    _box(ax, 5.5, 1.0, 4.3, 1.7, "MT3608 5.0V Boost",
         "2.2 uH Inductor -> 150.0 kHz RHPZ\n48.85 mVpp -> Powers Micro-Servo",
         fc="#1c1917", ec="#fbbf24", title_color="#fbbf24")

    # Center Container: ESP32-S3 Dual-Core Architecture
    mcu_box = FancyBboxPatch((10.8, 1.0), 7.8, 11.75,
                             boxstyle="round,pad=0.1,rounding_size=0.35",
                             facecolor="#0b1324", edgecolor="#818cf8", linewidth=2.0, zorder=2)
    ax.add_patch(mcu_box)
    ax.text(14.7, 12.55, "ESP32-S3-WROOM-1 (240 MHz) — 167.35 KB Static Arena (0 malloc)",
            ha="center", va="top", fontsize=9.0, fontweight="bold", color="#a5b4fc", zorder=4)

    _box(ax, 11.2, 9.1, 7.0, 2.8, "CORE 1 (Bare-Metal Deterministic Real-Time)",
         "25 Hz Adaptive 1D Kalman (3900 -> 1399.95 EMI Cap)\nHASQ Neural-ODE (FP16 Jac + 212B INT8, 98.00%)\nFixed 2-Step Heun (8.40 ms, <0.27 us Jitter)",
         fc="#111c36", ec="#22d3ee", title_color="#22d3ee")

    _box(ax, 11.2, 5.5, 7.0, 2.8, "CORE 1 PBPK + IRAM_ATTR Safety Interlock",
         "2-Comp PBPK (C_cent, C_periph) | 10 s (250-Step) Lookahead\nTissue Cap: >3.80 mg/L Valve Reduction (3236/3236)\nonBreachISR() -> <2 us (max 1.63 us) PWM Zero",
         fc="#1b142c", ec="#fb7185", title_color="#fb7185")

    _box(ax, 11.2, 1.35, 7.0, 3.3, "CORE 0 (Parallel Comms, Telemetry & Micro-FedAvg)",
         "400 kHz I2C OLED (238.94 ns Rise Time, adcToCelsius)\nMicro-FedAvg DP (eps=0.50, 0.25 Clip, Trimmed Mean)\nResists 20% Byzantine Poisoning (Cos +0.8139)\nAsync BLE/Wi-Fi + FastAPI/SSE Telemetry",
         fc="#102124", ec="#34d399", title_color="#34d399")

    # Right Column: Actuation, CAD Safety & External Stack
    _box(ax, 20.1, 8.9, 4.4, 3.4, "Microfluidic Valve & Spring",
         "SG90 Cam + FailClosed_Spring_v4\nMDP: 0 / 40 / 100 / 160 deg\nA_max=0.012 mm2 -> 8.62 uL/min\nRe=0.604 (Laminar <1) | Hard 0-Stop",
         fc="#0f1d32", ec="#38bdf8", title_color="#38bdf8")

    _box(ax, 20.1, 5.1, 4.4, 3.0, "OLED, NeoPixel & Pain Btn",
         "SSD1306 I2C (Pins 8/9) Safe\nSafe LEDs {15..18, 21} (No 35-37)\nTANK_EMPTY Hard Lock (No Refill)",
         fc="#111c2b", ec="#a78bfa", title_color="#a78bfa")

    _box(ax, 20.1, 1.2, 4.4, 3.2, "Cloud / Companion Stack",
         "1,024-Ch BioSync-Matrix (PCA-12)\nLangGraph FHIR JSON Alert Bus\nFastAPI + OpenAPI + Vercel App\n10-Client FL Coordinator",
         fc="#0d1f1d", ec="#34d399", title_color="#34d399")

    # Clean Non-Overlapping Connections
    _arrow(ax, 4.76, 10.95, 5.44, 10.95, "mV", "#38bdf8")
    _arrow(ax, 9.86, 10.95, 11.14, 10.6, "GPIO 4 ADC", "#34d399", label_offset=(0, 0.25))
    _arrow(ax, 4.76, 7.1, 5.44, 7.1, "R > R0", "#fb7185")
    _arrow(ax, 9.86, 7.1, 11.14, 6.9, "<2 us ISR", "#fb7185", label_offset=(0, 0.28))
    _arrow(ax, 4.76, 3.4, 5.44, 3.9, "3.7V", "#fbbf24")
    _arrow(ax, 4.76, 2.3, 5.44, 1.85, "3.7V", "#fbbf24", label_offset=(0, -0.25))
    _arrow(ax, 9.86, 3.95, 10.75, 3.95, "3.3V", "#fbbf24")
    _arrow(ax, 18.26, 7.1, 20.04, 10.0, "GPIO 13 PWM", "#fb7185", label_offset=(-0.05, 0.28))
    _arrow(ax, 18.26, 10.5, 20.04, 10.9, "MDP Angle", "#38bdf8")
    _arrow(ax, 18.26, 3.4, 20.04, 6.4, "I2C 400kHz", "#a78bfa", label_offset=(0, 0.26))
    _arrow(ax, 18.26, 2.5, 20.04, 2.6, "DP Deltas/SSE", "#34d399")
    _arrow(ax, 14.7, 9.04, 14.7, 8.36, "", "#22d3ee")
    _arrow(ax, 14.7, 5.44, 14.7, 4.71, "IPC", "#34d399", ls="--", label_offset=(0.35, 0.0))

    # Dedicated Perimeter Routing for 5V Boost Rail (avoiding center boxes completely)
    ax.plot([7.65, 7.65, 19.35, 19.35], [0.94, 0.42, 0.42, 9.4], color="#fbbf24", linestyle="--", linewidth=1.6, zorder=5)
    _arrow(ax, 19.35, 9.4, 20.04, 9.4, "", "#fbbf24", ls="--", lw=1.6)
    ax.text(14.0, 0.56, "Dedicated 5.0V MT3608 Boost Power Bus (2.2 uH -> Servo Rail)",
            ha="center", va="center", fontsize=7.2, fontweight="bold", color="#fbbf24",
            bbox=dict(boxstyle="round,pad=0.14", fc="#070b14", ec="none"))

    out = os.path.join(OUT_DIR, "system_connection_diagram.png")
    fig.savefig(out, bbox_inches="tight", facecolor="#070b14", dpi=220)
    plt.close(fig)
    print("Wrote", out)


def generate_cad_layer_stack_diagram():
    fig, ax = plt.subplots(figsize=(16.5, 10.2), dpi=220)
    fig.patch.set_facecolor("#070b14")
    ax.set_facecolor("#070b14")
    ax.set_xlim(0, 24.5)
    ax.set_ylim(0, 14.0)
    ax.axis("off")

    ax.text(12.25, 13.65, "BioSync-AI v4.0 — 23-Solid Build123d CAD Layer Stack & Software Architecture Mapping",
            ha="center", va="top", fontsize=14, fontweight="bold", color="#f8fafc")
    ax.text(12.25, 13.12, "62.0 x 44.0 x 14.2 mm Envelope  |  20,697.9721 mm3 Total Volume  |  0 Colliding Pairs (gemcad_check_step Passed)  |  1 Connected Assembly",
            ha="center", va="top", fontsize=8.8, color="#94a3b8")

    # Column Headers
    ax.text(2.4, 12.45, "Z-Height (mm)", ha="center", fontsize=9.5, fontweight="bold", color="#fbbf24")
    ax.text(8.2, 12.45, "CAD Physical Layer (23 Solids)", ha="center", fontsize=9.5, fontweight="bold", color="#22d3ee")
    ax.text(15.0, 12.45, "Electrical / Fluid Bus", ha="center", fontsize=9.5, fontweight="bold", color="#34d399")
    ax.text(21.1, 12.45, "Firmware / Software Binding", ha="center", fontsize=9.5, fontweight="bold", color="#a78bfa")

    layers = [
        ("Z = 1.4 .. 14.2 mm", "Outer Shell Layer",
         "Medical Protective Shell + 4x M2 Screws", "4x M2 Standoffs | Top Sensor & Screen Cutouts",
         "M2 Fastener Boss Clamping", "62.0 x 44.0 x 14.2 mm Envelope",
         "Build123d STEP & STL Model", "Cycles Hero/Exploded/Cutaway Renders", "#1e293b", "#94a3b8"),
        ("Z = 6.2 .. 13.8 mm", "UI & Override Layer",
         "SSD1306 OLED + 16-LED Ring + Pain Button", "Display Glass + Visual Alarm + Manual Override",
         "400 kHz I2C Bus (238.94 ns)", "Safe GPIOs {15..18, 21} (Avoids 35-37)",
         "Core 0 Display Task", "adcToCelsius(32..42C) + Ring Init", "#1c1936", "#a78bfa"),
        ("Z = 3.6 .. 11.4 mm", "Actuation Interlock",
         "SG90 Micro-Servo + FailClosed_Spring_Collar_v4", "Rotary Pinch Cam + Positive 0-deg Hard Stop",
         "5.0V MT3608 Boost (2.2 uH)", "GPIO 13 PWM | 150.01 kHz RHPZ Margin",
         "MDP Valve Policy (0/40/100/160)", "<2 us ISR Locks 0-deg Unconditionally", "#17253b", "#38bdf8"),
        ("Z = 6.2 .. 8.8 mm", "Compute & EMI Shield",
         "ESP32-S3 Module + MCP6001_Core1_EMI_Shield_v4", "Dual-Core SoC + Grounded Analog Fence",
         "3.3V AP2112K LDO (65 dB PSRR)", "MCP6001 Buffer + 50.05 Hz Post-RC LPF",
         "Core 1 Static Arena (167.35 KB)", "HASQ FP16/INT8 Heun + 10s PBPK Twin", "#0f292e", "#22d3ee"),
        ("Z = 4.6 .. 6.2 mm", "Backplane PCB",
         "Carrier_PCB_4Layer_FlexRigid (54 x 36 mm)", "Split Analog/Digital Planes + Cam Slot",
         "6.2 x 6.2 mm Shaft Clearance", "Low-Impedance Star Ground Return",
         "v4.0 Safe Pinout Verification", "Trace Coupling Eliminated", "#0d291d", "#34d399"),
        ("Z = 0.2 .. 4.6 mm", "Fluidics & Battery",
         "Microfluidic Cartridge + Compliance_Cap_v4 + LiPo", "RES_X=-17.5 R=6.8 mm + 0.74 Wh Pouch",
         "Laminar 8.62 uL/min @ 160 deg", "Re = 0.60428 | 1.84 h Mixed / 5.34 h Idle",
         "Hagen-Poiseuille Solver + Twin", "TANK_EMPTY Hard Lock (No Auto-Refill)", "#162436", "#60a5fa"),
        ("Z = 0.0 .. 4.6 mm", "Dermal & Tear Tripwire",
         "Vitrimer Substrate + Groove + Tripwire_Bus_v4 + OECT", "4x4 PEDOT:PSS Wells + Perimeter Strain Groove",
         "Nernst ~26.7/z mV/dec @ 310 K", "45 kOhm Pull-Up -> GPIO 7 Falling Edge",
         "OECTTransducer + Vitrimer Model", "onBreachISR() 10,000/10,000 Pass", "#261526", "#fb7185"),
    ]

    y0 = 10.65
    dy = 1.56
    for idx, (z_t, z_b, c_t, c_b, e_t, e_b, s_t, s_b, fc, ec) in enumerate(layers):
        y = y0 - idx * dy
        _box(ax, 0.4, y, 3.9, 1.32, z_t, z_b, fc=fc, ec="#fbbf24", title_color="#fbbf24", lw=1.2, title_fs=8.5, body_fs=7.1)
        _box(ax, 4.9, y, 6.6, 1.32, c_t, c_b, fc=fc, ec=ec, title_color=ec, lw=1.4, title_fs=8.2, body_fs=7.1)
        _box(ax, 12.1, y, 5.8, 1.32, e_t, e_b, fc=fc, ec="#34d399", title_color="#34d399", lw=1.2, title_fs=8.2, body_fs=7.1)
        _box(ax, 18.5, y, 5.6, 1.32, s_t, s_b, fc=fc, ec="#a78bfa", title_color="#a78bfa", lw=1.2, title_fs=8.2, body_fs=7.1)
        _arrow(ax, 4.38, y + 0.66, 4.82, y + 0.66, "", "#fbbf24", lw=1.3)
        _arrow(ax, 11.58, y + 0.66, 12.02, y + 0.66, "", "#34d399", lw=1.3)
        _arrow(ax, 17.98, y + 0.66, 18.42, y + 0.66, "", "#a78bfa", lw=1.3)

    out = os.path.join(OUT_DIR, "cad_layer_stack_diagram.png")
    fig.savefig(out, bbox_inches="tight", facecolor="#070b14", dpi=220)
    plt.close(fig)
    print("Wrote", out)


if __name__ == "__main__":
    generate_system_connection_diagram()
    generate_cad_layer_stack_diagram()

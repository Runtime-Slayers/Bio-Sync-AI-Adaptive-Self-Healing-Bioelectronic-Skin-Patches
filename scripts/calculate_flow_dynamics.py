"""Hagen-Poiseuille Microfluidic Valve Flow & Laminar Reynolds Verification."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from biosync.digital_twin import MicrofluidicValve


def main():
    fig_dir = ROOT / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    valve = MicrofluidicValve()
    angles = np.linspace(0.0, 180.0, 500)
    area_mm2 = np.array([valve.area_mm2(a) for a in angles])
    flow_ul_min = np.array([valve.flow_ul_per_min(a) for a in angles])
    re_vals = np.array([valve.reynolds_number(a) for a in angles])

    fig, ax1 = plt.subplots(figsize=(8.5, 5.5))
    ax1.set_xlabel("Servo Angle (Degrees)")
    ax1.set_ylabel("Valve Area $A_{valve}$ (mm$^2$)", color="tab:red")
    ax1.plot(angles, area_mm2, color="tab:red", linewidth=2, label="Valve Area (mm$^2$)")
    ax1.tick_params(axis="y", labelcolor="tab:red")

    ax2 = ax1.twinx()
    ax2.set_ylabel("Volumetric Flow Rate $Q_{drug}$ ($\\mu$L/min)", color="tab:blue")
    ax2.plot(angles, flow_ul_min, color="tab:blue", linewidth=2, linestyle="--", label="Flow Rate ($\\mu$L/min)")
    ax2.tick_params(axis="y", labelcolor="tab:blue")

    plt.title(f"Hagen-Poiseuille Microfluidic Flow (Max Re={re_vals.max():.3f}, Laminar < 1)")
    plt.grid(True, alpha=0.3)
    fig.tight_layout()
    out_path = fig_dir / "flow_dynamics.png"
    plt.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Saved {out_path} | Max Q={flow_ul_min.max():.2f} uL/min | Max Re={re_vals.max():.4f}")


if __name__ == "__main__":
    main()

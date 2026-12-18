"""Generate synthetic physiological CSV datasets (path-safe from any CWD)."""

import csv
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def save_csv(filepath: Path, header, col1, col2):
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with filepath.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for c1, c2 in zip(col1, col2):
            writer.writerow([c1, c2])


def generate_datasets():
    data_dir = ROOT / "data"
    rng = np.random.default_rng(42)
    t = np.linspace(0, 10, 1000)

    drift_a = np.cumsum(rng.normal(0, 0.015, 1000))
    bio_a = np.clip(1.0 + drift_a + rng.normal(0, 0.05, 1000), 0.5, 1.4)
    save_csv(data_dir / "stable_state.csv", ["Time(h)", "BioSignal(a.u.)"], t, bio_a)

    drift_b = np.cumsum(rng.normal(0, 0.02, 1000))
    bio_b = np.clip(
        1.0 + drift_b + rng.normal(0, 0.05, 1000) + np.where(t > 3, 0.3 * (t - 3), 0) + np.where(t > 5, -0.4 * (t - 5), 0),
        0.5,
        2.2,
    )
    save_csv(data_dir / "mild_inflammation.csv", ["Time(h)", "BioSignal(a.u.)"], t, bio_b)

    drift_c = np.cumsum(rng.normal(0, 0.03, 1000))
    bio_c = np.clip(
        1.0
        + drift_c
        + rng.normal(0, 0.08, 1000)
        + np.where(t > 1, 0.5 * np.exp(0.5 * (t - 1)) - 0.5, 0)
        + np.where(t > 2.5, -0.6 * np.exp(0.4 * (t - 2.5)) + 0.6, 0),
        0.5,
        3.8,
    )
    save_csv(data_dir / "high_infection.csv", ["Time(h)", "BioSignal(a.u.)"], t, bio_c)

    bio_load = np.linspace(0, 4095, 1000)
    angle = np.zeros_like(bio_load)
    for i, bl in enumerate(bio_load):
        if bl < 1500:
            angle[i] = 0.0
        elif bl < 3000:
            raw_angle = 20.0 + (bl - 1500.0) * (120.0 - 20.0) / (3000.0 - 1500.0)
            angle[i] = np.round(raw_angle / 2.0) * 2.0
        else:
            angle[i] = 160.0
    angle = np.clip(angle + rng.normal(0, 0.5, 1000), 0, 180)
    save_csv(data_dir / "servo_response.csv", ["BioLoad(ADC)", "ServoAngle(deg)"], bio_load, angle)
    print(f"Synthetic datasets generated in {data_dir}")


if __name__ == "__main__":
    generate_datasets()

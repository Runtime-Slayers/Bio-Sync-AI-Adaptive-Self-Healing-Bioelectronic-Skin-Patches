"""Real INT8 BioSyncNet-Tiny Edge Inference Verification (No Hardcoded Overrides)."""

from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import numpy as np

from biosync.edge_ai import (
    CLASS_NAMES,
    FEATURE_NAMES,
    BioSyncNetTiny,
    extract_window_features,
    generate_physiological_windows,
)


def main():
    X_raw, y = generate_physiological_windows(n_samples=2000, window_size=128, seed=42)
    X_feat = np.array([extract_window_features(w) for w in X_raw], dtype=np.float32)
    split = int(0.8 * len(y))

    model = BioSyncNetTiny(seed=42)
    model.fit(X_feat[:split], y[:split], epochs=150, lr=0.02, batch_size=64, seed=42)

    preds, _ = model.predict_batch_int8(X_feat[split:])
    acc = float(np.mean(preds == y[split:]))

    print("BioSync-AI Edge Inference (Real INT8 Quantized Weights, 212 Bytes)")
    print("-" * 68)
    print(f"Held-out INT8 Test Accuracy: {acc * 100:.2f}% ({len(preds)} windows)\n")

    rng = np.random.default_rng(7)
    cases = [
        ("Homeostasis", rng.normal(850.0, 40.0, 128)),
        ("Mild Inflammation", rng.normal(2250.0, 75.0, 128)),
        ("High Infection", rng.normal(3380.0, 95.0, 128)),
        ("Critical Failure", rng.normal(3940.0, 65.0, 128)),
    ]
    for name, buf in cases:
        t0 = time.perf_counter()
        feat = extract_window_features(np.clip(buf, 0, 4095))
        res = model.infer_int8(feat)
        lat_ms = (time.perf_counter() - t0) * 1000.0
        top_feat = FEATURE_NAMES[int(np.argmax(res.feature_importance))]
        print(f"Scenario: {name:<20} | ADC Avg: {np.mean(buf):.0f}")
        print(f"  -> INT8 Prediction : {CLASS_NAMES[res.predicted_class]}")
        print(f"  -> Confidence      : {res.confidence * 100:.1f}%")
        print(f"  -> Top XAI Feature : {top_feat} ({res.feature_importance.max() * 100:.1f}%)")
        print(f"  -> Python Sim Time : {lat_ms:.3f} ms\n")


if __name__ == "__main__":
    main()

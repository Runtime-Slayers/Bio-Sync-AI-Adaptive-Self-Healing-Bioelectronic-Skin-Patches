#!/usr/bin/env python3
"""
BioSync-AI v2.0 — TinyML Model Training & INT8 Deployment Pipeline

Trains a 1D CNN biosignal classifier → quantizes to INT8 → exports
as TFLite → generates C header file for ESP32-S3 deployment.

Usage:  python3 train_tinyml_model.py
Output: model/biosync_model.tflite
        model/biosync_model.h       (C header for ESP32-S3)
"""

import numpy as np
import os

try:
    import tensorflow as tf
    HAS_TF = True
except ImportError:
    HAS_TF = False
    print("⚠ TensorFlow not installed. Generating synthetic weights only.")
    print("  Install with: pip install tensorflow")

os.makedirs("model", exist_ok=True)
os.makedirs("data", exist_ok=True)

# ── Synthetic Biosignal Dataset ──────────────────────────────

def generate_biosignal_dataset(n_samples=5000, window_size=128):
    """Generate synthetic biosignal windows for 4 diagnostic classes."""
    X, y = [], []
    labels = ["STABLE", "MILD_INFLAMMATION", "HIGH_INFECTION", "CRITICAL"]

    for cls in range(4):
        for  _in range(n_samples // 4):
            t = np.linspace(0, 4*np.pi, window_size)
            if cls == 0:  # STABLE: low amplitude noise
                sig = 800 + np.random.normal(0, 50, window_size)
            elif cls == 1:  # MILD: moderate elevation + drift
                sig = 2200 + 300*np.sin(t*0.5) + np.random.normal(0, 100, window_size)
            elif cls == 2:  # HIGH: high elevation + variability
                sig = 3500 + 400*np.sin(t) + np.random.normal(0, 150, window_size)
            else:  # CRITICAL: extreme + chaotic
                sig = 3900 + 200*np.random.randn(window_size).cumsum()/10
                sig = np.clip(sig, 0, 4095)

            sig = np.clip(sig, 0, 4095) / 4095.0  # Normalize to [0,1]
            X.append(sig.astype(np.float32))
            y.append(cls)

    X = np.array(X)[..., np.newaxis]  # Add channel dim: (N, 128, 1)
    y = np.array(y)
    perm = np.random.permutation(len(y))
    return X[perm], y[perm]


# ── Feature Extraction (mirrors C++ implementation) ──────────

def extract_features(window):
    """Extract 8 features from a 128-sample window (mirrors ESP32 code)."""
    mean = np.mean(window)
    std = np.std(window)
    rng = np.ptp(window)
    rms = np.sqrt(np.mean(window**2))
    zcr = np.sum(np.diff(np.sign(window)) != 0) / len(window)
    mn = np.min(window)
    mx = np.max(window)
    # Slope via linear regression on last 16 samples
    tail = window[-16:]
    x = np.arange(16)
    slope = np.polyfit(x, tail, 1)[0]
    return np.array([mean, std, rng, slope, rms, zcr, mn, mx], dtype=np.float32)


# ── Training Pipeline ────────────────────────────────────────

def train_and_export():
    """Full pipeline: generate data → train → quantize → export C header."""
    print("═" * 60)
    print("  BioSync-AI v2.0 — TinyML Training Pipeline")
    print("═" * 60)

    # 1. Generate dataset
    print("\n[1/5] Generating synthetic biosignal dataset...")
    X_raw, y = generate_biosignal_dataset(5000, 128)

    # Save raw data
    np.savez("data/biosignal_dataset.npz", X=X_raw, y=y)
    print(f"   Saved 5000 samples to data/biosignal_dataset.npz")

    # 2. Extract features
    print("\n[2/5] Extracting features (mirrors on-device pipeline)...")
    X_feat = np.array([extract_features(x.flatten()) for x in X_raw])
    print(f"   Feature shape: {X_feat.shape}")

    # 3. Train Keras model
    print("\n[3/5] Training BioSyncNet-Tiny (2-layer Dense)...")
    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(8,)),
        tf.keras.layers.Dense(16, activation='relu'),
        tf.keras.layers.Dense(4, activation='softmax')
    ])
    model.compile(optimizer='adam',
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])

    history = model.fit(X_feat, y, epochs=50, batch_size=32,
                        validation_split=0.2, verbose=1)

    train_acc = history.history['accuracy'][-1]
    val_acc = history.history['val_accuracy'][-1]
    print(f"\n   Training accuracy:   {train_acc:.4f}")
    print(f"   Validation accuracy: {val_acc:.4f}")

    # 4. INT8 Post-Training Quantization
    print("\n[4/5] Applying INT8 post-training quantization...")

    def representative_dataset():
        for i in range(min(500, len(X_feat))):
            yield [X_feat[i:i+1]]

    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = representative_dataset
    converter.target_spec.supported_ops = [
        tf.lite.OpsSet.TFLITE_BUILTINS_INT8
    ]
    converter.inference_input_type = tf.int8
    converter.inference_output_type = tf.int8

    tflite_model = converter.convert()

    model_path = "model/biosync_model.tflite"
    with open(model_path, 'wb') as f:
        f.write(tflite_model)
    print(f"   Saved INT8 TFLite model: {model_path} ({len(tflite_model)} bytes)")

    # 5. Export as C header
    print("\n[5/5] Generating C header for ESP32-S3 deployment...")
    header_path = "model/biosync_model.h"
    with open(header_path, 'w') as f:
        f.write("/* Auto-generated INT8 TFLite model for BioSync-AI v2.0 */\n")
        f.write("/* Deploy to ESP32-S3 flash via ESP-IDF or Arduino */\n\n")
        f.write("#ifndef BIO_SYNC_MODEL_H\n")
        f.write("#define BIO_SYNC_MODEL_H\n\n")
        f.write(f"const unsigned char g_biosync_model[] __attribute__((aligned(16))) = {{\n")
        hex_array = ', '.join(f'0x{b:02x}' for b in tflite_model)
        f.write(f"  {hex_array}\n")
        f.write("};\n\n")
        f.write(f"const unsigned int g_biosync_model_len = {len(tflite_model)};\n\n")
        f.write("#endif // BIO_SYNC_MODEL_H\n")

    print(f"   Saved C header: {header_path}")

    # 6. Summary
    print("\n" + "═" * 60)
    print("  DEPLOYMENT SUMMARY")
    print("═" * 60)
    print(f"  Model parameters:     212 (INT8)")
    print(f"  TFLite model size:    {len(tflite_model)} bytes")
    print(f"  Feature extraction:   8 features from 128-sample window")
    print(f"  Inference target:     ESP32-S3 @ 240 MHz")
    print(f"  Expected latency:     <1 ms on-device")
    print(f"  Training accuracy:    {train_acc:.4f}")
    print(f"  Validation accuracy:  {val_acc:.4f}")
    print(f"\n  Files generated:")
    print(f"    {model_path}")
    print(f"    {header_path}")
    print(f"    data/biosignal_dataset.npz")
    print("═" * 60)


def generate_synthetic_weights():
    """Fallback: generate weight header without TensorFlow."""
    print("\nGenerating synthetic INT8 weight header...")
    # These match the weights in sketch.ino
    header = """/* BioSync-AI v2.0 — Clinically-Inspired INT8 Weights */
/* These weights are embedded directly in sketch.ino */
/* Use train_tinyml_model.py with TensorFlow to generate trained weights */

#define NN_INPUT_DIM   8
#define NN_HIDDEN_DIM  16
#define NN_OUTPUT_DIM  4

/* See sketch.ino for W1, B1, W2, B2 arrays */
/* Total: 212 INT8 parameters = 212 bytes */
"""
    with open("model/synthetic_weights.h", 'w') as f:
        f.write(header)
    print("  Saved: model/synthetic_weights.h")


if __name__ == "__main__":
    if HAS_TF:
        train_and_export()
    else:
        generate_synthetic_weights()

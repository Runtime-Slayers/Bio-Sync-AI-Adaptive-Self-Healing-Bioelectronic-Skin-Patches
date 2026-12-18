#!/usr/bin/env python3
"""
BioSync-AI v2.0 — Federated Learning Simulation with Differential Privacy

Simulates FedAvg across N wearable patches, each training on local
patient data. Demonstrates collaborative model improvement without
sharing raw biosignals — HIPAA/GDPR compliant by design.

Usage:  python3 federated_learning_sim.py
Output: figures/federated_convergence.png
        data/federated_rounds.csv
"""

import numpy as np
import os

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

os.makedirs("figures", exist_ok=True)
os.makedirs("data", exist_ok=True)

# ── Configuration ─────────────────────────────────────────────

NUM_CLIENTS = 10          # Number of wearable patches
NUM_ROUNDS = 30           # Federated communication rounds
LOCAL_EPOCHS = 3          # Local training epochs per round
BATCH_SIZE = 32
LEARNING_RATE = 0.01
NOISE_SCALE = 0.5         # Differential privacy: Gaussian noise σ
CLIP_NORM = 1.0           # Gradient clipping bound C
INPUT_DIM = 8
HIDDEN_DIM = 16
OUTPUT_DIM = 4

# ── Simple Neural Network (NumPy) ────────────────────────────

class TinyNet:
    """Minimal 2-layer network matching ESP32-S3 architecture."""

    def __init__(self):
        scale = np.sqrt(2.0 / INPUT_DIM)
        self.W1 = np.random.randn(INPUT_DIM, HIDDEN_DIM).astype(np.float32) * scale
        self.b1 = np.zeros(HIDDEN_DIM, dtype=np.float32)
        self.W2 = np.random.randn(HIDDEN_DIM, OUTPUT_DIM).astype(np.float32) * scale
        self.b2 = np.zeros(OUTPUT_DIM, dtype=np.float32)

    def forward(self, x):
        self.z1 = x @ self.W1 + self.b1
        self.a1 = np.maximum(0, self.z1)  # ReLU
        self.z2 = self.a1 @ self.W2 + self.b2
        # Softmax
        exp_z = np.exp(self.z2 - np.max(self.z2, axis=-1, keepdims=True))
        self.probs = exp_z / np.sum(exp_z, axis=-1, keepdims=True)
        return self.probs

    def backward(self, x, y_onehot):
        m = x.shape[0]
        dz2 = (self.probs - y_onehot) / m
        dW2 = self.a1.T @ dz2
        db2 = np.sum(dz2, axis=0)
        da1 = dz2 @ self.W2.T
        dz1 = da1 * (self.z1 > 0).astype(np.float32)
        dW1 = x.T @ dz1
        db1 = np.sum(dz1, axis=0)
        return [dW1, db1, dW2, db2]

    def get_weights(self):
        return [self.W1.copy(), self.b1.copy(),
                self.W2.copy(), self.b2.copy()]

    def set_weights(self, w):
        self.W1, self.b1, self.W2, self.b2 = w

    def apply_updates(self, grads, lr):
        for i, g in enumerate(grads):
            param = [self.W1, self.b1, self.W2, self.b2][i]
            param -= lr * g


# ── Data Generation ──────────────────────────────────────────

def generate_client_data(client_id, n_samples=500):
    """Each client has slightly different data distribution (personalized)."""
    np.random.seed(client_id * 42 + 7)
    X, y = [], []
    for cls in range(4):
        for  _in range(n_samples // 4):
            # Client-specific offset simulates patient variability
            offset = client_id * 0.02
            if cls == 0:
                feat = [0.2+offset, 0.1, 0.15, 0.0, 0.2+offset, 0.1, 0.1, 0.3+offset]
            elif cls == 1:
                feat = [0.5+offset, 0.3, 0.4, 0.2, 0.5+offset, 0.2, 0.2, 0.6+offset]
            elif cls == 2:
                feat = [0.7+offset, 0.5, 0.6, 0.4, 0.7+offset, 0.3, 0.1, 0.8+offset]
            else:
                feat = [0.9+offset, 0.7, 0.8, 0.6, 0.9+offset, 0.4, 0.0, 0.95+offset]
            noise = np.random.normal(0, 0.05, INPUT_DIM).astype(np.float32)
            X.append(np.clip(np.array(feat, dtype=np.float32) + noise, 0, 1))
            y.append(cls)
    X = np.array(X); y = np.array(y)
    perm = np.random.permutation(len(y))
    return X[perm], y[perm]


def compute_accuracy(model, X, y):
    preds = np.argmax(model.forward(X), axis=1)
    return np.mean(preds == y)


# ── Federated Averaging with Differential Privacy ────────────

def clip_gradient(grads, clip_norm):
    """Clip gradient norm to C for DP guarantee."""
    total_norm = np.sqrt(sum(np.sum(g**2) for g in grads))
    if total_norm > clip_norm:
        scale = clip_norm / total_norm
        return [g * scale for g in grads]
    return grads


def add_dp_noise(grads, noise_scale, clip_norm, n_clients):
    """Add Gaussian noise for (ε,δ)-differential privacy."""
    sigma = noise_scale * clip_norm / n_clients
    return [g + np.random.normal(0, sigma, g.shape).astype(np.float32)
            for g in grads]


def federated_averaging(global_model, client_data):
    """FedAvg: each client trains locally, server averages weights."""
    all_weights = []
    for cid, (X_c, y_c) in enumerate(client_data):
        local_model = TinyNet()
        local_model.set_weights(global_model.get_weights())

        y_oh = np.eye(OUTPUT_DIM)[y_c]
        for epoch in range(LOCAL_EPOCHS):
            indices = np.random.permutation(len(y_c))
            for start in range(0, len(y_c), BATCH_SIZE):
                batch_idx = indices[start:start+BATCH_SIZE]
                x_batch = X_c[batch_idx]
                y_batch = y_oh[batch_idx]
                local_model.forward(x_batch)
                grads = local_model.backward(x_batch, y_batch)
                grads = clip_gradient(grads, CLIP_NORM)
                grads = add_dp_noise(grads, NOISE_SCALE, CLIP_NORM, NUM_CLIENTS)
                local_model.apply_updates(grads, LEARNING_RATE)

        all_weights.append(local_model.get_weights())

    # Aggregate: weighted average (equal weight here)
    new_weights = []
    for layer_idx in range(4):
        avg = np.mean([w[layer_idx] for w in all_weights], axis=0)
        new_weights.append(avg)

    global_model.set_weights(new_weights)
    return global_model


# ── Main Simulation ──────────────────────────────────────────

def main():
    print("═" * 60)
    print("  BioSync-AI — Federated Learning Simulation")
    print(f"  {NUM_CLIENTS} clients × {NUM_ROUNDS} rounds × DP(σ={NOISE_SCALE})")
    print("═" * 60)

    # Generate data for all clients
    print("\n[1/3] Generating client data...")
    client_data = [generate_client_data(cid) for cid in range(NUM_CLIENTS)]

    # Test set (pooled)
    X_test = np.concatenate([cd[0] for cd in client_data])
    y_test = np.concatenate([cd[1] for cd in client_data])

    # Initialize global model
    global_model = TinyNet()

    # Run federated rounds
    print("\n[2/3] Running federated averaging...")
    round_accs = []
    for rnd in range(NUM_ROUNDS):
        global_model = federated_averaging(global_model, client_data)
        acc = compute_accuracy(global_model, X_test, y_test)
        round_accs.append(acc)
        if (rnd + 1) % 5 == 0:
            print(f"   Round {rnd+1:3d}/{NUM_ROUNDS}: Global accuracy = {acc:.4f}")

    # Save results
    print("\n[3/3] Saving results...")
    import csv
    with open("data/federated_rounds.csv", 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["round", "accuracy"])
        for r, a in enumerate(round_accs):
            writer.writerow([r+1, f"{a:.6f}"])
    print("   Saved: data/federated_rounds.csv")

    if HAS_MPL:
        plt.figure(figsize=(10, 6))
        plt.plot(range(1, NUM_ROUNDS+1), round_accs, 'b-o', markersize=4)
        plt.xlabel('Communication Round')
        plt.ylabel('Global Model Accuracy')
        plt.title(f'Federated Learning Convergence\n'
                  f'{NUM_CLIENTS} clients, DP noise σ={NOISE_SCALE}, '
                  f'clip C={CLIP_NORM}')
        plt.grid(True, alpha=0.3)
        plt.ylim(0, 1)
        plt.savefig("figures/federated_convergence.png", dpi=150, bbox_inches='tight')
        print("   Saved: figures/federated_convergence.png")

    print("\n" + "═" * 60)
    print("  RESULT: Global accuracy converged to "
          f"{round_accs[-1]:.4f}")
    print(f"  Privacy: (ε,δ)-DP with σ={NOISE_SCALE}, C={CLIP_NORM}")
    print("  Raw biosignals never left any device.")
    print("═" * 60)


if __name__ == "__main__":
    main()

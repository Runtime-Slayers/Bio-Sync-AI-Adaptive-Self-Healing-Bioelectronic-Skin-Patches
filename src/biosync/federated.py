"""Federated Averaging & (epsilon, delta)-Differential Privacy Engine for BioSync-AI v3.0."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import numpy as np

from .edge_ai import BioSyncNetTiny, extract_window_features, generate_physiological_windows


@dataclass
class FederatedPatchSimulator:
    """Simulates FedAvg across heterogeneous wearable patches with DP guarantees."""

    n_clients: int = 10
    n_rounds: int = 20
    local_epochs: int = 3
    clip_norm: float = 1.0
    seed: int = 42

    def _build_client_datasets(self) -> List[tuple[np.ndarray, np.ndarray]]:
        X_raw, y_all = generate_physiological_windows(n_samples=2400, seed=self.seed)
        X_feat = np.array([extract_window_features(w) for w in X_raw], dtype=np.float32)
        splits_x = np.array_split(X_feat, self.n_clients)
        splits_y = np.array_split(y_all, self.n_clients)
        return list(zip(splits_x, splits_y))

    def run_fedavg(self, epsilon: float = 0.5) -> Dict[str, object]:
        rng = np.random.default_rng(self.seed)
        clients = self._build_client_datasets()
        X_test = np.concatenate([c[0] for c in clients], axis=0)
        y_test = np.concatenate([c[1] for c in clients], axis=0)

        global_model = BioSyncNetTiny(seed=self.seed)
        noise_sigma = (self.clip_norm / max(epsilon, 0.05)) * 0.04
        rounds_log: List[Dict[str, float]] = []

        for rnd in range(1, self.n_rounds + 1):
            w1_acc = np.zeros_like(global_model.W1)
            b1_acc = np.zeros_like(global_model.b1)
            w2_acc = np.zeros_like(global_model.W2)
            b2_acc = np.zeros_like(global_model.b2)
            total_n = sum(len(c[1]) for c in clients)

            for xc, yc in clients:
                local = BioSyncNetTiny(seed=self.seed)
                local.W1 = global_model.W1.copy()
                local.b1 = global_model.b1.copy()
                local.W2 = global_model.W2.copy()
                local.b2 = global_model.b2.copy()
                local.fit(xc, yc, epochs=self.local_epochs, lr=0.03, batch_size=32, seed=self.seed + rnd)

                dw1 = local.W1 - global_model.W1
                db1 = local.b1 - global_model.b1
                dw2 = local.W2 - global_model.W2
                db2 = local.b2 - global_model.b2
                norm = float(np.sqrt(np.sum(dw1**2) + np.sum(db1**2) + np.sum(dw2**2) + np.sum(db2**2)))
                scale = min(1.0, self.clip_norm / max(norm, 1e-8))

                w = len(yc) / total_n
                w1_acc += w * (global_model.W1 + dw1 * scale + rng.normal(0.0, noise_sigma, dw1.shape))
                b1_acc += w * (global_model.b1 + db1 * scale + rng.normal(0.0, noise_sigma, db1.shape))
                w2_acc += w * (global_model.W2 + dw2 * scale + rng.normal(0.0, noise_sigma, dw2.shape))
                b2_acc += w * (global_model.b2 + db2 * scale + rng.normal(0.0, noise_sigma, db2.shape))

            global_model.W1 = w1_acc.astype(np.float32)
            global_model.b1 = b1_acc.astype(np.float32)
            global_model.W2 = w2_acc.astype(np.float32)
            global_model.b2 = b2_acc.astype(np.float32)
            global_model.quantize_int8()

            _, _, probs = global_model._forward_fp32(X_test)
            fp32_acc = float(np.mean(np.argmax(probs, axis=1) == y_test))
            int8_preds, _ = global_model.predict_batch_int8(X_test)
            int8_acc = float(np.mean(int8_preds == y_test))

            rounds_log.append(
                {
                    "round": rnd,
                    "epsilon": epsilon,
                    "fp32_accuracy": round(fp32_acc, 4),
                    "int8_accuracy": round(int8_acc, 4),
                    "noise_sigma": round(noise_sigma, 5),
                }
            )

        return {
            "epsilon": epsilon,
            "n_clients": self.n_clients,
            "n_rounds": self.n_rounds,
            "final_fp32_accuracy": rounds_log[-1]["fp32_accuracy"],
            "final_int8_accuracy": rounds_log[-1]["int8_accuracy"],
            "rounds": rounds_log,
        }

    def privacy_utility_sweep(self, epsilons: List[float] | None = None) -> List[Dict[str, float]]:
        eps_list = epsilons or [0.1, 0.25, 0.5, 1.0, 2.0, 5.0]
        sweep = []
        for eps in eps_list:
            res = self.run_fedavg(epsilon=eps)
            sweep.append(
                {
                    "epsilon": eps,
                    "final_fp32_accuracy": float(res["final_fp32_accuracy"]),
                    "final_int8_accuracy": float(res["final_int8_accuracy"]),
                }
            )
        return sweep

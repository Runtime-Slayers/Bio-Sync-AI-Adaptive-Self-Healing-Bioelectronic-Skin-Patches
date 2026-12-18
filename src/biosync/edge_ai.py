"""Edge AI & Interpretable Matrix ML Engines for BioSync-AI v3.0.

Provides two complementary, bit-accurate diagnostic tracks:
1. BioSyncNetTiny: 2-layer MLP (8 -> 16 -> 4, 212 INT8 parameters) trained on
   128-sample sliding windows with symmetric INT8 quantization and C++ header
   export matching the ESP32-S3 firmware arithmetic bit-for-bit.
2. BioSyncMatrixEngine: High-density 32x32 (1024-channel) spatial-temporal
   biosensor array processor using vectorized FFT spectral features, PCA
   dimensionality reduction, Random Forest + SVM classification, and a classical
   Markov Decision Process (MDP) dosing policy.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

CLASS_NAMES = ["STABLE", "MILD_INFLAMMATION", "HIGH_INFECTION", "CRITICAL_FAILURE"]
FEATURE_NAMES = ["Mean", "Std", "Range", "Slope", "RMS", "ZCR_Mean", "Min", "Max"]

ADC_MAX = 4095.0
SLOPE_NORM_SCALE = ADC_MAX / 32.0  # Smooth normalization (~127.97 ADC/sample = 1.0)


def extract_window_features(window_adc: np.ndarray) -> np.ndarray:
    """Extract 8 normalized features in [-1.0, 1.0] matching ESP32-S3 C++ firmware.

    Fixes two v2.0 defects:
      - ZCR is computed around the window mean (v - mean) instead of 0.0.
      - Slope is scaled by 32 / 4095 instead of *50 so ramps do not clip.
    """
    w = np.asarray(window_adc, dtype=np.float64)
    n = len(w)
    mean = float(np.mean(w))
    sd = float(np.std(w))
    mn = float(np.min(w))
    mx = float(np.max(w))
    rng = mx - mn
    rms = float(np.sqrt(np.mean(w * w)))

    # Mean-centered zero-crossing rate (fixes unsigned ADC zero-crossing bug)
    centered = w - mean
    zc = int(np.sum((centered[:-1] >= 0.0) & (centered[1:] < 0.0) | (centered[:-1] < 0.0) & (centered[1:] >= 0.0)))
    zcrate = zc / max(1, n - 1)

    # Linear regression slope on trailing 16 samples
    tail = w[-16:] if n >= 16 else w
    k = len(tail)
    x = np.arange(k, dtype=np.float64)
    sx = float(np.sum(x))
    sy = float(np.sum(tail))
    sxy = float(np.sum(x * tail))
    sx2 = float(np.sum(x * x))
    denom = k * sx2 - sx * sx
    slope = (k * sxy - sx * sy) / denom if abs(denom) > 1e-9 else 0.0

    feat = np.array(
        [
            np.clip((mean / ADC_MAX) * 2.0 - 1.0, -1.0, 1.0),
            np.clip((sd / (ADC_MAX * 0.30)) * 2.0 - 1.0, -1.0, 1.0),
            np.clip((rng / (ADC_MAX * 0.50)) * 2.0 - 1.0, -1.0, 1.0),
            np.clip(slope / SLOPE_NORM_SCALE, -1.0, 1.0),
            np.clip((rms / ADC_MAX) * 2.0 - 1.0, -1.0, 1.0),
            np.clip(zcrate * 4.0 - 1.0, -1.0, 1.0),
            np.clip((mn / ADC_MAX) * 2.0 - 1.0, -1.0, 1.0),
            np.clip((mx / ADC_MAX) * 2.0 - 1.0, -1.0, 1.0),
        ],
        dtype=np.float32,
    )
    return feat


def generate_physiological_windows(
    n_samples: int = 6000, window_size: int = 128, seed: int = 42
) -> Tuple[np.ndarray, np.ndarray]:
    """Generate realistic 12-bit ADC biosignal windows across 4 clinical classes."""
    rng = np.random.default_rng(seed)
    per_cls = n_samples // 4
    X_list: List[np.ndarray] = []
    y_list: List[int] = []
    t = np.linspace(0.0, 4.0 * np.pi, window_size)

    for cls in range(4):
        for _ in range(per_cls):
            resp = 35.0 * np.sin(t * rng.uniform(0.8, 1.3) + rng.uniform(0, 2 * np.pi))
            if cls == 0:  # STABLE (<1500)
                base = rng.uniform(550.0, 1320.0)
                sig = base + resp + rng.normal(0.0, 38.0, window_size)
            elif cls == 1:  # MILD_INFLAMMATION (1500..2999)
                base = rng.uniform(1650.0, 2750.0)
                drift = np.linspace(0.0, rng.uniform(60.0, 280.0), window_size)
                sig = base + drift + 1.4 * resp + rng.normal(0.0, 65.0, window_size)
            elif cls == 2:  # HIGH_INFECTION (3000..3799)
                base = rng.uniform(3050.0, 3620.0)
                drift = np.linspace(0.0, rng.uniform(120.0, 350.0), window_size)
                sig = base + drift + 2.2 * resp + rng.normal(0.0, 90.0, window_size)
            else:  # CRITICAL_FAILURE (>=3800)
                base = rng.uniform(3810.0, 4040.0)
                walk = np.cumsum(rng.normal(0.0, 18.0, window_size))
                sig = base + walk + rng.normal(0.0, 75.0, window_size)

            X_list.append(np.clip(sig, 0.0, ADC_MAX).astype(np.float32))
            y_list.append(cls)

    X = np.array(X_list, dtype=np.float32)
    y = np.array(y_list, dtype=np.int64)
    perm = rng.permutation(len(y))
    return X[perm], y[perm]


@dataclass
class QuantizedInferenceResult:
    probabilities: np.ndarray
    predicted_class: int
    confidence: float
    feature_importance: np.ndarray


class BioSyncNetTiny:
    """2-layer MLP (8 -> 16 -> 4, 212 params) with symmetric INT8 quantization."""

    def __init__(self, hidden_dim: int = 16, seed: int = 42):
        self.in_dim = 8
        self.hidden_dim = hidden_dim
        self.out_dim = 4
        rng = np.random.default_rng(seed)
        self.W1 = rng.normal(0.0, np.sqrt(2.0 / self.in_dim), (self.hidden_dim, self.in_dim)).astype(np.float32)
        self.b1 = np.zeros(self.hidden_dim, dtype=np.float32)
        self.W2 = rng.normal(0.0, np.sqrt(2.0 / self.hidden_dim), (self.out_dim, self.hidden_dim)).astype(np.float32)
        self.b2 = np.zeros(self.out_dim, dtype=np.float32)

        # Quantized INT8 tensors matching C++ firmware layout (212 bytes total)
        self.W1_q = np.zeros((self.hidden_dim, self.in_dim), dtype=np.int8)
        self.B1_q = np.zeros(self.hidden_dim, dtype=np.int8)
        self.W2_q = np.zeros((self.out_dim, self.hidden_dim), dtype=np.int8)
        self.B2_q = np.zeros(self.out_dim, dtype=np.int8)
        self.s1 = 1.0
        self.act_max = 6.0
        self.qscale_out = 1.0 / 255.0

    @property
    def parameter_count(self) -> int:
        return self.W1.size + self.b1.size + self.W2.size + self.b2.size

    def _forward_fp32(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        z1 = X @ self.W1.T + self.b1
        a1 = np.maximum(0.0, z1)
        z2 = a1 @ self.W2.T + self.b2
        z2_shift = z2 - np.max(z2, axis=1, keepdims=True)
        exp_z = np.exp(z2_shift)
        probs = exp_z / np.sum(exp_z, axis=1, keepdims=True)
        return z1, a1, probs

    def fit(
        self,
        X_feat: np.ndarray,
        y: np.ndarray,
        epochs: int = 180,
        lr: float = 0.02,
        batch_size: int = 64,
        l2_reg: float = 1e-4,
        seed: int = 42,
    ) -> Dict[str, List[float]]:
        rng = np.random.default_rng(seed)
        n = len(y)
        y_oh = np.eye(self.out_dim, dtype=np.float32)[y]
        history = {"loss": [], "accuracy": []}

        # Adam moments
        params = [self.W1, self.b1, self.W2, self.b2]
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        t_step = 0

        for _ in range(epochs):
            perm = rng.permutation(n)
            for start in range(0, n, batch_size):
                idx = perm[start : start + batch_size]
                xb, yb = X_feat[idx], y_oh[idx]
                bs = len(idx)

                z1, a1, probs = self._forward_fp32(xb)
                dz2 = (probs - yb) / bs
                dW2 = dz2.T @ a1 + l2_reg * self.W2
                db2 = np.sum(dz2, axis=0)
                da1 = dz2 @ self.W2
                dz1 = da1 * (z1 > 0.0)
                dW1 = dz1.T @ xb + l2_reg * self.W1
                db1 = np.sum(dz1, axis=0)

                t_step += 1
                grads = [dW1, db1, dW2, db2]
                for p, g, mi, vi in zip(params, grads, m, v):
                    mi[:] = 0.9 * mi + 0.1 * g
                    vi[:] = 0.999 * vi + 0.001 * (g * g)
                    m_hat = mi / (1.0 - 0.9**t_step)
                    v_hat = vi / (1.0 - 0.999**t_step)
                    p[:] -= lr * m_hat / (np.sqrt(v_hat) + 1e-8)

            _, _, probs_all = self._forward_fp32(X_feat)
            loss = float(-np.mean(np.sum(y_oh * np.log(np.clip(probs_all, 1e-7, 1.0)), axis=1)))
            acc = float(np.mean(np.argmax(probs_all, axis=1) == y))
            history["loss"].append(loss)
            history["accuracy"].append(acc)

        self.quantize_int8()
        return history

    def quantize_int8(self) -> None:
        """Exact symmetric INT8 quantization preserving bias/activation alignment."""
        self.act_max = 6.0
        max_w1 = max(float(np.max(np.abs(self.W1))), float(np.max(np.abs(self.b1))), 1e-6)
        self.s1 = 127.0 / max_w1
        self.W1_q = np.clip(np.round(self.W1 * self.s1), -127, 127).astype(np.int8)
        self.B1_q = np.clip(np.round(self.b1 * self.s1), -127, 127).astype(np.int8)

        max_w2 = max(float(np.max(np.abs(self.W2))), float(np.max(np.abs(self.b2)) / self.act_max), 1e-6)
        s2 = 127.0 / max_w2
        self.W2_q = np.clip(np.round(self.W2 * s2), -127, 127).astype(np.int8)
        self.B2_q = np.clip(np.round((self.b2 / self.act_max) * s2), -127, 127).astype(np.int8)
        self.qscale_out = float(self.act_max / (127.0 * s2))

    def infer_int8(self, features: np.ndarray) -> QuantizedInferenceResult:
        """Bit-exact integer forward pass mirroring ESP32-S3 C++ implementation."""
        f = np.asarray(features, dtype=np.float32)
        x_q = np.clip(np.round(f * 127.0), -127, 127).astype(np.int32)

        hidden_act = np.zeros(self.hidden_dim, dtype=np.int32)
        inv_s1_act = 1.0 / (self.s1 * self.act_max)
        for j in range(self.hidden_dim):
            acc = int(self.B1_q[j]) * 127
            for i in range(self.in_dim):
                acc += int(self.W1_q[j, i]) * int(x_q[i])
            if acc > 0:
                hidden_act[j] = min(127, int(round(acc * inv_s1_act)))
            else:
                hidden_act[j] = 0

        logits = np.zeros(self.out_dim, dtype=np.float32)
        for j in range(self.out_dim):
            acc = int(self.B2_q[j]) * 127
            for i in range(self.hidden_dim):
                acc += int(self.W2_q[j, i]) * int(hidden_act[i])
            logits[j] = float(acc) * self.qscale_out

        logits_shift = logits - np.max(logits)
        exp_l = np.exp(logits_shift)
        probs = exp_l / np.sum(exp_l)
        cls = int(np.argmax(probs))
        conf = float(probs[cls])

        # SHAP-inspired local linear attribution across active ReLU neurons
        active_mask = (hidden_act > 0).astype(np.float32)
        contrib = np.abs(np.sum(self.W1_q.astype(np.float32) * active_mask[:, None], axis=0) * f)
        total = float(np.sum(contrib))
        fi = contrib / total if total > 1e-9 else np.full(self.in_dim, 1.0 / self.in_dim, dtype=np.float32)
        return QuantizedInferenceResult(probs, cls, conf, fi)

    def predict_batch_int8(self, X_feat: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        preds = np.zeros(len(X_feat), dtype=np.int64)
        confs = np.zeros(len(X_feat), dtype=np.float32)
        for idx, row in enumerate(X_feat):
            res = self.infer_int8(row)
            preds[idx] = res.predicted_class
            confs[idx] = res.confidence
        return preds, confs

    def export_c_header(self, header_path: Path) -> str:
        """Export exact trained INT8 matrices to C++ header for ESP32-S3."""
        def fmt_2d(arr: np.ndarray) -> str:
            rows = []
            for r in arr:
                rows.append("  {" + ", ".join(f"{int(v):4d}" for v in r) + "}")
            return ",\n".join(rows)

        def fmt_1d(arr: np.ndarray) -> str:
            return ", ".join(f"{int(v):4d}" for v in arr)

        code = (
            "/* Auto-generated by BioSync-AI v3.0 Edge AI Trainer (212 INT8 params) */\n"
            "#ifndef BIOSYNC_WEIGHTS_H\n"
            "#define BIOSYNC_WEIGHTS_H\n\n"
            "#include <stdint.h>\n\n"
            f"#define NN_IN   {self.in_dim}\n"
            f"#define NN_H    {self.hidden_dim}\n"
            f"#define NN_OUT  {self.out_dim}\n"
            f"#define NN_INV_S1_ACT {1.0 / (self.s1 * self.act_max):.8f}f\n"
            f"#define NN_QSCALE_OUT {self.qscale_out:.8f}f\n\n"
            f"static const int8_t W1[NN_H][NN_IN] = {{\n{fmt_2d(self.W1_q)}\n}};\n\n"
            f"static const int8_t B1[NN_H] = {{ {fmt_1d(self.B1_q)} }};\n\n"
            f"static const int8_t W2[NN_OUT][NN_H] = {{\n{fmt_2d(self.W2_q)}\n}};\n\n"
            f"static const int8_t B2[NN_OUT] = {{ {fmt_1d(self.B2_q)} }};\n\n"
            "#endif // BIOSYNC_WEIGHTS_H\n"
        )
        header_path.parent.mkdir(parents=True, exist_ok=True)
        header_path.write_text(code, encoding="utf-8")
        return code


class BioSyncMatrixEngine:
    """High-density 32x32 (1024-channel) spatial-temporal BioSync-Matrix pipeline.

    Implements the interpretable course-extension blueprint:
      Spatial 32x32 array -> Vectorized FFT spectral extraction -> PCA reduction
      -> Random Forest & SVM classification -> Classical MDP dosing policy.
    """

    STATES = ["STABLE", "MILD_INFLAMMATION", "HIGH_INFECTION", "CRITICAL_FAILURE"]
    ACTIONS_DEG = [0, 40, 100, 160]  # Discrete valve angles

    def __init__(self, n_components: int = 12, seed: int = 42):
        self.n_components = n_components
        self.seed = seed
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=n_components, random_state=seed)
        self.rf = RandomForestClassifier(n_estimators=80, max_depth=8, random_state=seed)
        self.svm = SVC(kernel="rbf", random_state=seed)
        self.mdp_policy, self.mdp_values = self._solve_mdp_policy()

    @staticmethod
    def _solve_mdp_policy(gamma: float = 0.92) -> Tuple[np.ndarray, np.ndarray]:
        """Solve a 4-state x 4-action clinical Markov Decision Process via value iteration."""
        # Transition probabilities P[state, action, next_state]
        P = np.zeros((4, 4, 4), dtype=np.float64)
        # Healthy (0) stays healthy with zero dose; high dose causes toxicity transition risk
        P[0, 0] = [0.96, 0.04, 0.00, 0.00]
        P[0, 1] = [0.85, 0.12, 0.03, 0.00]
        P[0, 2] = [0.70, 0.20, 0.10, 0.00]
        P[0, 3] = [0.55, 0.25, 0.15, 0.05]
        # Mild inflammation (1): low/medium dose recovers to healthy
        P[1, 0] = [0.15, 0.55, 0.28, 0.02]
        P[1, 1] = [0.72, 0.24, 0.04, 0.00]
        P[1, 2] = [0.68, 0.22, 0.08, 0.02]
        P[1, 3] = [0.50, 0.25, 0.18, 0.07]
        # High infection (2): medium/high dose drives recovery
        P[2, 0] = [0.02, 0.10, 0.50, 0.38]
        P[2, 1] = [0.18, 0.42, 0.32, 0.08]
        P[2, 2] = [0.40, 0.45, 0.13, 0.02]
        P[2, 3] = [0.35, 0.48, 0.14, 0.03]
        # Critical (3): aggressive therapy needed unless hardware safety cap
        P[3, 0] = [0.00, 0.02, 0.18, 0.80]
        P[3, 1] = [0.05, 0.15, 0.45, 0.35]
        P[3, 2] = [0.15, 0.35, 0.40, 0.10]
        P[3, 3] = [0.22, 0.46, 0.27, 0.05]

        # Clinical reward matrix R[state, action]: rewards recovery, penalizes over-dosing & crisis
        state_reward = np.array([10.0, 2.0, -6.0, -18.0])
        dose_penalty = np.array([0.0, -0.6, -1.4, -2.5])
        V = np.zeros(4, dtype=np.float64)
        policy = np.zeros(4, dtype=np.int64)
        for _ in range(200):
            Q = np.zeros((4, 4), dtype=np.float64)
            for s in range(4):
                for a in range(4):
                    Q[s, a] = state_reward[s] + dose_penalty[a] + gamma * float(np.dot(P[s, a], V))
            V_new = np.max(Q, axis=1)
            policy = np.argmax(Q, axis=1)
            if np.max(np.abs(V_new - V)) < 1e-7:
                V = V_new
                break
            V = V_new
        return policy, V

    def simulate_and_benchmark(self, n_snapshots: int = 360) -> Dict[str, object]:
        """Simulate 32x32 spatial-temporal frames, run FFT+PCA+RF+SVM+MDP."""
        rng = np.random.default_rng(self.seed)
        grid_x, grid_y = np.meshgrid(np.linspace(-1, 1, 32), np.linspace(-1, 1, 32))
        radial = np.exp(-(grid_x**2 + grid_y**2) / 0.45)

        features_list = []
        labels = []
        for idx in range(n_snapshots):
            cls = idx % 4
            # 1024-channel snapshot across 32 time samples -> vectorized FFT features
            amp = [0.8, 1.8, 3.0, 3.8][cls]
            freq = [0.12, 0.25, 0.42, 0.65][cls]
            t_ax = np.linspace(0.0, 1.0, 32)
            # Shape: (32, 1024)
            spatial_field = amp * radial.ravel()[None, :] * (1.0 + 0.25 * np.sin(2 * np.pi * freq * t_ax)[:, None])
            spatial_field += rng.normal(0.0, 0.12 + 0.04 * cls, spatial_field.shape)

            fft_mag = np.abs(np.fft.rfft(spatial_field, axis=0))  # (17, 1024)
            band_energy = np.mean(fft_mag, axis=1)  # 17 spectral features
            spatial_stats = np.array(
                [
                    float(np.mean(spatial_field)),
                    float(np.std(spatial_field)),
                    float(np.max(spatial_field) - np.min(spatial_field)),
                    float(np.percentile(spatial_field, 95)),
                    float(np.mean(np.abs(np.gradient(spatial_field.mean(axis=0).reshape(32, 32))[0]))),
                ]
            )
            features_list.append(np.concatenate([band_energy, spatial_stats]))
            labels.append(cls)

        X = np.array(features_list, dtype=np.float64)
        y = np.array(labels, dtype=np.int64)
        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=self.seed)

        X_tr_s = self.scaler.fit_transform(X_tr)
        X_te_s = self.scaler.transform(X_te)
        X_tr_pca = self.pca.fit_transform(X_tr_s)
        X_te_pca = self.pca.transform(X_te_s)

        self.rf.fit(X_tr_pca, y_tr)
        self.svm.fit(X_tr_pca, y_tr)

        rf_pred = self.rf.predict(X_te_pca)
        svm_pred = self.svm.predict(X_te_pca)

        return {
            "channels_per_patch": 1024,
            "raw_features_dim": int(X.shape[1]),
            "pca_components": self.n_components,
            "pca_explained_variance_ratio_sum": float(np.sum(self.pca.explained_variance_ratio_)),
            "rf_accuracy": float(accuracy_score(y_te, rf_pred)),
            "svm_accuracy": float(accuracy_score(y_te, svm_pred)),
            "mdp_optimal_angles_deg": {self.STATES[s]: self.ACTIONS_DEG[int(a)] for s, a in enumerate(self.mdp_policy)},
            "mdp_state_values": {self.STATES[s]: round(float(v), 4) for s, v in enumerate(self.mdp_values)},
            "pca_2d_projection": X_te_pca[:, :2],
            "y_test": y_te,
            "rf_pred": rf_pred,
            "rf_feature_importances": self.rf.feature_importances_,
        }

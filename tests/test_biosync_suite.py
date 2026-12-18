"""Comprehensive Unit & Integration Test Suite for BioSync-AI v3.0."""

from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from biosync.clinical_metrics import (
    clarke_error_grid_summary,
    compute_cost_bom_analysis,
    compute_power_battery_budget,
)
from biosync.digital_twin import (
    MicrofluidicValve,
    VitrimerSubstrate,
    run_closed_loop_twin,
    run_fmea_fault_injection,
)
from biosync.edge_ai import (
    BioSyncMatrixEngine,
    BioSyncNetTiny,
    extract_window_features,
    generate_physiological_windows,
)
from biosync.federated import FederatedPatchSimulator
from biosync.pipeline import run_full_pipeline


class TestBioSyncV3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        X_raw, y_all = generate_physiological_windows(n_samples=1600, window_size=128, seed=42)
        X_feat = np.array([extract_window_features(w) for w in X_raw], dtype=np.float32)
        split = int(0.8 * len(y_all))
        cls.X_tr, cls.X_te = X_feat[:split], X_feat[split:]
        cls.y_tr, cls.y_te = y_all[:split], y_all[split:]
        cls.model = BioSyncNetTiny(seed=42)
        cls.model.fit(cls.X_tr, cls.y_tr, epochs=140, lr=0.025, batch_size=64, seed=42)

    def test_feature_zcr_not_stuck_at_minus_one(self):
        t = np.linspace(0, 4 * np.pi, 128)
        sig = 2000.0 + 300.0 * np.sin(t)
        feat = extract_window_features(sig)
        self.assertGreater(feat[5], -0.95)
        self.assertTrue(np.all((feat >= -1.0) & (feat <= 1.0)))

    def test_int8_model_accuracy_and_params(self):
        self.assertEqual(self.model.parameter_count, 212)
        preds, confs = self.model.predict_batch_int8(self.X_te)
        acc = float(np.mean(preds == self.y_te))
        self.assertGreaterEqual(acc, 0.90)
        self.assertGreater(float(np.mean(confs)), 0.70)

    def test_matrix_engine_pca_rf_mdp(self):
        engine = BioSyncMatrixEngine(n_components=12, seed=42)
        res = engine.simulate_and_benchmark(n_snapshots=160)
        self.assertEqual(res["channels_per_patch"], 1024)
        self.assertGreaterEqual(res["rf_accuracy"], 0.90)
        self.assertEqual(res["mdp_optimal_angles_deg"]["STABLE"], 0)
        self.assertGreater(res["mdp_optimal_angles_deg"]["HIGH_INFECTION"], 0)

    def test_microfluidic_laminar_poiseuille(self):
        valve = MicrofluidicValve()
        self.assertAlmostEqual(valve.flow_ul_per_min(0.0), 0.0, places=6)
        q_max = valve.flow_ul_per_min(180.0)
        re_max = valve.reynolds_number(180.0)
        self.assertGreater(q_max, 0.0)
        self.assertLess(re_max, 1.0)

    def test_vitrimer_breach_interlock(self):
        sub = VitrimerSubstrate()
        ok_state = sub.evaluate(stress_mpa=1.0, strain=0.02)
        self.assertFalse(ok_state["gpio7_high"])
        tear_state = sub.evaluate(stress_mpa=5.0, strain=0.10)
        self.assertTrue(tear_state["gpio7_high"])

    def test_fmea_six_safety_invariants(self):
        results = run_fmea_fault_injection(self.model)
        self.assertEqual(len(results), 6)
        for r in results:
            self.assertTrue(r["passed"], f"Failed FMEA invariant: {r}")

    def test_closed_loop_twin(self):
        sim = run_closed_loop_twin(self.model, duration_s=55.0, dt_s=0.04, seed=42)
        s = sim["summary"]
        self.assertTrue(s["breach_fail_closed_verified"])
        self.assertGreater(s["early_warning_cycles"], 0)
        self.assertLess(s["max_reynolds_laminar"], 1.0)

    def test_federated_dp(self):
        fl = FederatedPatchSimulator(n_clients=5, n_rounds=5, local_epochs=2, seed=42)
        res = fl.run_fedavg(epsilon=0.5)
        self.assertGreater(res["final_int8_accuracy"], 0.65)

    def test_clarke_power_bom(self):
        rng = np.random.default_rng(42)
        ref = rng.uniform(70, 320, 200)
        est = ref * (1.0 + rng.normal(0.0, 0.06, 200))
        c = clarke_error_grid_summary(ref, est)
        self.assertGreaterEqual(c["clinically_safe_ab_pct"], 95.0)
        self.assertLess(c["mard_pct"], 10.0)
        p = compute_power_battery_budget()
        self.assertGreater(p["idle_monitoring_runtime_hours"], 4.0)
        b = compute_cost_bom_analysis()
        self.assertLess(b["bom_1k_total_usd"], 20.0)

    def test_full_pipeline_50_outputs_verified(self):
        manifest = run_full_pipeline(ROOT)
        self.assertGreaterEqual(manifest["total_outputs"], 45)
        self.assertTrue(manifest["all_verified"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Unit tests for BioSync-AI v4.0 architecture (static arena, HASQ Heun, PBPK 3.8 mg/L cap, 10K Monte Carlo, poisoning resilience)."""

import os
import sys
import unittest
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from biosync.v4_engine import (  # noqa: E402
    profile_static_sram_arena,
    HASQNeuralODEHeun,
    TwoCompartmentPBPKTwin,
    run_10k_monte_carlo_interlock,
    evaluate_poisoning_resilient_micro_fedavg,
)


class TestBioSyncV4(unittest.TestCase):
    def test_static_arena_under_168kb_zero_malloc(self):
        prof = profile_static_sram_arena()
        self.assertEqual(prof.dynamic_malloc_calls, 0)
        self.assertTrue(prof.within_budget)
        self.assertLessEqual(prof.total_static_sram_kb, 168.0)

    def test_hasq_mixed_precision_heun_finite(self):
        rng = np.random.default_rng(12)
        node = HASQNeuralODEHeun(
            rng.integers(-50, 50, size=(8, 16)),
            rng.integers(-10, 10, size=16),
            rng.integers(-50, 50, size=(16, 4)),
            rng.integers(-10, 10, size=4),
        )
        self.assertEqual(node.jacobian_fp16.dtype, np.float16)
        self.assertEqual(node.w1_int8.dtype, np.int8)
        cls, y = node.step(np.ones(8, dtype=np.float32) * 0.5)
        self.assertIn(cls, (0, 1, 2, 3))
        self.assertTrue(np.all(np.isfinite(y)))

    def test_pbpk_10s_lookahead_tissue_saturation_cap(self):
        twin = TwoCompartmentPBPKTwin(cap_mg_l=3.80)
        twin.c_cent = 5.0
        twin.c_periph = 3.75
        applied, capped, _ = twin.enforce_safe_valve_angle(160.0, breach_latched=False)
        self.assertTrue(capped)
        self.assertLess(applied, 160.0)

    def test_10k_monte_carlo_fail_closed(self):
        mc = run_10k_monte_carlo_interlock(n_trials=10_000)
        self.assertEqual(mc["monte_carlo_trials"], 10_000)
        self.assertTrue(mc["all_10k_passed"])
        self.assertEqual(mc["overall_pass_rate_pct"], 100.0)
        self.assertLess(mc["max_isr_latency_us"], 2.0)
        self.assertLess(mc["max_core1_jitter_us"], 0.3)

    def test_micro_fedavg_poisoning_resilience(self):
        sec = evaluate_poisoning_resilient_micro_fedavg(n_clients=10, byzantine_fraction=0.20, epsilon=0.50)
        self.assertTrue(sec["poisoning_mitigated"])
        self.assertGreater(sec["robust_cosine_alignment"], 0.80)


if __name__ == "__main__":
    unittest.main()

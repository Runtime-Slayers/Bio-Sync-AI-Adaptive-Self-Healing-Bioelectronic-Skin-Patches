"""Federated Averaging & Differential Privacy Simulation across BioSync-AI Patches."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from biosync.federated import FederatedPatchSimulator


def main():
    print("BioSync-AI Federated Learning & Differential Privacy (FedAvg + DP)")
    print("-" * 68)
    sim = FederatedPatchSimulator(n_clients=10, n_rounds=20, local_epochs=2, seed=42)
    res = sim.run_fedavg(epsilon=0.5)
    for r in res["rounds"]:
        if r["round"] in (1, 5, 10, 15, 20):
            print(
                f"Round {r['round']:2d} | FP32 Acc: {r['fp32_accuracy']*100:5.2f}% | "
                f"INT8 Acc: {r['int8_accuracy']*100:5.2f}% | DP sigma={r['noise_sigma']:.4f}"
            )
    print(f"\nCompleted FedAvg (epsilon={res['epsilon']}) across {res['n_clients']} edge patches.")


if __name__ == "__main__":
    main()

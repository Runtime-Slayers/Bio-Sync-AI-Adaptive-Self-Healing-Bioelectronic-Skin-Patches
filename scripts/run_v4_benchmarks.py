"""Run BioSync-AI v4.0 benchmarks (168 KB SRAM Arena, HASQ Heun, 10,000 Monte Carlo, Micro-FedAvg DP)."""

import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from biosync.v4_engine import run_v4_benchmark_suite  # noqa: E402


def main():
    report = run_v4_benchmark_suite()
    out_path = os.path.join(ROOT, "outputs", "reports", "v4_baremetal_pbpk_benchmark.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

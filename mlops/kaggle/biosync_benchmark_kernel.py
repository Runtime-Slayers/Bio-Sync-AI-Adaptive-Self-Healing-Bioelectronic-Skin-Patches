"""Kaggle-ready reproducible benchmark script for BioSync-AI v3.0."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from biosync.pipeline import run_full_pipeline


if __name__ == "__main__":
    manifest = run_full_pipeline(ROOT)
    print(f"BioSync-AI Benchmark Complete: {manifest['total_outputs']} artifacts | all_verified={manifest['all_verified']}")

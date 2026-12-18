"""Unified runner for BioSync-AI v3.0 45+ software engineering & verification outputs."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from biosync.pipeline import run_full_pipeline


if __name__ == "__main__":
    manifest = run_full_pipeline(ROOT)
    print(f"Verified outputs: {manifest['total_outputs']} | all_verified={manifest['all_verified']}")

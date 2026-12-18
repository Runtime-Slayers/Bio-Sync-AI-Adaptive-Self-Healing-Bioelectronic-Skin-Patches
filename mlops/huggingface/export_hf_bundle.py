"""Package BioSyncNet-Tiny INT8 artifacts for Hugging Face Hub (uses env HF_TOKEN)."""

import argparse
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def stage_bundle(dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    for src in (
        ROOT / "mlops" / "huggingface" / "README.md",
        ROOT / "mlops" / "huggingface" / "model_card_bundle.json",
        ROOT / "outputs" / "models" / "biosyncnet_tiny_weights.json",
        ROOT / "firmware" / "v3_predictive_ai" / "biosync_weights.h",
    ):
        if src.exists():
            shutil.copy2(src, dest / src.name)
    return dest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--push", action="store_true")
    parser.add_argument("--repo-id", default="Runtime-Slayers/biosyncnet-tiny-int8")
    args = parser.parse_args()

    staged = stage_bundle(ROOT / "outputs" / "models" / "hf_staged")
    print(f"Staged Hugging Face bundle at {staged}")
    if args.push:
        token = os.environ.get("HF_TOKEN")
        if not token:
            raise SystemExit("Set HF_TOKEN environment variable before pushing to Hugging Face Hub.")
        from huggingface_hub import HfApi  # pragma: no cover

        api = HfApi(token=token)
        api.create_repo(repo_id=args.repo_id, exist_ok=True)
        api.upload_folder(folder_path=str(staged), repo_id=args.repo_id)
        print(f"Uploaded bundle to https://huggingface.co/{args.repo_id}")


if __name__ == "__main__":
    main()

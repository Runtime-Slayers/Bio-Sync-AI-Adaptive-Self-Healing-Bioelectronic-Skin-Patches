---
language:
- en
license: mit
tags:
- tinyml
- bioelectronics
- esp32-s3
- int8-quantization
- edge-ai
- digital-twin
- healthcare
metrics:
- accuracy
- f1
---

# BioSyncNet-Tiny (INT8, 212 Bytes) — BioSync-AI v3.0

**BioSyncNet-Tiny** is an ultra-compact, symmetric INT8-quantized 2-layer neural network (`8 -> 16 -> 4`, 212 parameters) designed for deterministic 25 Hz closed-loop inference on an **ESP32-S3** microcontroller inside an autonomous self-healing bioelectronic skin patch.

## Model Architecture
- **Input (8 features from 128-sample sliding OECT window):** `Mean`, `Std`, `Range`, `Slope`, `RMS`, `ZCR_Mean`, `Min`, `Max` (normalized to `[-1, 1]`).
- **Hidden Layer:** `Dense(8 -> 16, ReLU)` with INT8 weights & biases (`int32` MAC + `>> 8` bit-shift).
- **Output Layer:** `Dense(16 -> 4, Softmax)` classifying `STABLE`, `MILD_INFLAMMATION`, `HIGH_INFECTION`, `CRITICAL_FAILURE`.
- **Explainability:** Real-time SHAP-inspired feature attribution across active ReLU neurons.

## Usage
Exported bit-exact weights live in `outputs/models/biosyncnet_tiny_weights.json` and `firmware/v3_predictive_ai/biosync_weights.h`.
To push to Hugging Face Hub safely using your environment `HF_TOKEN`:
```bash
export HF_TOKEN=your_token_here
python3 mlops/huggingface/export_hf_bundle.py --push --repo-id Runtime-Slayers/biosyncnet-tiny-int8
```

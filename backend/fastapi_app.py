"""Optional FastAPI ASGI Adapter for Production Deployment (uvicorn backend.fastapi_app:app)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import List

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from biosync.digital_twin import BioSyncLangGraphDispatcher, run_closed_loop_twin, run_fmea_fault_injection
from biosync.edge_ai import CLASS_NAMES, FEATURE_NAMES, BioSyncNetTiny, extract_window_features, generate_physiological_windows

try:
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse
    from pydantic import BaseModel, Field
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Install fastapi & pydantic to run ASGI mode, or run `python3 backend/server.py` (zero-dependency).") from exc

_X_raw, _y_all = generate_physiological_windows(n_samples=2000, window_size=128, seed=42)
_X_feat = np.array([extract_window_features(w) for w in _X_raw], dtype=np.float32)
_MODEL = BioSyncNetTiny(seed=42)
_MODEL.fit(_X_feat, _y_all, epochs=120, lr=0.025, batch_size=64, seed=42)

app = FastAPI(title="BioSync-AI v3.0 Clinical Digital Twin API", version="3.0.0")


class PredictRequest(BaseModel):
    window_adc: List[float] = Field(..., min_length=16, max_length=256)
    breach_switch: bool = False
    pain_override: bool = False


class TwinRequest(BaseModel):
    duration_s: float = Field(default=30.0, ge=5.0, le=120.0)
    scenario: str = "deterioration_recovery"


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return (ROOT / "dashboard" / "index.html").read_text(encoding="utf-8")


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "version": "3.0.0", "model_params_int8": _MODEL.parameter_count, "classes": CLASS_NAMES}


@app.post("/api/v1/predict")
def predict(req: PredictRequest):
    arr = np.asarray(req.window_adc, dtype=np.float32)
    res = _MODEL.infer_int8(extract_window_features(arr))
    dec = BioSyncLangGraphDispatcher(ai_model=_MODEL).dispatch(float(np.mean(arr)), arr, req.breach_switch, req.pain_override, 0.0, 12.0, 0.04)
    return {
        "predicted_class": CLASS_NAMES[res.predicted_class],
        "probabilities": {CLASS_NAMES[i]: round(float(res.probabilities[i]), 4) for i in range(4)},
        "confidence": round(res.confidence, 4),
        "shap_attribution": {FEATURE_NAMES[i]: round(float(res.feature_importance[i]), 4) for i in range(8)},
        "agent_decision": dec,
    }


@app.post("/api/v1/twin/simulate")
def simulate_twin(req: TwinRequest):
    sim = run_closed_loop_twin(_MODEL, duration_s=req.duration_s, dt_s=0.04, scenario=req.scenario, seed=42)
    return {"summary": sim["summary"], "sample_records": sim["records"][::10]}


@app.get("/api/v1/safety/fmea")
def safety_fmea():
    tests = run_fmea_fault_injection(_MODEL)
    return {"all_passed": all(t["passed"] for t in tests), "tests": tests}


@app.get("/api/v1/outputs")
def outputs_manifest():
    return json.loads((ROOT / "outputs" / "OUTPUTS_MANIFEST.json").read_text(encoding="utf-8"))

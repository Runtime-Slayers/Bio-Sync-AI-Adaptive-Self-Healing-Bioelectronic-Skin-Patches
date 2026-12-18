"""Zero-dependency HTTP & SSE Clinical Telemetry Server for BioSync-AI v3.0.

Run:
    python3 backend/server.py --port 8080
Then open http://127.0.0.1:8080 in a browser.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict
from urllib.parse import urlparse

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from biosync.digital_twin import (
    BioSyncLangGraphDispatcher,
    KalmanFilter1D,
    MicrofluidicValve,
    PharmacokineticTwin,
    run_closed_loop_twin,
    run_fmea_fault_injection,
)
from biosync.edge_ai import (
    CLASS_NAMES,
    FEATURE_NAMES,
    BioSyncNetTiny,
    extract_window_features,
    generate_physiological_windows,
)

# Train / load in-memory INT8 model once at startup
_X_raw, _y_all = generate_physiological_windows(n_samples=2000, window_size=128, seed=42)
_X_feat = np.array([extract_window_features(w) for w in _X_raw], dtype=np.float32)
_MODEL = BioSyncNetTiny(seed=42)
_MODEL.fit(_X_feat, _y_all, epochs=120, lr=0.025, batch_size=64, seed=42)


class BioSyncHandler(BaseHTTPRequestHandler):
    server_version = "BioSyncAI/3.0"

    def _send_json(self, payload: object, status: int = 200) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, object]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            html_path = ROOT / "dashboard" / "index.html"
            data = html_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if parsed.path == "/api/v1/health":
            self._send_json(
                {
                    "status": "ok",
                    "service": "BioSync-AI Clinical Digital Twin API",
                    "version": "3.0.0",
                    "model_params_int8": _MODEL.parameter_count,
                    "classes": CLASS_NAMES,
                }
            )
            return

        if parsed.path == "/api/v1/safety/fmea":
            tests = run_fmea_fault_injection(_MODEL)
            self._send_json({"all_passed": all(t["passed"] for t in tests), "tests": tests})
            return

        if parsed.path == "/api/v1/outputs":
            manifest_path = ROOT / "outputs" / "OUTPUTS_MANIFEST.json"
            if manifest_path.exists():
                self._send_json(json.loads(manifest_path.read_text(encoding="utf-8")))
            else:
                self._send_json({"error": "Run scripts/run_all_outputs.py first"}, status=404)
            return

        if parsed.path == "/api/v1/federated/summary":
            rep = ROOT / "outputs" / "reports" / "federated_learning_report.json"
            if rep.exists():
                self._send_json(json.loads(rep.read_text(encoding="utf-8")))
            else:
                self._send_json({"error": "Federated report not generated yet"}, status=404)
            return

        if parsed.path == "/api/v1/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            kf = KalmanFilter1D(q=0.5, r=15.0)
            valve = MicrofluidicValve()
            pk = PharmacokineticTwin()
            dispatcher = BioSyncLangGraphDispatcher(ai_model=_MODEL)
            buf = np.full(128, 800.0, dtype=np.float32)
            rng = np.random.default_rng(101)
            t0 = time.monotonic()

            try:
                for step in range(400):
                    t_s = time.monotonic() - t0
                    cyc = t_s % 65.0
                    if cyc < 10:
                        base = 780.0
                    elif cyc < 22:
                        base = 780.0 + (cyc - 10) * 140.0
                    elif cyc < 34:
                        base = 2460.0 + (cyc - 22) * 95.0
                    elif cyc < 46:
                        base = 3600.0 + (cyc - 34) * 28.0
                    else:
                        base = max(780.0, 3900.0 - (cyc - 46) * 260.0)
                    raw = float(np.clip(base + rng.normal(0.0, 25.0), 0, 4095))
                    filt = kf.update(raw)
                    buf = np.roll(buf, -1)
                    buf[-1] = filt
                    breach = 46.0 <= cyc < 48.0
                    dec = dispatcher.dispatch(filt, buf, breach, False, pk.cumulative_mg, pk.safety_window_cap_mg, 0.25)
                    ang = valve.command_angle(float(dec["target_angle_deg"]), t_s * 1000.0, hardware_breach=breach)
                    flow = valve.flow_ul_per_min(ang)
                    pk_st = pk.step((flow / 60.0) * 1e-3 * 2.0, 0.25)
                    payload = {
                        "step": step,
                        "time_s": round(t_s, 2),
                        "raw_adc": round(raw, 1),
                        "filtered_adc": round(filt, 1),
                        "state": dec["state"],
                        "confidence": dec["nn_confidence"],
                        "servo_angle_deg": round(ang, 1),
                        "flow_ul_min": round(flow, 3),
                        "pk_effect_mg_l": round(pk_st["c_effect_mg_l"], 4),
                        "early_warning": dec["early_warning"],
                        "top_feature": dec["top_shap_feature"],
                    }
                    self.wfile.write(f"data: {json.dumps(payload)}\n\n".encode("utf-8"))
                    self.wfile.flush()
                    time.sleep(0.25)
            except (BrokenPipeError, ConnectionResetError):
                return
            return

        self._send_json({"error": f"Unknown route: {parsed.path}"}, status=404)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            body = self._read_json_body()
        except Exception as exc:
            self._send_json({"error": f"Invalid JSON: {exc}"}, status=400)
            return

        if parsed.path == "/api/v1/predict":
            window = body.get("window_adc")
            if not isinstance(window, list) or len(window) < 16:
                self._send_json({"error": "window_adc must be a list of >=16 numeric samples"}, status=400)
                return
            arr = np.asarray(window, dtype=np.float32)
            breach = bool(body.get("breach_switch", False))
            pain = bool(body.get("pain_override", False))
            feat = extract_window_features(arr)
            res = _MODEL.infer_int8(feat)
            dispatcher = BioSyncLangGraphDispatcher(ai_model=_MODEL)
            dec = dispatcher.dispatch(float(np.mean(arr)), arr, breach, pain, 0.0, 12.0, 0.04)
            self._send_json(
                {
                    "predicted_class": CLASS_NAMES[res.predicted_class],
                    "probabilities": {CLASS_NAMES[i]: round(float(res.probabilities[i]), 4) for i in range(4)},
                    "confidence": round(res.confidence, 4),
                    "shap_attribution": {FEATURE_NAMES[i]: round(float(res.feature_importance[i]), 4) for i in range(8)},
                    "agent_decision": dec,
                }
            )
            return

        if parsed.path == "/api/v1/twin/simulate":
            duration_s = float(body.get("duration_s", 30.0))
            duration_s = max(5.0, min(120.0, duration_s))
            scenario = str(body.get("scenario", "deterioration_recovery"))
            sim = run_closed_loop_twin(_MODEL, duration_s=duration_s, dt_s=0.04, scenario=scenario, seed=42)
            self._send_json({"summary": sim["summary"], "sample_records": sim["records"][::10]})
            return

        self._send_json({"error": f"Unknown route: {parsed.path}"}, status=404)


def run_server(host: str = "127.0.0.1", port: int = 8080) -> None:
    httpd = ThreadingHTTPServer((host, port), BioSyncHandler)
    print(f"BioSync-AI v3.0 Studio & API serving on http://{host}:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="BioSync-AI v3.0 Clinical Telemetry Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    run_server(args.host, args.port)

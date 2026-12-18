"""Clinical Validation, Power Budget & LMIC Economic Metrics for BioSync-AI v3.0."""

from __future__ import annotations

from typing import Dict, List

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix


def clarke_error_grid_summary(ref_mg_dl: np.ndarray, est_mg_dl: np.ndarray) -> Dict[str, object]:
    """Compute MARD (%) and Clarke Error Grid Zones A-E percentages."""
    ref = np.asarray(ref_mg_dl, dtype=np.float64)
    est = np.asarray(est_mg_dl, dtype=np.float64)
    mard_pct = float(np.mean(np.abs(est - ref) / np.maximum(ref, 1.0)) * 100.0)
    mae_mg_dl = float(np.mean(np.abs(est - ref)))
    rmse_mg_dl = float(np.sqrt(np.mean((est - ref) ** 2)))

    zones = {"A": 0, "B": 0, "C": 0, "D": 0, "E": 0}
    for r, e in zip(ref, est):
        if (r <= 70 and e <= 70) or abs(e - r) <= 0.20 * r:
            zones["A"] += 1
        elif (r >= 180 and e <= 70) or (r <= 70 and e >= 180):
            zones["E"] += 1
        elif ((70 <= r <= 290) and e >= r + 110) or ((130 <= r <= 180) and e <= (7.0 / 5.0) * r - 182.0):
            zones["C"] += 1
        elif (r >= 240 and (70 <= e <= 180)) or (r <= 175 / 3 and (70 <= e <= 180)):
            zones["D"] += 1
        else:
            zones["B"] += 1

    total = max(1, len(ref))
    zone_pct = {k: round(100.0 * v / total, 2) for k, v in zones.items()}
    return {
        "n_samples": len(ref),
        "mard_pct": round(mard_pct, 2),
        "mae_mg_dl": round(mae_mg_dl, 2),
        "rmse_mg_dl": round(rmse_mg_dl, 2),
        "zone_counts": zones,
        "zone_pct": zone_pct,
        "clinically_safe_ab_pct": round(zone_pct["A"] + zone_pct["B"], 2),
    }


def compute_classification_metrics(y_true: np.ndarray, y_pred: np.ndarray, labels: List[str]) -> Dict[str, object]:
    cm = confusion_matrix(y_true, y_pred)
    rep = classification_report(y_true, y_pred, target_names=labels, output_dict=True, zero_division=0)
    return {
        "accuracy": round(float(rep["accuracy"]), 4),
        "macro_f1": round(float(rep["macro avg"]["f1-score"]), 4),
        "weighted_f1": round(float(rep["weighted avg"]["f1-score"]), 4),
        "confusion_matrix": cm.tolist(),
        "per_class": {lbl: rep[lbl] for lbl in labels if lbl in rep},
    }


def compute_power_battery_budget() -> Dict[str, object]:
    """Compute realistic LiPo 3.7V 200mAh power & battery endurance across duty cycles."""
    battery_wh = 3.7 * 0.200  # 0.74 Wh
    profiles = [
        {"mode": "Idle Monitoring (ESP32 light sleep + OLED dim + green LED)", "current_ma": 42.0, "voltage_v": 3.3, "duty": 0.75},
        {"mode": "Edge AI Inference Burst (25Hz INT8 MAC + Kalman)", "current_ma": 95.0, "voltage_v": 3.3, "duty": 0.15},
        {"mode": "Active Micro-Servo Dosing + NeoPixel", "current_ma": 340.0, "voltage_v": 5.0, "duty": 0.08},
        {"mode": "Peak Worst-Case (Servo stall + Full White LEDs + Siren)", "current_ma": 1150.0, "voltage_v": 5.0, "duty": 0.02},
    ]
    weighted_power_w = 0.0
    for p in profiles:
        p["power_w"] = round((p["current_ma"] / 1000.0) * p["voltage_v"], 4)
        weighted_power_w += p["power_w"] * p["duty"]

    runtime_hours = battery_wh / max(weighted_power_w, 1e-6)
    idle_only_hours = battery_wh / (0.042 * 3.3)
    return {
        "battery_spec": "3.7V 200mAh LiPo (0.74 Wh)",
        "weighted_avg_power_w": round(weighted_power_w, 4),
        "peak_power_w": round(max(p["power_w"] for p in profiles), 3),
        "typical_mixed_runtime_hours": round(runtime_hours, 2),
        "idle_monitoring_runtime_hours": round(idle_only_hours, 2),
        "profiles": profiles,
    }


def compute_cost_bom_analysis() -> Dict[str, object]:
    """Bill of Materials and LMIC Next-Billion volume scaling economics."""
    bom_1k = [
        {"ref": "U1", "component": "ESP32-S3-WROOM-1-N8", "unit_usd": 3.50},
        {"ref": "U2", "component": "SSD1306 128x64 OLED", "unit_usd": 1.20},
        {"ref": "U3", "component": "MCP6001 AFE Op-Amp + Passives", "unit_usd": 0.38},
        {"ref": "U4", "component": "AP2112K-3.3 LDO + MT3608 Boost", "unit_usd": 0.45},
        {"ref": "M1", "component": "SG90 Micro-Servo Actuator", "unit_usd": 0.80},
        {"ref": "D1-D16", "component": "WS2812B 16-LED Ring", "unit_usd": 0.60},
        {"ref": "BZ1+SW", "component": "Piezo Buzzer + Switches", "unit_usd": 0.25},
        {"ref": "BAT1", "component": "LiPo 3.7V 200mAh Pouch", "unit_usd": 0.75},
        {"ref": "SUB1", "component": "Vitrimer Self-Healing Substrate", "unit_usd": 2.00},
        {"ref": "OECT1", "component": "OECT 4x4 Biosensor Array", "unit_usd": 3.00},
        {"ref": "VALVE1", "component": "Microfluidic Reservoir & Pinch Valve", "unit_usd": 2.00},
        {"ref": "PCB+ENC", "component": "4-Layer Flex PCB + Medical Shell", "unit_usd": 1.90},
    ]
    base_bom = sum(item["unit_usd"] for item in bom_1k)
    tiers = {"1K": 1.00, "10K": 0.72, "100K": 0.48, "1M": 0.30, "10M": 0.22}
    volume_table = []
    for tier, mult in tiers.items():
        bom = base_bom * mult
        mfg = bom * 0.20
        cogs = bom + mfg
        retail = cogs * 2.5
        volume_table.append(
            {
                "volume": tier,
                "bom_usd": round(bom, 2),
                "mfg_overhead_usd": round(mfg, 2),
                "cogs_usd": round(cogs, 2),
                "target_retail_usd": round(retail, 2),
            }
        )
    return {"bom_1k_total_usd": round(base_bom, 2), "bom_items": bom_1k, "volume_tiers": volume_table}

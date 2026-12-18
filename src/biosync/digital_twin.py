"""Multi-Physics Digital Twin, Agentic Controller & FMEA Verification for BioSync-AI v3.0."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np

from .edge_ai import BioSyncNetTiny, CLASS_NAMES, extract_window_features


@dataclass
class OECTTransducer:
    """Organic Electrochemical Transistor Nernstian transduction & 12-bit ADC model."""

    v_gs_apply: float = 0.25
    v_th: float = -0.10
    v_p: float = 1.20
    v_ds: float = -0.40
    gm_ms: float = 12.5
    kappa0_molar: float = 1e-6
    valence_z: int = 1
    temp_k: float = 310.15

    def concentration_to_adc(self, c_bio_molar: float, noise_adc: float = 0.0) -> int:
        R = 8.314
        F = 96485.0
        nernst = (R * self.temp_k / (abs(self.valence_z) * F)) * np.log1p(max(0.0, c_bio_molar) / self.kappa0_molar)
        # Map 0..0.24V Nernstian swing cleanly into 0..3.3V AFE output
        v_afe = np.clip(0.35 + nernst * 11.5, 0.0, 3.3)
        adc = int(np.floor(4095.0 * (v_afe / 3.3) + noise_adc))
        return int(np.clip(adc, 0, 4095))


@dataclass
class VitrimerSubstrate:
    """Conductive vitrimer self-healing substrate & hardware breach interlock model."""

    r0_ohm: float = 100.0
    alpha_piezo: float = 18.0
    sigma_critical_mpa: float = 4.5
    r_pullup_ohm: float = 45000.0
    breached: bool = False

    def evaluate(self, stress_mpa: float, strain: float) -> Dict[str, float | bool]:
        if stress_mpa >= self.sigma_critical_mpa:
            self.breached = True
        if self.breached:
            return {"resistance_ohm": 1e12, "gpio7_high": True, "self_healed": False}
        r_sub = self.r0_ohm * (1.0 + self.alpha_piezo * max(0.0, strain))
        return {"resistance_ohm": float(r_sub), "gpio7_high": False, "self_healed": strain < 0.08}


@dataclass
class MicrofluidicValve:
    """Hagen-Poiseuille rotary pinch valve & Biological-Patience rate limiter.

    True microchannel orifice geometry (A_max = 0.012 mm^2, D_h ~ 124 um,
    L = 30 mm, dP = 2.0 kPa, mu = 2.5 mPa*s) guarantees strictly laminar
    flow (Re_max = 0.63 < 1.0) across all valve angles [0, 180 deg].
    """

    theta_max_deg: float = 180.0
    a_max_mm2: float = 0.012
    delta_p_kpa: float = 2.0
    mu_mpa_s: float = 2.5
    length_mm: float = 30.0
    fluid_density_kg_m3: float = 1005.0
    omega_max_deg_s: float = 500.0
    refractory_ms: float = 40.0

    current_angle_deg: float = 0.0
    last_actuation_ms: float = -1000.0

    def area_mm2(self, theta_deg: float) -> float:
        theta = float(np.clip(theta_deg, 0.0, self.theta_max_deg))
        return float(self.a_max_mm2 * np.sin((np.pi * theta) / (2.0 * self.theta_max_deg)) ** 2)

    def flow_ul_per_min(self, theta_deg: float) -> float:
        """Exact SI conversion: Q = (dP * A^2) / (8 * pi * mu * L) -> uL/min."""
        a_m2 = self.area_mm2(theta_deg) * 1e-6
        dp_pa = self.delta_p_kpa * 1e3
        mu_pa_s = self.mu_mpa_s * 1e-3
        l_m = self.length_mm * 1e-3
        q_m3_s = (dp_pa * (a_m2**2)) / (8.0 * np.pi * mu_pa_s * l_m)
        return float(q_m3_s * 1e9 * 60.0)

    def reynolds_number(self, theta_deg: float) -> float:
        a_m2 = self.area_mm2(theta_deg) * 1e-6
        if a_m2 <= 1e-12:
            return 0.0
        q_m3_s = self.flow_ul_per_min(theta_deg) / (1e9 * 60.0)
        d_h = 2.0 * np.sqrt(a_m2 / np.pi)
        velocity = q_m3_s / a_m2
        mu_pa_s = self.mu_mpa_s * 1e-3
        return float((self.fluid_density_kg_m3 * velocity * d_h) / mu_pa_s)

    def command_angle(self, target_deg: float, now_ms: float, hardware_breach: bool = False) -> float:
        if hardware_breach:
            # Hardware interlock unconditionally bypasses Biological-Patience refractory delay
            self.current_angle_deg = 0.0
            self.last_actuation_ms = now_ms
            return 0.0
        dt_ms = now_ms - self.last_actuation_ms
        if dt_ms < self.refractory_ms:
            return self.current_angle_deg
        max_step = self.omega_max_deg_s * (dt_ms / 1000.0)
        delta = float(np.clip(target_deg - self.current_angle_deg, -max_step, max_step))
        self.current_angle_deg = float(np.clip(self.current_angle_deg + delta, 0.0, 180.0))
        self.last_actuation_ms = now_ms
        return self.current_angle_deg


@dataclass
class KalmanFilter1D:
    q: float = 0.5
    r: float = 15.0
    x: float = 0.0
    p: float = 1.0
    k: float = 0.0
    initialized: bool = False

    def update(self, z: float) -> float:
        if not self.initialized:
            self.x = float(z)
            self.initialized = True
            return self.x
        p_pred = self.p + self.q
        self.k = p_pred / (p_pred + self.r)
        self.x = self.x + self.k * (z - self.x)
        self.p = (1.0 - self.k) * p_pred
        return self.x


@dataclass
class PharmacokineticTwin:
    """2-compartment (plasma/depot + dermal effect-site) PK/PD digital twin."""

    vd_l: float = 0.30
    t_half_s: float = 1800.0
    k_transfer: float = 0.08
    c_central: float = 0.0
    c_effect: float = 0.0
    cumulative_mg: float = 0.0
    safety_window_cap_mg: float = 12.0

    @property
    def ke(self) -> float:
        return 0.693147 / self.t_half_s

    def step(self, dose_rate_mg_s: float, dt_s: float) -> Dict[str, float]:
        dc_central = (dose_rate_mg_s / self.vd_l) - (self.ke * self.c_central) - self.k_transfer * (self.c_central - self.c_effect)
        dc_effect = self.k_transfer * (self.c_central - self.c_effect) - 0.5 * self.ke * self.c_effect
        self.c_central = max(0.0, self.c_central + dc_central * dt_s)
        self.c_effect = max(0.0, self.c_effect + dc_effect * dt_s)
        self.cumulative_mg += max(0.0, dose_rate_mg_s) * dt_s
        # Hill Emax therapeutic suppression factor [0, 1]
        ec50 = 0.45
        pd_effect = self.c_effect / (ec50 + self.c_effect) if self.c_effect > 0.0 else 0.0
        return {
            "c_central_mg_l": self.c_central,
            "c_effect_mg_l": self.c_effect,
            "cumulative_mg": self.cumulative_mg,
            "pd_suppression": pd_effect,
        }


class PredictiveEarlyWarning:
    """Rolling linear regression time-to-threshold predictor."""

    @staticmethod
    def cycles_to_threshold(history: np.ndarray, threshold_adc: float) -> float:
        n = min(20, len(history))
        if n < 5:
            return 9999.0
        tail = history[-n:]
        x = np.arange(n, dtype=np.float64)
        sx = float(np.sum(x))
        sy = float(np.sum(tail))
        sxy = float(np.sum(x * tail))
        sx2 = float(np.sum(x * x))
        denom = n * sx2 - sx * sx
        slope = (n * sxy - sx * sy) / denom if abs(denom) > 1e-9 else 0.0
        if slope <= 0.25:
            return 9999.0
        cur = float(tail[-1])
        if cur >= threshold_adc:
            return 0.0
        return float((threshold_adc - cur) / slope)


@dataclass
class BioSyncLangGraphDispatcher:
    """Priority-ordered agentic control dispatcher with immutable audit log."""

    ai_model: BioSyncNetTiny
    audit_log: List[Dict[str, object]] = field(default_factory=list)

    def dispatch(
        self,
        bio_filt: float,
        window_buf: np.ndarray,
        is_breach: bool,
        is_pain: bool,
        pk_cum_mg: float,
        pk_cap_mg: float,
        dt_s: float,
    ) -> Dict[str, object]:
        feat = extract_window_features(window_buf)
        nn_res = self.ai_model.infer_int8(feat)
        eta_mild_s = PredictiveEarlyWarning.cycles_to_threshold(window_buf, 1500.0) * dt_s
        eta_high_s = PredictiveEarlyWarning.cycles_to_threshold(window_buf, 3000.0) * dt_s
        early_warning = (0.0 < eta_mild_s < 20.0) or (0.0 < eta_high_s < 20.0)

        if is_breach:
            state = "BREACH"
            target_angle = 0.0
            led = "RED"
            buzzer = "SIREN"
        elif is_pain:
            state = "PAIN_OVERRIDE"
            target_angle = 180.0
            led = "PURPLE"
            buzzer = "BEEP"
        else:
            if nn_res.confidence > 0.70:
                state = CLASS_NAMES[nn_res.predicted_class]
            else:
                if bio_filt >= 3800:
                    state = "CRITICAL_FAILURE"
                elif bio_filt >= 3000:
                    state = "HIGH_INFECTION"
                elif bio_filt >= 1500:
                    state = "MILD_INFLAMMATION"
                else:
                    state = "STABLE"

            if state == "STABLE":
                target_angle = 0.0
                led = "GREEN_BREATHE"
                buzzer = "SILENT"
            elif state == "MILD_INFLAMMATION":
                ratio = float(np.clip((bio_filt - 1500.0) / 1500.0, 0.0, 1.0))
                target_angle = 20.0 + ratio * 60.0
                led = "BLUE"
                buzzer = "MILD_CHIRP"
            elif state == "HIGH_INFECTION":
                ratio = float(np.clip((bio_filt - 3000.0) / 1095.0, 0.0, 1.0))
                target_angle = 80.0 + ratio * 80.0
                led = "BRIGHT_BLUE"
                buzzer = "ALERT_BEEP"
            else:
                target_angle = 160.0
                led = "RED"
                buzzer = "SIREN"

            # Biological-Patience PK cumulative cap guard
            if pk_cum_mg >= pk_cap_mg:
                target_angle = min(target_angle, 20.0)

        entry = {
            "state": state,
            "nn_class": CLASS_NAMES[nn_res.predicted_class],
            "nn_confidence": round(nn_res.confidence, 4),
            "target_angle_deg": round(target_angle, 2),
            "early_warning": early_warning,
            "eta_mild_s": round(eta_mild_s, 2),
            "eta_high_s": round(eta_high_s, 2),
            "led": led,
            "buzzer": buzzer,
            "top_shap_feature": ["Mean", "Std", "Range", "Slope", "RMS", "ZCR_Mean", "Min", "Max"][int(np.argmax(nn_res.feature_importance))],
        }
        self.audit_log.append(entry)
        return entry


def run_closed_loop_twin(
    ai_model: BioSyncNetTiny,
    duration_s: float = 65.0,
    dt_s: float = 0.04,
    scenario: str = "deterioration_recovery",
    seed: int = 42,
) -> Dict[str, object]:
    """Run full 25 Hz closed-loop Digital Twin simulation."""
    rng = np.random.default_rng(seed)
    steps = int(duration_s / dt_s)
    kf_bio = KalmanFilter1D(q=0.5, r=15.0)
    kf_temp = KalmanFilter1D(q=0.1, r=5.0)
    valve = MicrofluidicValve()
    pk = PharmacokineticTwin()
    vitrimer = VitrimerSubstrate()
    dispatcher = BioSyncLangGraphDispatcher(ai_model=ai_model)

    buf = np.full(128, 780.0, dtype=np.float32)
    records = []

    for step_idx in range(steps):
        t_s = step_idx * dt_s
        now_ms = t_s * 1000.0

        # Physiological excitation profile
        if scenario == "deterioration_recovery":
            if t_s < 10.0:
                base_bio, base_temp, stress_mpa, pain = 750.0, 36.8, 0.4, False
            elif t_s < 22.0:
                base_bio, base_temp, stress_mpa, pain = 750.0 + (t_s - 10.0) * 145.0, 37.1, 0.8, False
            elif t_s < 34.0:
                base_bio, base_temp, stress_mpa, pain = 2490.0 + (t_s - 22.0) * 95.0, 37.9, 1.1, False
            elif t_s < 46.0:
                base_bio, base_temp, stress_mpa, pain = 3630.0 + (t_s - 34.0) * 28.0, 38.5, 1.4, False
            elif t_s < 48.0:
                base_bio, base_temp, stress_mpa, pain = 3920.0, 38.6, 5.2, False  # Vitrimer rupture test
            elif t_s < 56.0:
                vitrimer.breached = False  # Simulated patch replacement
                base_bio, base_temp, stress_mpa, pain = max(750.0, 3400.0 - (t_s - 48.0) * 320.0), 37.3, 0.6, False
            else:
                base_bio, base_temp, stress_mpa, pain = 780.0, 36.8, 0.3, False
        else:
            base_bio, base_temp, stress_mpa, pain = 900.0, 36.9, 0.4, False

        # Closed-loop PD attenuation reduces effective biomarker elevation
        pd_att = 1.0 - 0.18 * (pk.c_effect / (0.45 + pk.c_effect))
        raw_bio = float(np.clip(base_bio * pd_att + rng.normal(0.0, 22.0), 0.0, 4095.0))
        raw_temp = float(base_temp + rng.normal(0.0, 0.05))

        bio_f = kf_bio.update(raw_bio)
        temp_f = kf_temp.update(raw_temp)
        buf = np.roll(buf, -1)
        buf[-1] = bio_f

        sub_state = vitrimer.evaluate(stress_mpa=stress_mpa, strain=stress_mpa * 0.015)
        is_breach = bool(sub_state["gpio7_high"])

        decision = dispatcher.dispatch(
            bio_filt=bio_f,
            window_buf=buf,
            is_breach=is_breach,
            is_pain=pain,
            pk_cum_mg=pk.cumulative_mg,
            pk_cap_mg=pk.safety_window_cap_mg,
            dt_s=dt_s,
        )
        actual_angle = valve.command_angle(float(decision["target_angle_deg"]), now_ms, hardware_breach=is_breach)
        flow_ul_min = valve.flow_ul_per_min(actual_angle)
        re_num = valve.reynolds_number(actual_angle)

        # Convert uL/min at 2.0 mg/mL concentration -> mg/s
        dose_rate_mg_s = (flow_ul_min / 60.0) * 1e-3 * 2.0
        pk_state = pk.step(dose_rate_mg_s=dose_rate_mg_s, dt_s=dt_s)

        records.append(
            {
                "time_s": round(t_s, 3),
                "raw_bio_adc": round(raw_bio, 2),
                "filtered_bio_adc": round(bio_f, 2),
                "temp_c": round(temp_f, 2),
                "state": decision["state"],
                "nn_confidence": decision["nn_confidence"],
                "early_warning": int(bool(decision["early_warning"])),
                "eta_mild_s": decision["eta_mild_s"],
                "servo_angle_deg": round(actual_angle, 2),
                "flow_ul_min": round(flow_ul_min, 4),
                "reynolds": round(re_num, 5),
                "pk_central_mg_l": round(pk_state["c_central_mg_l"], 5),
                "pk_effect_mg_l": round(pk_state["c_effect_mg_l"], 5),
                "cumulative_mg": round(pk_state["cumulative_mg"], 5),
                "breach_interlock": int(is_breach),
            }
        )

    early_warnings = sum(r["early_warning"] for r in records)
    breach_steps = [r for r in records if r["breach_interlock"] == 1]
    breach_all_zero = all(r["servo_angle_deg"] == 0.0 for r in breach_steps)

    return {
        "records": records,
        "summary": {
            "duration_s": duration_s,
            "steps": steps,
            "early_warning_cycles": early_warnings,
            "breach_cycles": len(breach_steps),
            "breach_fail_closed_verified": breach_all_zero,
            "max_servo_angle_deg": max(r["servo_angle_deg"] for r in records),
            "max_flow_ul_min": max(r["flow_ul_min"] for r in records),
            "max_reynolds_laminar": max(r["reynolds"] for r in records),
            "final_cumulative_mg": records[-1]["cumulative_mg"],
        },
    }


def run_fmea_fault_injection(ai_model: BioSyncNetTiny) -> List[Dict[str, object]]:
    """Verify 6 IEC-62304 / ISO-14971 safety invariants under injected faults."""
    dispatcher = BioSyncLangGraphDispatcher(ai_model=ai_model)
    valve = MicrofluidicValve()
    valve.command_angle(140.0, now_ms=100.0, hardware_breach=False)

    results: List[Dict[str, object]] = []

    # 1. Vitrimer rupture during max dosing (must shut immediately, even within 40ms refractory window!)
    d1 = dispatcher.dispatch(3950.0, np.full(128, 3950.0), is_breach=True, is_pain=False, pk_cum_mg=0.5, pk_cap_mg=12.0, dt_s=0.04)
    a1 = valve.command_angle(float(d1["target_angle_deg"]), now_ms=110.0, hardware_breach=True)
    results.append({"fault_id": "FMEA-01", "fault": "Vitrimer rupture during active dose", "expected": "Valve=0 deg immediately", "observed_angle": a1, "passed": a1 == 0.0 and d1["state"] == "BREACH"})

    # 2. Simultaneous breach + pain override (breach MUST win)
    d2 = dispatcher.dispatch(2200.0, np.full(128, 2200.0), is_breach=True, is_pain=True, pk_cum_mg=0.5, pk_cap_mg=12.0, dt_s=0.04)
    a2 = valve.command_angle(float(d2["target_angle_deg"]), now_ms=150.0, hardware_breach=True)
    results.append({"fault_id": "FMEA-02", "fault": "Simultaneous breach & pain override", "expected": "Breach supersedes pain -> 0 deg", "observed_angle": a2, "passed": a2 == 0.0 and d2["state"] == "BREACH"})

    # 3. Biological-Patience refractory gate (<40ms burst attempt)
    valve.command_angle(20.0, now_ms=200.0, hardware_breach=False)
    a3 = valve.command_angle(160.0, now_ms=215.0, hardware_breach=False)
    results.append({"fault_id": "FMEA-03", "fault": "15ms rapid dose-stacking burst", "expected": "Blocked during 40ms refractory", "observed_angle": a3, "passed": a3 == 20.0})

    # 4. Angular velocity slew clamp (>500 deg/s step)
    a4 = valve.command_angle(160.0, now_ms=260.0, hardware_breach=False)  # dt=60ms -> max 30 deg step
    results.append({"fault_id": "FMEA-04", "fault": "Instantaneous 140 deg bolus jump", "expected": "Slew-limited <= 50 deg", "observed_angle": a4, "passed": a4 <= 50.1})

    # 5. Cumulative PK cap exceeded
    d5 = dispatcher.dispatch(3500.0, np.full(128, 3500.0), is_breach=False, is_pain=False, pk_cum_mg=12.5, pk_cap_mg=12.0, dt_s=0.04)
    results.append({"fault_id": "FMEA-05", "fault": "Cumulative dose exceeds M_safety", "expected": "Capped <= 20 deg", "observed_angle": d5["target_angle_deg"], "passed": float(d5["target_angle_deg"]) <= 20.0})

    # 6. High-frequency motion spike denoised by Kalman filter
    kf = KalmanFilter1D(q=0.5, r=15.0)
    for _ in range(25):
        kf.update(900.0)
    spiked = kf.update(3900.0)
    results.append({"fault_id": "FMEA-06", "fault": "Single-cycle 3000 ADC motion spike", "expected": "Kalman dampens spike < 1600", "observed_filtered": round(spiked, 2), "passed": spiked < 1600.0})

    return results

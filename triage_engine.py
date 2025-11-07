# backend/triage_engine.py (Definitive Final Version with Handoff Report AI)
import json
import random

class TriageEngine:
    def __init__(self, rules_filepath='triage_rules.json'):
        """Initializes the engine and the final, comprehensive Local AI."""
        with open(rules_filepath, 'r') as f:
            self.ruleset = json.load(f)
        self.thresholds = self.ruleset['thresholds']['adult']
        print("TRIAGE ENGINE: Final AI Brain Initialized. All features are online.")

        # This dictionary is the complete, creative brain of our Local AI.
        self.local_ai_responses = {
            # --- Handoff Report Content ---
            "dataset_overview": [
                "This dataset contains 12 synthetic patient profiles derived from the MIMIC-II waveform database. Each profile simulates a unique clinical encounter, including periods of stability, decline, and recovery to rigorously test the triage algorithm."
            ],
            "case_summary_template": [
                "This is a simulated case for Patient #{patient_id}, presenting a dynamic clinical picture designed to test responses to evolving vitals.",
                "Patient #{patient_id} represents a textbook case study. The data will demonstrate a clear progression through different stages of acuity.",
                "The clinical narrative for Patient #{patient_id} involves a sudden decompensation event, providing a robust test for the device's alert systems."
            ],

            # --- Triage Summaries ---
            "summary_Immediate": [
                "Patient presents with critical vital signs requiring immediate intervention and transport.",
                "Immediate life-threats detected; patient requires urgent medical attention.",
            ],
            "summary_Delayed": [
                "Patient shows borderline vital signs, urgent monitoring is advised.",
                "Vitals are concerning but not immediately life-threatening; requires close observation.",
            ],
            
            # --- Detailed Vital Explanations ---
            "HR_critical": ["Heart Rate (HR) is critical. A value this far outside the normal range indicates severe cardiac distress or shock, requiring immediate intervention."],
            "HR_warning": ["Heart Rate (HR) is borderline. This warrants close monitoring for trends indicating worsening cardiac strain or other underlying issues."],
            "HR_normal": ["Heart Rate (HR) is normal, suggesting stable cardiac function at this time."],
            "SpO2_critical": ["Oxygen Saturation (SpO2) is critical. A value below 90% indicates severe hypoxia, a life-threatening emergency requiring immediate oxygen support."],
            "SpO2_warning": ["Oxygen Saturation (SpO2) is borderline (90-93%). This indicates mild hypoxia and requires close monitoring for any downward trend."],
            "SpO2_normal": ["Oxygen Saturation (SpO2) is normal, indicating adequate oxygenation."],
            "RR_critical": ["Respiratory Rate (RR) is critical. An abnormal breathing rate this severe signals significant respiratory distress or impending failure."],
            "RR_warning": ["Respiratory Rate (RR) is elevated. This suggests the patient is working harder to breathe and may be developing respiratory distress."],
            "RR_normal": ["Respiratory Rate (RR) is normal, suggesting the patient's breathing is currently stable."],
            "PI_critical": ["Perfusion Index (PI) is critically low. This indicates poor peripheral perfusion, a key sign of systemic shock."],
            "PI_warning": ["Perfusion Index (PI) is low, which can be an early warning sign of circulatory problems. Correlate with other vital signs."],
            "PI_normal": ["Perfusion Index (PI) is adequate, suggesting good blood flow to the extremities."],
            "BFI_critical": ["Blood Flow Index (BFI) is critical. This reflects poor microvascular perfusion at the capillary level, an early and sensitive sign of developing shock."],
            "BFI_warning": ["Blood Flow Index (BFI) is borderline, suggesting a potential decrease in microvascular blood flow. This warrants close monitoring."],
            "BFI_normal": ["Blood Flow Index (BFI) is stable, indicating adequate blood flow at the capillary level."],
            "SignalTrust_critical": ["Signal Trust is critically low. The sensor reading is unreliable due to motion or poor contact. Vitals displayed are not accurate."],
            "SignalTrust_warning": ["Signal Trust is marginal. The signal has some interference, reducing confidence in the readings. Attempt to readjust the sensor."],
            "SignalTrust_normal": ["Signal Trust is high, indicating a clean, reliable sensor signal and high confidence in the displayed vitals."],
        }

    def classify(self, vitals):
        # This function remains unchanged and correct.
        if not vitals or vitals.get('HR', 0) == 0: return "Assess", ["Acquiring Signal..."]
        if vitals.get('SignalTrust', 100) < self.thresholds['SignalTrust']['unreliable_lt']: return "Assess", ["Signal unreliable"]
        if (vitals.get('HR', 75) >= self.thresholds['HR']['tachy_ge'] or vitals.get('HR', 75) <= self.thresholds['HR']['brady_le']): return "Immediate", [f"HR: {vitals.get('HR', 0)} bpm"]
        if (vitals.get('RR', 15) >= self.thresholds['RR']['immediate_high_ge'] or vitals.get('RR', 15) <= self.thresholds['RR']['immediate_low_le']): return "Immediate", [f"RR: {vitals.get('RR', 0)}"]
        if vitals.get('SpO2', 100) < self.thresholds['SpO2']['immediate_lt']: return "Immediate", [f"SpO2: {vitals.get('SpO2', 0)}%"]
        if vitals.get('tau_us', 0) > self.thresholds['BFI']['tau_immediate_gt_us']: return "Immediate", ["BFI Low"]
        if (self.thresholds['SpO2']['borderline_range'][0] <= vitals.get('SpO2', 100) <= self.thresholds['SpO2']['borderline_range'][1] or self.thresholds['RR']['borderline_range'][0] <= vitals.get('RR', 15) <= self.thresholds['RR']['borderline_range'][1]): return "Delayed", [f"RR: {vitals.get('RR', 0)}", f"SpO2: {vitals.get('SpO2', 0)}%"]
        return "Minor", ["Stable vitals"]

    def _get_random_response(self, key, default_text=""):
        response_list = self.local_ai_responses.get(key)
        if response_list and isinstance(response_list, list):
            return random.choice(response_list)
        return default_text

    def get_llm_summary(self, vitals, triage_class):
        print(f"LOCAL AI: Serving a dynamic summary for '{triage_class}'.")
        return self._get_random_response(f"summary_{triage_class}")

    def get_detailed_explanation(self, vital_label, current_value, history):
        status = "normal"
        v = current_value
        if vital_label == 'HR':
            if v >= 120 or v <= 50: status = "critical"
            elif v >= 100 or v < 60: status = "warning"
        elif vital_label == 'SpO2':
            if v < 90: status = "critical"
            elif v <= 93: status = "warning"
        elif vital_label == 'RR':
            if v >= 30 or v < 8: status = "critical"
            elif v >= 22: status = "warning"
        elif vital_label == 'PI':
            if v < 0.5: status = "critical"
            elif v < 1.0: status = "warning"
        elif vital_label == 'BFI':
            if v > 120: status = "critical"
            elif v > 95: status = "warning"
        elif vital_label == 'Signal Trust':
            if v < 50: status = "critical"
            elif v < 70: status = "warning"
        
        key_label = vital_label.replace(' ', '')
        key = f"{key_label}_{status}"
        
        print(f"LOCAL AI: Serving a dynamic explanation for '{key}'.")
        return self._get_random_response(key, "No local explanation available for this state.")
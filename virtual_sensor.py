# backend/virtual_sensor.py (Definitive Final Version with Realistic Waveform)
import numpy as np
import time
import pandas as pd
import random

class VirtualSensor:
    def __init__(self):
        """Initializes the sensor, loads all patient data, and prepares for simulation."""
        self.mode = 'simulation'
        self.patient_profile = 'Minor'
        self.start_time = time.time()
        self.active_patient_id = None
        self.patient_data_full = None
        self.active_patient_data = None
        self.playback_index = 0
        self.patient_ids = []

        try:
            self.patient_data_full = pd.read_csv('patient_data.csv')
            self.patient_ids = self.patient_data_full['PatientID'].unique()
            print(f"SENSOR: Multi-patient data loaded successfully for {len(self.patient_ids)} unique patients.")
        except FileNotFoundError:
            print("SENSOR: ERROR - patient_data.csv not found. Playback mode will be disabled.")
        except KeyError:
            print("SENSOR: ERROR - 'PatientID' column not found in patient_data.csv. Please regenerate the data.")
            self.patient_data_full = None

    def set_mode(self, new_mode):
        """Switches the sensor's mode of operation."""
        if new_mode in ['playback', 'simulation']:
            self.mode = new_mode
            if new_mode == 'playback' and self.patient_data_full is not None and len(self.patient_ids) > 0:
                self.active_patient_id = random.choice(self.patient_ids)
                self.active_patient_data = self.patient_data_full[self.patient_data_full['PatientID'] == self.active_patient_id].reset_index()
                self.playback_index = 0
                print(f"SENSOR: Switched to playback mode. Now simulating Patient #{self.active_patient_id}.")
            else:
                self.active_patient_id = None
                print(f"SENSOR: Switched to {self.mode} mode.")

    def set_profile(self, profile='Minor'):
        self.patient_profile = profile
        print(f"SENSOR: Switched to simulation profile: {profile}")

    def _generate_ppg_wave(self, vitals):
        """
        FINAL UPGRADE: Generates a single point for a medically realistic PPG waveform,
        including a dicrotic notch.
        """
        heart_rate = vitals.get("HR", 75)
        pi = vitals.get("PI", 2.0)
        
        # Beat duration in seconds
        beat_duration = 60.0 / heart_rate
        # Current position within a single heartbeat (0 to 1)
        cardiac_phase = (time.time() / beat_duration) % 1.0

        # --- Medically Realistic Waveform Formula ---
        # This formula combines multiple sine waves to create the characteristic PPG shape.
        # 1. Main systolic peak (the big upward wave)
        systolic_peak = np.sin(cardiac_phase * np.pi) ** 2
        # 2. Dicrotic notch (the small secondary bump)
        dicrotic_notch = 0.2 * np.sin(cardiac_phase * 2 * np.pi + 1.2 * np.pi) ** 18
        # 3. Diastolic component (the gradual downslope)
        diastolic_component = 0.4 * np.sin(cardiac_phase * np.pi - 0.5 * np.pi) ** 16

        # Combine the components
        wave = systolic_peak + dicrotic_notch - diastolic_component

        # Add some subtle noise to make it feel less perfect
        noise = np.random.normal(0, 0.03)
        
        # The final waveform point
        dc_component = 1.0
        ac_component = (pi / 100.0) * dc_component
        
        return dc_component + ac_component * (wave + noise)

    def get_vitals(self):
        """The main method to get the current vitals based on the active mode."""
        vitals = {}
        if self.mode == 'playback' and self.active_patient_data is not None:
            if self.playback_index >= len(self.active_patient_data):
                self.playback_index = 0
            vitals = self.active_patient_data.iloc[self.playback_index].to_dict()
            self.playback_index += 1
        else: # Simulation mode
            if self.patient_profile == 'Immediate': vitals = {"HR": 124, "SpO2": 88, "PI": 0.4, "RR": 32, "tau_us": 135, "SignalTrust": 78}
            elif self.patient_profile == 'Immediate (Bradycardia)': vitals = {"HR": 45, "SpO2": 94, "PI": 1.0, "RR": 10, "tau_us": 80, "SignalTrust": 98}
            elif self.patient_profile == 'Delayed': vitals = {"HR": 110, "SpO2": 92, "PI": 1.2, "RR": 24, "tau_us": 95, "SignalTrust": 90}
            elif self.patient_profile == 'Assess': vitals = {"HR": 0, "SpO2": 0, "PI": 0, "RR": 0, "tau_us": 0, "SignalTrust": 25}
            else: vitals = {"HR": 78, "SpO2": 98, "PI": 2.5, "RR": 16, "tau_us": 70, "SignalTrust": 98}
            
            if self.patient_profile not in ['Assess']:
                vitals['HR'] += np.random.randint(-3, 3)
                vitals['SpO2'] = max(min(vitals.get('SpO2', 98) + np.random.randint(-1, 1), 100), 85)
                vitals['RR'] += np.random.randint(-2, 2)
                vitals['PI'] = round(max(0.1, vitals.get('PI', 0) + np.random.uniform(-0.2, 0.2)), 2)
        
        vitals['ppg_point'] = self._generate_ppg_wave(vitals)
        return vitals
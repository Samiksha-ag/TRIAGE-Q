# backend/generate_data.py (Definitive Final Version)
import pandas as pd
import numpy as np
import uuid

def generate_single_patient_story(patient_id, total_points=2500):
    """Generates a single, cohesive clinical story for one patient."""
    phases = {
        'stable': np.random.uniform(0.1, 0.2),
        'decline': np.random.uniform(0.2, 0.4),
        'critical': np.random.uniform(0.15, 0.25),
    }
    phases['recovery'] = 1.0 - sum(phases.values())

    vitals_map = {
        'stable':   {'HR': (70, 85), 'SpO2': (97, 99), 'PI': (2.0, 3.5), 'RR': (14, 18), 'tau_us': (60, 80)},
        'decline':  {'HR': (90, 110), 'SpO2': (92, 95), 'PI': (1.0, 2.0), 'RR': (20, 26), 'tau_us': (90, 110)},
        'critical': {'HR': (120, 140),'SpO2': (85, 90), 'PI': (0.3, 0.9), 'RR': (28, 35), 'tau_us': (125, 145)},
        'recovery': {'HR': (85, 100), 'SpO2': (94, 97), 'PI': (1.5, 2.5), 'RR': (18, 22), 'tau_us': (80, 95)},
    }
    
    data = []
    current_vitals = {k: np.mean(v) for k, v in vitals_map['stable'].items()}

    for i in range(total_points):
        progress = i / total_points
        if progress < phases['stable']:
            phase = 'stable'
        elif progress < phases['stable'] + phases['decline']:
            phase = 'decline'
        elif progress < phases['stable'] + phases['decline'] + phases['critical']:
            phase = 'critical'
        else:
            phase = 'recovery'

        target_ranges = vitals_map[phase]
        for vital, target_range in target_ranges.items():
            target_value = np.random.uniform(*target_range)
            current_vitals[vital] += (target_value - current_vitals[vital]) * 0.1
        
        noisy_vitals = {
            'PatientID': patient_id,
            'Timestamp': i,
            'HR': int(current_vitals['HR'] + np.random.normal(0, 1.5)),
            'SpO2': max(min(int(current_vitals['SpO2'] + np.random.normal(0, 0.5)), 100), 80),
            'PI': round(max(current_vitals['PI'] + np.random.normal(0, 0.1), 0.1), 2),
            'RR': int(current_vitals['RR'] + np.random.normal(0, 1)),
            'tau_us': int(current_vitals['tau_us'] + np.random.normal(0, 2)),
            'SignalTrust': np.random.randint(92, 100)
        }
        data.append(noisy_vitals)
    return data

def generate_multi_patient_dataset(filename="patient_data.csv", num_patients=12):
    """Generates a dataset with multiple unique patient simulations."""
    print("--- Multi-Patient Synthetic Data Generator ---")
    all_patient_data = []
    for i in range(num_patients):
        # Generate a short, unique, random ID for each patient
        patient_id = str(uuid.uuid4()).split('-')[0].upper()
        print(f"Generating clinical story for Patient #{patient_id}...")
        all_patient_data.extend(generate_single_patient_story(patient_id))
    
    df = pd.DataFrame(all_patient_data)
    df.to_csv(filename, index=False)
    
    print(f"\nSUCCESS: '{filename}' created with data for {num_patients} unique patients.")
    print("This file will now be used for 'Real-Data Playback' mode.")
    print("--- Generator Finished ---")

if __name__ == "__main__":
    generate_multi_patient_dataset()
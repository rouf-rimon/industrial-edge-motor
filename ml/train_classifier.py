import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import joblib

from simulation.motor_simulator import IndustrialMotorSimulator
from firmware.dsp_pipeline import EmbeddedDSPPipeline

CLASSES = ['NORMAL', 'BEARING_FAULT', 'OVERLOAD', 'COOLING_FAILURE', 'SENSOR_FAULT']

def generate_dataset(samples_per_class=120):
    print('[*] Generating high-fidelity feature dataset...')
    dsp = EmbeddedDSPPipeline(window_size=256, sampling_rate_hz=1000.0)
    X, y = [], []
    
    for label_idx, label in enumerate(CLASSES):
        print(' -> Generating: ' + label)
        for rep in range(samples_per_class):
            sim = IndustrialMotorSimulator(sample_rate_hz=1000.0, seed=1000*label_idx + rep)
            sev = float(np.random.uniform(0.5, 1.0))
            load = float(np.random.uniform(12.0, 18.0))
            
            # Burn-in simulation time so cooling failures heat the stator
            warmup_steps = 2500 if label == 'COOLING_FAILURE' else 400
            for _ in range(warmup_steps):
                sim.step(load_torque=load, fault_type=label, severity=sev)
                
            vibs, currents = [], []
            for _ in range(256):
                d = sim.step(load_torque=load, fault_type=label, severity=sev)
                vibs.append(d['vibration_g'])
                currents.append(d['current_a'])
                
            feats = dsp.extract_features(vibs, currents, sim.rpm)
            
            row = [
                feats['current_rms'],
                feats['vib_rms'],
                feats['vib_peak'],
                feats['crest_factor'],
                feats['kurtosis'],
                d['temperature']
            ]
            X.append(row)
            y.append(label_idx)
            
    return np.array(X), np.array(y)

def train():
    X, y = generate_dataset(samples_per_class=100)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    
    print('[*] Retraining Random Forest...')
    clf = RandomForestClassifier(n_estimators=25, max_depth=7, random_state=42)
    clf.fit(X_train, y_train)
    
    y_pred = clf.predict(X_test)
    print('================ IMPROVED EVALUATION REPORT ================')
    print(classification_report(y_test, y_pred, target_names=CLASSES, digits=3))
    print('Confusion Matrix:')
    print(confusion_matrix(y_test, y_pred))
    print('============================================================')
    
    joblib.dump(clf, 'ml/rf_motor_model.joblib')
    print('[+] Saved fine-tuned model to ml/rf_motor_model.joblib')

if __name__ == '__main__':
    train()

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from simulation.motor_simulator import IndustrialMotorSimulator
from firmware.dsp_pipeline import EmbeddedDSPPipeline
from firmware.safety_engine import SafetyDecisionEngine

def run_integration_test():
    dsp = EmbeddedDSPPipeline(window_size=256, sampling_rate_hz=1000.0)
    engine = SafetyDecisionEngine()
    
    scenarios = [
        ('1. Nominal Healthy Run', 'NORMAL', 0.0, 14.0, 300),
        ('2. Bearing Spall Micro-Cracking', 'BEARING_FAULT', 0.85, 14.0, 300),
        ('3. Locked Rotor / Severe Overload', 'OVERLOAD', 1.0, 38.0, 300),
        ('4. Cooling Fin Blockage', 'COOLING_FAILURE', 0.90, 16.0, 2600),
        ('5. Sensor Wire Cut / Rail-to-Rail', 'SENSOR_FAULT', 1.0, 14.0, 300)
    ]
    
    print('================ INTEGRATED DECISION FUSION TEST ================')
    for name, f_type, sev, load, warmup in scenarios:
        sim = IndustrialMotorSimulator(sample_rate_hz=1000.0, seed=42)
        for _ in range(warmup):
            sim.step(load_torque=load, fault_type=f_type, severity=sev)
            
        vibs, currents = [], []
        for _ in range(256):
            d = sim.step(load_torque=load, fault_type=f_type, severity=sev)
            vibs.append(d['vibration_g'])
            currents.append(d['current_a'])
            
        feats = dsp.extract_features(vibs, currents, sim.rpm)
        feat_vec = [feats['current_rms'], feats['vib_rms'], feats['vib_peak'], feats['crest_factor'], feats['kurtosis'], d['temperature']]
        
        decision = engine.evaluate(feat_vec, d['temperature'])
        print('Scenario:    ' + name)
        print('State:       [' + decision['state'] + ']')
        print('Action/Cause:' + str(decision['cause']))
        print('ML Verdict:  ' + str(decision['ml_fault']) + ' (Conf: ' + str(round(decision['confidence']*100, 1)) + '%)')
        print('-' * 65)

if __name__ == '__main__':
    run_integration_test()

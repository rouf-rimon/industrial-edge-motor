import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import numpy as np
import matplotlib.pyplot as plt
from simulation.motor_simulator import IndustrialMotorSimulator
from firmware.dsp_pipeline import EmbeddedDSPPipeline

def test_dsp():
    sim = IndustrialMotorSimulator(sample_rate_hz=1000.0)
    dsp = EmbeddedDSPPipeline(window_size=256, sampling_rate_hz=1000.0)
    
    # 1. Collect Normal Data
    normal_vibs, normal_currents = [], []
    for _ in range(256):
        d = sim.step(load_torque=15.0, fault_type='NORMAL')
        normal_vibs.append(d['vibration_g'])
        normal_currents.append(d['current_a'])
    feat_normal = dsp.extract_features(normal_vibs, normal_currents, sim.rpm)
    
    # 2. Collect Bearing Fault Data
    fault_vibs, fault_currents = [], []
    for _ in range(256):
        d = sim.step(load_torque=15.0, fault_type='BEARING_FAULT', severity=0.8)
        fault_vibs.append(d['vibration_g'])
        fault_currents.append(d['current_a'])
    feat_fault = dsp.extract_features(fault_vibs, fault_currents, sim.rpm)
    
    # Print comparison table
    print('Feature            | NORMAL       | BEARING FAULT  | Ratio')
    print('-' * 60)
    for k in ['vib_rms', 'vib_peak', 'crest_factor', 'kurtosis', 'energy_bpfo', 'bpfo_ratio']:
        v_norm = feat_normal[k]
        v_flt = feat_fault[k]
        ratio = v_flt / (v_norm + 1e-9)
        print(f'{k:<18} | {v_norm:<12.4f} | {v_flt:<14.4f} | {ratio:.2f}x')
    
    # Plotting FFT Spectrum Comparison
    plt.figure(figsize=(10, 5))
    plt.plot(feat_normal['freqs'], feat_normal['fft_spectrum'], label='Normal State FFT', color='tab:blue', alpha=0.8)
    plt.plot(feat_fault['freqs'], feat_fault['fft_spectrum'], label='Bearing Fault FFT (Defect Harmonics)', color='tab:red', alpha=0.8)
    
    f_bpfo = (sim.rpm / 60.0) * 3.58
    plt.axvline(f_bpfo, color='black', linestyle='--', label=f'Theoretical BPFO ({f_bpfo:.1f} Hz)')
    
    plt.title('Vibration Frequency Spectrum (Real-Time 256-Point FFT)')
    plt.xlabel('Frequency (Hz)')
    plt.ylabel('Vibration Amplitude (g)')
    plt.xlim(0, 300)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig('dsp_fft_validation.png')
    print('[+] SUCCESS: FFT comparison saved as dsp_fft_validation.png')

if __name__ == '__main__':
    test_dsp()

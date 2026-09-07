import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

from simulation.motor_simulator import IndustrialMotorSimulator
from firmware.dsp_pipeline import EmbeddedDSPPipeline
from firmware.safety_engine import SafetyDecisionEngine

st.set_page_config(page_title='Edge-AI Motor Controller HMI', layout='wide')

st.title('Edge-AI Industrial Machine: Self-Diagnosing Motor Controller')
st.markdown('**Cyber-Physical Simulation and Hybrid Protection System**')

if 'sim' not in st.session_state:
    st.session_state.sim = IndustrialMotorSimulator(sample_rate_hz=1000.0)
    st.session_state.dsp = EmbeddedDSPPipeline(window_size=256, sampling_rate_hz=1000.0)
    st.session_state.engine = SafetyDecisionEngine()

st.sidebar.header('Fault Injection Panel')
fault_selection = st.sidebar.selectbox(
    'Operating Condition:',
    ['NORMAL', 'BEARING_FAULT', 'OVERLOAD', 'COOLING_FAILURE', 'SENSOR_FAULT']
)

default_sev = 0.85 if fault_selection != 'NORMAL' else 0.0
default_load = 36.0 if fault_selection == 'OVERLOAD' else 15.0

severity_slider = st.sidebar.slider('Severity:', 0.0, 1.0, default_sev)
load_slider = st.sidebar.slider('Mechanical Load (Nm):', 5.0, 45.0, default_load)

if st.sidebar.button('Reset System'):
    st.session_state.sim = IndustrialMotorSimulator(sample_rate_hz=1000.0)
    st.session_state.engine = SafetyDecisionEngine()
    st.rerun()

sim = st.session_state.sim
dsp = st.session_state.dsp
engine = st.session_state.engine

vibs, currents_a, times = [], [], []
for _ in range(256):
    d = sim.step(load_torque=load_slider, fault_type=fault_selection, severity=severity_slider)
    vibs.append(d['vibration_g'])
    currents_a.append(d['current_a'])
    times.append(d['time'])

feats = dsp.extract_features(vibs, currents_a, sim.rpm)
feat_vec = [feats['current_rms'], feats['vib_rms'], feats['vib_peak'], feats['crest_factor'], feats['kurtosis'], d['temperature']]
decision = engine.evaluate(feat_vec, d['temperature'])

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric('Motor Speed', f'{sim.rpm:.1f} RPM')
c2.metric('Current RMS', f'{feats["current_rms"]:.2f} A')
c3.metric('Stator Temp', f'{d["temperature"]:.1f} C')
c4.metric('Kurtosis', f'{feats["kurtosis"]:.2f}')

state = decision['state']
cause = decision['cause']

if state == 'NORMAL':
    c5.success('STATE: NORMAL')
elif state == 'WARNING':
    c5.warning('STATE: WARNING - ' + str(cause))
elif state == 'SENSOR_FAULT':
    c5.warning('STATE: SENSOR FAULT')
else:
    c5.error('STATE: EMERGENCY STOP - ' + str(cause))

st.markdown('---')

pcol1, pcol2 = st.columns(2)

with pcol1:
    st.subheader('Sensor Waveforms (Last 128 ms)')
    fig1, (ax_v, ax_i) = plt.subplots(2, 1, figsize=(6, 4), sharex=True)
    ax_v.plot(times[-128:], vibs[-128:], color='crimson')
    ax_v.set_ylabel('Vibration (g)')
    ax_v.grid(True, linestyle=':', alpha=0.6)
    
    ax_i.plot(times[-128:], currents_a[-128:], color='navy')
    ax_i.set_ylabel('Current (A)')
    ax_i.set_xlabel('Time (s)')
    ax_i.grid(True, linestyle=':', alpha=0.6)
    plt.tight_layout()
    st.pyplot(fig1)

with pcol2:
    st.subheader('256-Point FFT Vibration Spectrum')
    fig2, ax_fft = plt.subplots(figsize=(6, 4))
    ax_fft.plot(feats['freqs'], feats['fft_spectrum'], color='purple')
    f_bpfo = (sim.rpm / 60.0) * 3.58
    ax_fft.axvline(f_bpfo, color='black', linestyle='--', label=f'BPFO ({f_bpfo:.1f} Hz)')
    ax_fft.set_xlim(0, 300)
    ax_fft.set_xlabel('Frequency (Hz)')
    ax_fft.set_ylabel('Amplitude (g)')
    ax_fft.legend(loc='upper right')
    ax_fft.grid(True, linestyle=':', alpha=0.6)
    plt.tight_layout()
    st.pyplot(fig2)

st.markdown('---')
st.subheader('Edge Inference Diagnostics')
dcol1, dcol2 = st.columns([1, 2])
with dcol1:
    st.write('**Active State:** ' + str(decision['state']))
    st.write('**Classification:** ' + str(decision['ml_fault']))
    st.write('**Confidence:** ' + str(round(decision['confidence']*100, 1)) + '%')
    st.write('**Root Cause:** ' + str(decision['cause']))

with dcol2:
    if 'probabilities' in decision:
        st.bar_chart(decision['probabilities'])
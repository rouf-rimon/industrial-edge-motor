# Edge-AI Industrial Machine: Self-Diagnosing & Self-Protecting Motor Controller

A cyber-physical condition monitoring and hybrid protection system for three-phase industrial electric drives. The system couples a continuous-time induction motor simulation with embedded digital signal processing (DSP), deterministic functional safety interlocks, and machine-learning-based advisory diagnostics.

> **Hardware Deployment Readiness:** Developed with strict Hardware Abstraction Layer (HAL) separation and zero-dynamic-memory allocation principles. Demonstrable via physical plant simulation with zero external hardware prerequisites.

---

## Engineering Problem & Motivation

Modern industrial motor controllers face two conflicting requirements:
1. **Deterministic Safety:** Hard emergency shutdowns (overcurrent, thermal runaway) must occur within single-millisecond windows. Probabilistic ML cannot be trusted with life-safety contactors.
2. **Early Incipient Diagnostics:** High-frequency bearing raceway defects (BPFO/BPFI) and mechanical unbalance do not immediately exceed current thresholds but cause catastrophic failure if unaddressed.

This project implements an asymmetric protection model: **Deterministic C-level rules command safety trips, while edge ML models provide early degradation advisory warnings.**

---

## System Architecture

```
Physical Motor Dynamics (3-Phase Induction Plant)
  │
  ├── Current Shunt Models (Ia, Ib, Ic)
  ├── RTD Temperature Model (Twinding)
  └── Piezo Accelerometer Model (Vibration Accel)
         │
         ▼
Embedded DSP Feature Extractor (Sliding 256-sample window)
  │
  ├── Time-Domain: RMS, Peak, Crest Factor, Kurtosis
  └── Spectral-Domain: 256-point Hann FFT, BPFO Band Energy
         │
         ▼
┌─────────────────────────────────────────────────────────┐
│              HYBRID DECISION & PROTECTION               │
├────────────────────────────┬────────────────────────────┤
│  Deterministic Safety      │  Edge Diagnostic Classifier│
│  - Overcurrent (>200% RMS) │  - Random Forest (25 Trees)│
│  - Overtemp (>95°C)        │  - Bearing Wear Advisory   │
│  - Sensor Saturation Check │  - Cooling Loss Advisory   │
└─────────────┬──────────────┴─────────────┬──────────────┘
              │ (Instant Trip)             │ (Advisory)
              ▼                            ▼
       [ EMERGENCY_STOP ]          [ WARNING / DEGRADED ]
```

---

## Tech Stack

* **Embedded Logic:** Portable ISO C99 DSP/Safety patterns, Ring Buffering, Hann Windowing.
* **Physics Engine:** Python 3.11, NumPy (induction slip, torque, thermal mass ODE).
* **Signal Processing:** 256-Point FFT, Statistical Moments (Kurtosis, Crest Factor).
* **Machine Learning:** Scikit-Learn (Random Forest, 25 estimators, max depth 7).
* **Diagnostics Dashboard:** Streamlit, Matplotlib.

---

## Quick Start & Verification

### 1. Setup Environment
```bash
git clone https://github.com/your-username/industrial-edge-motor.git
cd industrial-edge-motor
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Test Suites
```bash
# Physics & Sensor Verification
python3 tests/run_simulation_test.py

# DSP & Spectral Band Verification
python3 tests/run_dsp_test.py

# Integrated Decision Fusion & Safety Trips
python3 tests/run_safety_test.py
```

### 3. Launch Interactive Dashboard
```bash
streamlit run dashboard/app.py
```
Navigate to `http://localhost:8501` to interact with real-time waveform feeds, FFT spectrums, and dynamic fault injection controls.
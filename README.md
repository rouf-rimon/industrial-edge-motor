[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://industrial-edge-motor.streamlit.app)

# Edge-AI Industrial Motor Controller: Self-Diagnosing & Self-Protecting

An industrial condition-monitoring and asymmetric protection system for 3-phase electric drives. Couples continuous-time motor plant dynamics (slip, thermal ODEs, bearing defect kinematics) with embedded DSP (Kurtosis, Crest Factor, 256-point Hann FFT). Combines deterministic SIL-style safety interlocks (< 1 ms overcurrent/overtemperature trip) with an advisory Random Forest ML classifier for early degradation diagnosis.

---

## The Engineering Problem

Modern industrial drives often rely on software intelligence or machine learning for safety monitoring. In high-power electrical systems, routing safety checks through probabilistic models violates functional safety standards (such as IEC 61508). This project enforces an **asymmetric architecture**: hard safety limits execute deterministically in fast C-level loops, while machine learning acts strictly in an advisory role for predictive maintenance.

---

## System Architecture

```text
+-------------------------------------------------------+
|  Physical Motor Dynamics (Induction Plant Simulation)  |
|  - Slip Dynamics, Thermal Mass ODE, Fault Generator   |
+---------------------------+---------------------------+
                            | (Ia, Ib, Ic, Temp, Vib)
                            v
+-------------------------------------------------------+
|  Embedded DSP Pipeline (256-Sample Window @ 1 kHz)     |
|  - Time-Domain: RMS, Peak, Crest Factor, Kurtosis     |
|  - Frequency-Domain: 256-pt Hann FFT & Harmonic Peak  |
+---------------------------+---------------------------+
                            |
             +--------------+--------------+
             |                             |
             v                             v
+-------------------------+   +-------------------------+
| Deterministic Safety    |   | Edge Diagnostic AI      |
| Engine (SIL-Style C99)  |   | (Random Forest, 25 T)   |
| - Overcurrent (>16A RMS)|   | - Early Bearing Spall   |
| - Overtemp (>95°C)      |   | - Cooling Fin Loss      |
| - Sensor Clamped Check  |   | - Soft Severity Scoring |
+------------+------------+   +------------+------------+
             |                             |
             v (Highest Priority)          v (Advisory)
     [ EMERGENCY_STOP ]             [ WARNING / ALARM ]

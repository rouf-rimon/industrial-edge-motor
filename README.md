# Industrial Edge Motor Condition Monitoring

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Edge AI](https://img.shields.io/badge/edge-ML%20%2B%20FFT-purple)
![Status](https://img.shields.io/badge/status-simulation%20%2B%20firmware--ready-orange)
![Domain](https://img.shields.io/badge/domain-predictive%20maintenance-teal)

**Listening to a motor before it fails.** Vibration and current signatures
are analysed at the edge — FFT features, bearing-fault frequencies and a
compact classifier — so a maintenance alert is raised by the device on the
machine, not by a dashboard someone remembers to check.

> **Honest status.** The signal processing and classifier in this repository
> run on **simulated** motor data with injected faults. The firmware is
> **firmware-ready design**: the sensing/processing architecture, sampling
> budget and alert path are specified and the algorithms are written to be
> ported, but no physical motor has been instrumented yet and no
> real-world diagnostic accuracy is claimed. Simulation first, measured
> hardware next — in that order, on purpose.

<!-- Spectrum figure: embed the generated FFT plot here once it is committed
     to the repo, e.g. ![Vibration spectrum with BPFO/BPFI markers](docs/spectrum.png)
     The figure should show healthy vs outer-race-fault spectra with the
     characteristic frequencies annotated — it is the single most convincing
     image this project can show a recruiter. -->

## Why edge, why now

A failed bearing in a production line costs orders of magnitude more than
the sensor that would have caught it — but streaming raw vibration to the
cloud costs bandwidth, latency and trust. The design point here is the one
German Mittelstand automation actually buys: a small device on the motor,
features extracted locally, only health state and alerts on the network
(MQTT/Modbus), raw waveforms kept for the moments that matter.

## Approach

```
Accelerometer + current clamp
        │  (sampling budget in docs: ≥ 2.56 kHz vibration for
        │   bearing tones, current for MCSA sidebands)
        ▼
Windowing + FFT ──► envelope spectrum (demodulated bearing tones)
        │
        ▼
Physics features    BPFO / BPFI / BSF amplitudes, 1×/2× running speed,
        │           current sidebands at f_s ± k·f_r, RMS, kurtosis,
        │           crest factor, temperature trend
        ▼
Classifier          compact model, int8-quantisable, sized for MCU flash
        │
        ▼
Health state + RUL trend ──► MQTT / Modbus alert, local LED/relay option
```

The features are chosen from rotating-machinery physics, not learned from
scratch: bearing characteristic frequencies (BPFO, BPFI) are computable from
geometry and shaft speed, and motor current signature analysis (MCSA)
sidebands reveal rotor-bar faults without opening the machine. A model that
starts from physics needs far less labelled failure data — which is
fortunate, because nobody has a large labelled dataset of their own motors
failing.

## Design decisions

<!-- Rename note: the original file was called "design-decisions " with a
     trailing space in the filename, which breaks links on some systems and
     looks careless in a repo listing. Rename it to docs/design-decisions.md
     (git mv "design-decisions " docs/design-decisions.md) and link it here. -->

Key decisions (full rationale in `docs/design-decisions.md` after the rename
noted above):

- **Envelope analysis over raw FFT** for bearing tones: the fault signature
  is amplitude modulation of a structural resonance; demodulation moves it
  to baseband where it is unambiguous.
- **Current as a second channel:** a clamp is cheaper than a second
  accelerometer and sees electrical faults vibration misses.
- **Features + small model over end-to-end deep learning:** auditable,
  MCU-sized, and defensible in a design review.
- **Alert on trend, not instant:** health-state trending with hysteresis
  avoids the false-alarm fatigue that kills condition-monitoring projects.

## Limitations

- Simulated faults are cleaner than real ones; expect a domain gap and
  budget a calibration phase on any real machine.
- Single operating point assumed; variable-speed drives need order tracking
  (resampling by shaft angle) before FFT features are comparable.
- No sensor-mounting study yet — mounting stiffness moves resonances and
  therefore the envelope band.
- RUL trending is a health-index extrapolation, not a certified remaining-life
  prediction.

## Roadmap

1. Commit the spectrum figure (healthy vs fault, annotated BPFO/BPFI).
2. Rename `design-decisions ` → `docs/design-decisions.md`; link from here.
3. Bench rig: small induction motor, seeded bearing fault, real recordings.
4. Order tracking for variable speed; ESP32/STM32 firmware port.
5. Modbus register map so a PLC can consume the health state directly.

*Part of a flagship electrical-engineering portfolio: embedded systems,
power electronics, automation, robotics and edge AI — simulation first,
measured hardware next, honest numbers throughout.*

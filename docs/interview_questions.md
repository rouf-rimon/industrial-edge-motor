# Technical Interview Preparation Guide
## 40 Questions on Embedded Systems, DSP, Motors, Functional Safety & Edge AI

---

### Category 1: Electric Motors & Physics Dynamics

**Q1: What type of motor was simulated, and why?**
* **Short Answer:** A 3-phase squirrel-cage induction motor (SCIM).
* **Deep Answer:** SCIMs represent over 80% of fixed-speed and inverter-driven industrial prime movers. Their degradation modes (rotor slip variation, bearing defects, winding overheating) provide the standard benchmark for industrial condition monitoring (DIN ISO 10816).
* **Interviewer Goal:** Checking if you understand industrial application context over hobby-grade projects.

**Q2: What is motor slip?**
* **Short Answer:** The difference between synchronous magnetic field speed and mechanical rotor speed.
* **Deep Answer:** Synchronous speed for a 4-pole motor at 50 Hz is Ns = 120f/p = 1500 RPM. Under load, the rotor must lag behind Ns to induce current in the rotor bars. Slip s = (Ns - Nr) / Ns. In our simulation, slip increases linearly with mechanical brake torque.

**Q3: Why does current increase when mechanical load increases?**
* **Short Answer:** Heavier loads slow the rotor, increasing slip and reducing back-EMF, which draws more stator current.
* **Deep Answer:** When load torque exceeds motor torque, the rotor decelerates. Higher relative velocity between the stator field and rotor bars induces larger rotor currents and counter-magnetomotive force, demanding increased stator supply current to balance the air-gap torque equation.

**Q4: How does a cooling fan failure behave thermally?**
* **Short Answer:** Current remains nominal while temperature rises exponentially.
* **Deep Answer:** Electric motor losses obey P_loss = I^2 * R + P_iron. Normally, forced-air convection balances this heat. When fins or cowl fans clog, convective heat transfer drops significantly, causing the winding temperature to climb without an initial increase in current.

**Q5: What are the characteristic bearing defect frequencies?**
* **Short Answer:** BPFO (outer race), BPFI (inner race), BSF (ball spin), and FTF (cage).
* **Deep Answer:** Defect frequencies depend on shaft speed and bearing geometry. BPFO (Ball Pass Frequency Outer Race) typically falls between 3.0x and 4.0x rotational speed. When rolling elements strike a raceway spall, periodic shock pulses ring the housing resonance.

---

### Category 2: Digital Signal Processing (DSP)

**Q6: Why extract features instead of feeding raw 10 kHz vibration directly into an AI model?**
* **Short Answer:** Bandwidth, RAM limitations, and computational feasibility on microcontrollers.
* **Deep Answer:** 10 kHz raw sampling produces 10,000 floats per second per channel. Edge MCUs cannot store or process deep temporal convolutional networks in real time. DSP reduces high-dimensional data into a compact 6-parameter feature vector while preserving physical fault signatures.

**Q7: What is Kurtosis, and why is it effective for bearing diagnosis?**
* **Short Answer:** The 4th standardized statistical moment measuring signal peakedness.
* **Deep Answer:** Nominal Gaussian vibration has a Kurtosis of approx. 3.0. Micro-cracks produce sharp, high-amplitude, low-duty-cycle impact spikes that heavily weight the 4th power deviations, pushing Kurtosis above 5.0 to 12.0+ long before RMS energy changes.

**Q8: What is Crest Factor?**
* **Short Answer:** Peak value divided by RMS value.
* **Deep Answer:** Crest Factor = X_peak / X_RMS. It detects whether vibration energy is distributed continuously (unbalance, loose feet) or concentrated in sharp impulses (early bearing spalling).

**Q9: Why apply a Hann window before calculating the FFT?**
* **Short Answer:** To prevent spectral leakage.
* **Deep Answer:** The Discrete Fourier Transform assumes infinite periodicity of the sample window. Non-integer period boundaries cause sharp discontinuities, spilling energy across neighboring bins (spectral leakage). A Hann window attenuates the boundary samples to zero, sharpening spectral peaks.

**Q10: What is the frequency resolution of a 256-point FFT at 1000 Hz sampling?**
* **Short Answer:** Delta_f = 3.906 Hz.
* **Deep Answer:** Delta_f = fs / N = 1000 / 256 = 3.90625 Hz. Bins appear at multiples of 3.9 Hz.

---

### Category 3: Embedded Systems & Architecture

**Q11: Why is dynamic memory allocation (malloc/free) avoided in industrial firmware?**
* **Short Answer:** Non-deterministic execution time and heap fragmentation.
* **Deep Answer:** In safety-critical embedded systems (MISRA-C, ISO 26262, IEC 61508), malloc can fail unpredictably due to heap fragmentation. Memory exhaustion leads to system crashes. All buffers in this architecture are statically allocated.

**Q12: How would sensor data transfer from ADC pins to memory in an STM32 MCU?**
* **Short Answer:** Circular DMA with double buffering (ping-pong buffers).
* **Deep Answer:** The ADC runs triggered by a hardware timer. Direct Memory Access (DMA) streams conversions directly into SRAM without CPU intervention. A half-transfer interrupt processes Buffer A while DMA fills Buffer B, ensuring zero dropped samples.

**Q13: What task execution rates would you assign in firmware?**
* **Short Answer:** 1 kHz for safety/ADC, 100 Hz for filtering, 10–20 Hz for ML/diagnostics, 1 Hz for telemetry.
* **Deep Answer:** Hard safety trips require sub-millisecond reaction times. DSP and feature calculations require 100–256 sample windows, running at lower rates. ML inference runs as a background advisory task.

**Q14: How do you prevent integer overflow in fixed-point DSP?**
* **Short Answer:** Headroom bits, Q-format scaling, and saturation arithmetic.
* **Deep Answer:** Operations use Q15 or Q31 formats with saturation instructions (e.g., ARM Cortex-M __SSAT) to clamp at boundaries rather than wrapping around.

**Q15: How would this C-code deploy to bare-metal hardware?**
* **Short Answer:** By swapping hal_simulated.c with target-specific register/driver calls.
* **Deep Answer:** All algorithms sit behind a Hardware Abstraction Layer (hal_adc.h, hal_timer.h). Porting to an STM32 involves mapping HAL functions to STM32 Low-Layer (LL) peripheral registers.

---

### Category 4: Functional Safety & Decision Fusion

**Q16: Can machine learning make emergency shutdown decisions in an IEC 61508 system?**
* **Short Answer:** No.
* **Deep Answer:** Functional safety standards require provable, deterministic worst-case execution time and testable failure boundaries. Neural networks and tree ensembles are probabilistic black boxes that cannot be formally certified for SIL-3/4 trip circuits.

**Q17: How is safety and ML separated in your architecture?**
* **Short Answer:** Asymmetric priority: Hard C-level rules override everything; ML only provides advisory warnings.
* **Deep Answer:** Safety rules execute in the highest-priority interrupt context. If current or temperature limits are breached, contactor disconnect logic fires immediately. ML inference operates as a low-priority diagnostic task.

**Q18: What is a sensor validity check, and why is it needed before running inference?**
* **Short Answer:** Detecting broken, disconnected, or clamped sensors to prevent false alarms.
* **Deep Answer:** Feeding a clamped ADC signal into an ML model will produce invalid predictions. Signal integrity checks (range validation, variance checks) flag sensor faults first and inhibit ML inference.

**Q19: What is the role of the state machine?**
* **Short Answer:** To manage system transitions safely (NORMAL, WARNING, EMERGENCY_STOP).
* **Deep Answer:** The finite state machine eliminates race conditions and enforces clear operational rules, such as requiring manual acknowledgment to clear an emergency stop.

**Q20: What is an I^2t protection curve?**
* **Short Answer:** An inverse-time thermal overcurrent protection curve.
* **Deep Answer:** Conductors tolerate mild overcurrents longer than severe overcurrents. The controller integrates the square of current over time (integral of I^2 dt) to match motor thermal limits without nuisance tripping on brief startup surges.

---

### Category 5: Machine Learning & Edge Diagnostics

**Q21: Why choose Random Forest over Deep Neural Networks?**
* **Short Answer:** Interpretability, small footprint, low compute requirements, and no matrix math hardware needed.
* **Deep Answer:** Random Forests transpile into simple nested if-else branches in C. They require no floating-point matrix multiplication units, use minimal SRAM, and provide explainable feature splits.

**Q22: How do you avoid data leakage during feature engineering?**
* **Short Answer:** Compute feature scaling and splits strictly within training folds.
* **Deep Answer:** Windowing and feature normalization parameters must be calculated on the training set alone, then applied unchanged to the validation and test sets.

**Q23: What metrics matter when evaluation classes are imbalanced?**
* **Short Answer:** Precision, Recall, and Macro-F1 score (not overall accuracy).
* **Deep Answer:** High overall accuracy can mask zero detections on rare failure modes. Precision prevents false maintenance dispatches, while Recall ensures real defects are not missed.

**Q24: What causes false positives in vibration diagnostic models?**
* **Short Answer:** External mechanical shocks, transient load changes, or gear mesh noise.
* **Deep Answer:** External impacts momentarily elevate Kurtosis. Incorporating multi-window voting (e.g., fault must persist for 3 consecutive windows) filters out transient disturbances.

**Q25: What is TinyML?**
* **Short Answer:** Running machine learning inference locally on low-power microcontrollers.
* **Deep Answer:** TinyML applies quantization (FP32 to INT8), pruning, and optimized assembly kernels (ARM CMSIS-NN) to execute models in tens of kilobytes of SRAM.

---

### Additional Practice Questions (Q26–Q40)

* **Q26:** How does phase unbalance affect an electric motor? (*Induces negative-sequence current, creating counter-torque and extra heating.*)
* **Q27:** What is the difference between active power, reactive power, and apparent power?
* **Q28:** What is Aliasing, and how does the Nyquist theorem address it? (*fs > 2 * f_max; antialiasing low-pass analog filters.*)
* **Q29:** What happens when an accelerometer cable is cut? (*ADC pulls to ground or rail; detected by variance approx. 0.*)
* **Q30:** What is the physical meaning of negative-sequence current?
* **Q31:** Why is CAN bus preferred over SPI or I2C for industrial communications? (*Differential signaling, high noise immunity, hardware arbitration, error confinement.*)
* **Q32:** How does CAN bus arbitration work? (*Dominant 0 overwrites recessive 1; lowest message ID wins priority without corruption.*)
* **Q33:** How does MQTT fit into an industrial architecture? (*Lightweight publish-subscribe protocol bridging field gateways to supervisory platforms.*)
* **Q34:** What is the difference between polling and interrupt-driven sensor reads?
* **Q35:** What is a watchdog timer (WDT), and how does it protect the system? (*Hardware timer that resets the MCU if firmware hangs.*)
* **Q36:** What is the purpose of an antialiasing analog filter before an ADC?
* **Q37:** What is the Crest Factor of a pure sine wave? (*sqrt(2) approx. 1.414.*)
* **Q38:** What is the difference between outer race (BPFO) and inner race (BPFI) defects? (*Inner race rotates with the shaft, causing amplitude modulation with shaft frequency.*)
* **Q39:** Why are decision trees fast on microcontrollers? (*They compile directly into branch instructions without transcendental math.*)
* **Q40:** How would you implement field updates for the ML model? (*Dual-bank Flash bootloader with signed firmware images.*)
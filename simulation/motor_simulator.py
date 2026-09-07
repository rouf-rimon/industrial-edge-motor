import numpy as np

class IndustrialMotorSimulator:
    def __init__(self, sample_rate_hz=1000.0, seed=42):
        self.fs = sample_rate_hz
        self.dt = 1.0 / sample_rate_hz
        np.random.seed(seed)
        
        self.nominal_rpm = 1450.0
        self.rated_torque = 25.0
        self.rated_current_rms = 8.0
        self.ambient_temp = 25.0
        self.thermal_tau = 30.0
        
        self.rpm = self.nominal_rpm
        self.winding_temp = self.ambient_temp
        self.phase_angle = 0.0
        self.time_sec = 0.0
        self.bpfo_multiplier = 3.58

    def step(self, load_torque=15.0, fault_type="NORMAL", severity=0.0):
        self.time_sec += self.dt
        
        slip_rpm = (load_torque / self.rated_torque) * 50.0
        target_rpm = 1500.0 - slip_rpm
        
        if fault_type == "OVERLOAD":
            target_rpm -= 120.0 * severity
            effective_load = load_torque * (1.0 + 1.5 * severity)
        else:
            effective_load = load_torque
            
        self.rpm += (target_rpm - self.rpm) * (self.dt / 0.1)

        base_current_rms = self.rated_current_rms * (0.3 + 0.7 * (effective_load / self.rated_torque))
        unbalance_factor = 1.0 + (0.5 * severity) if fault_type == "ELECTRICAL_UNBALANCE" else 1.0
            
        self.phase_angle += 2.0 * np.pi * 50.0 * self.dt
        current_noise = np.random.normal(0, 0.08)
        current_a = np.sqrt(2) * base_current_rms * np.sin(self.phase_angle) + current_noise
        current_b = np.sqrt(2) * base_current_rms * np.sin(self.phase_angle - 2*np.pi/3) + current_noise
        current_c = np.sqrt(2) * (base_current_rms * unbalance_factor) * np.sin(self.phase_angle + 2*np.pi/3) + current_noise

        cooling_efficiency = max(0.1, 1.0 - (0.85 * severity)) if fault_type == "COOLING_FAILURE" else 1.0
        heat_input = 20.0 * ((base_current_rms / self.rated_current_rms) ** 2)
        heat_dissipated = (self.winding_temp - self.ambient_temp) * cooling_efficiency
        dTemp = (heat_input - heat_dissipated) / self.thermal_tau
        self.winding_temp += dTemp * self.dt
        temp_reading = self.winding_temp + np.random.normal(0, 0.15)

        f_rot = self.rpm / 60.0
        vib_baseline = 0.3 * np.sin(2.0 * np.pi * f_rot * self.time_sec)
        vib_noise = np.random.normal(0, 0.25)
        
        bearing_impacts = 0.0
        if fault_type == "BEARING_FAULT" and severity > 0.0:
            f_bpfo = f_rot * self.bpfo_multiplier
            decay = np.exp(-((self.time_sec * f_bpfo) % 1.0) * 15.0)
            bearing_impacts = severity * 6.5 * decay * np.sin(2.0 * np.pi * 2800.0 * self.time_sec)
            
        vibration_accel = 15.95 if fault_type == "SENSOR_FAULT" else (vib_baseline + bearing_impacts + vib_noise)

        return {
            "time": self.time_sec,
            "rpm": self.rpm + np.random.normal(0, 1.2),
            "current_a": current_a,
            "current_b": current_b,
            "current_c": current_c,
            "temperature": temp_reading,
            "vibration_g": vibration_accel
        }

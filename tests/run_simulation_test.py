import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import matplotlib.pyplot as plt
from simulation.motor_simulator import IndustrialMotorSimulator

def test_simulation():
    sim = IndustrialMotorSimulator(sample_rate_hz=1000.0)
    samples = 3000
    times, currents, temps, vibs = [], [], [], []
    
    print('[*] Running physics simulation for 3.0 seconds...')
    for i in range(samples):
        if i < 1500:
            data = sim.step(load_torque=18.0, fault_type="NORMAL")
        else:
            data = sim.step(load_torque=18.0, fault_type="BEARING_FAULT", severity=0.8)
            
        times.append(data["time"])
        currents.append(data["current_a"])
        temps.append(data["temperature"])
        vibs.append(data["vibration_g"])
        
    print('[+] Generating validation plot...')
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    
    ax1.plot(times, currents, color='tab:blue')
    ax1.set_ylabel('Current A (A)')
    ax1.set_title('Motor Phase A Current (Nominal Load)')
    ax1.grid(True)
    
    ax2.plot(times, vibs, color='tab:red')
    ax2.axvline(1.5, color='black', linestyle='--', label='Bearing Fault Injected (t=1.5s)')
    ax2.set_ylabel('Vibration (g)')
    ax2.set_title('Radial Vibration Acceleration (Sharp Spikes Appear After Fault)')
    ax2.legend()
    ax2.grid(True)
    
    ax3.plot(times, temps, color='tab:orange')
    ax3.set_ylabel('Winding Temp (°C)')
    ax3.set_xlabel('Time (s)')
    ax3.set_title('Stator Winding Temperature Rise')
    ax3.grid(True)
    
    plt.tight_layout()
    plt.savefig('simulation_validation.png')
    print('[+] SUCCESS: Verification figure saved as simulation_validation.png')

if __name__ == '__main__':
    test_simulation()

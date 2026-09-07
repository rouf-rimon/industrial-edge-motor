import numpy as np

class EmbeddedDSPPipeline:
    """
    Simulates on-MCU Digital Signal Processing routines.
    Implements sliding-window feature extraction, Hann windowing, and FFT analysis.
    Zero dynamic heap allocation concept (fixed buffer window).
    """
    def __init__(self, window_size=256, sampling_rate_hz=1000.0):
        self.N = window_size
        self.fs = sampling_rate_hz
        self.hann_window = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.arange(self.N) / (self.N - 1)))
        # Precompute frequency bins for 256-point real FFT
        self.freqs = np.fft.rfftfreq(self.N, d=1.0/self.fs)

    def extract_features(self, vib_buffer, current_buffer, rpm):
        """
        Ingests fixed-length arrays (256 samples each) and returns a 9-element feature vector.
        """
        x = np.array(vib_buffer, dtype=np.float64)
        i_a = np.array(current_buffer, dtype=np.float64)
        
        # --- 1. Time-Domain Metrics (Current) ---
        i_rms = np.sqrt(np.mean(i_a**2))
        
        # --- 2. Time-Domain Metrics (Vibration) ---
        mean_x = np.mean(x)
        x_centered = x - mean_x
        vib_rms = np.sqrt(np.mean(x**2))
        peak = np.max(np.abs(x))
        p2p = np.max(x) - np.min(x)
        
        # Crest Factor
        crest_factor = peak / (vib_rms + 1e-6)
        
        # Kurtosis (Fourth standardized moment)
        std_x = np.std(x)
        if std_x > 1e-5:
            kurtosis = np.mean((x_centered / std_x) ** 4)
        else:
            kurtosis = 3.0
            
        # --- 3. Frequency-Domain Metrics (Vibration FFT) ---
        # Apply Hann window to eliminate spectral leakage
        x_windowed = x_centered * self.hann_window
        fft_vals = np.abs(np.fft.rfft(x_windowed)) * (2.0 / self.N)
        
        # 1X Rotational Speed component (Hz)
        f_rot = rpm / 60.0
        # Defect Frequency (BPFO ~ 3.58 x f_rot)
        f_bpfo = f_rot * 3.58
        
        def band_energy(f_target, delta=3.0):
            mask = (self.freqs >= (f_target - delta)) & (self.freqs <= (f_target + delta))
            return np.sum(fft_vals[mask]**2)
            
        energy_1x = band_energy(f_rot, delta=2.5)
        energy_bpfo = band_energy(f_bpfo, delta=4.0)
        total_energy = np.sum(fft_vals**2) + 1e-6
        
        # Relative bearing energy ratio
        bpfo_ratio = energy_bpfo / total_energy

        return {
            "current_rms": float(i_rms),
            "vib_rms": float(vib_rms),
            "vib_peak": float(peak),
            "vib_p2p": float(p2p),
            "crest_factor": float(crest_factor),
            "kurtosis": float(kurtosis),
            "energy_1x": float(energy_1x),
            "energy_bpfo": float(energy_bpfo),
            "bpfo_ratio": float(bpfo_ratio),
            "freqs": self.freqs,
            "fft_spectrum": fft_vals
        }

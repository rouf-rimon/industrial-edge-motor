import joblib
import numpy as np

STATE_NORMAL = 'NORMAL'
STATE_WARNING = 'WARNING'
STATE_SENSOR_FAULT = 'SENSOR_FAULT'
STATE_EMERGENCY_STOP = 'EMERGENCY_STOP'

class SafetyDecisionEngine:
    def __init__(self, model_path='ml/rf_motor_model.joblib'):
        self.model = joblib.load(model_path)
        self.classes = ['NORMAL', 'BEARING_FAULT', 'OVERLOAD', 'COOLING_FAILURE', 'SENSOR_FAULT']
        self.state = STATE_NORMAL
        
        self.CURRENT_HARD_LIMIT = 16.0
        self.TEMP_HARD_LIMIT = 95.0
        self.VIB_SENSOR_MAX = 15.8
        
    def evaluate(self, features, raw_temp):
        i_rms = features[0]
        v_peak = features[2]
        
        if i_rms >= self.CURRENT_HARD_LIMIT:
            self.state = STATE_EMERGENCY_STOP
            return {'state': self.state, 'cause': 'OVERCURRENT_TRIP', 'ml_fault': None, 'confidence': 1.0}
            
        if raw_temp >= self.TEMP_HARD_LIMIT:
            self.state = STATE_EMERGENCY_STOP
            return {'state': self.state, 'cause': 'OVERTEMPERATURE_TRIP', 'ml_fault': None, 'confidence': 1.0}
            
        if v_peak >= self.VIB_SENSOR_MAX:
            self.state = STATE_SENSOR_FAULT
            return {'state': self.state, 'cause': 'ACCELEROMETER_SATURATED', 'ml_fault': 'SENSOR_FAULT', 'confidence': 1.0}

        feat_vector = np.array([features])
        probs = self.model.predict_proba(feat_vector)[0]
        predicted_idx = int(np.argmax(probs))
        predicted_class = self.classes[predicted_idx]
        confidence = float(probs[predicted_idx])
        
        if predicted_class != 'NORMAL' and confidence >= 0.70:
            self.state = STATE_WARNING
            cause = 'ADVISORY_' + predicted_class
        else:
            self.state = STATE_NORMAL
            cause = 'NOMINAL_OPERATION'
            
        return {
            'state': self.state,
            'cause': cause,
            'ml_fault': predicted_class,
            'confidence': confidence,
            'probabilities': {cls: round(float(p), 3) for cls, p in zip(self.classes, probs)}
        }

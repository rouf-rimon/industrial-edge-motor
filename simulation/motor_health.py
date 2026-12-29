"""Edge motor-health scoring from current, temperature and vibration.

Transparent rule-based score (0-100) to sit alongside any ML model;
thresholds are illustrative and must be tuned per motor.
"""


def health_score(current_ratio, temp_c, vibration_mm_s):
    score = 100.0
    score -= max(0.0, current_ratio - 1.0) * 80
    score -= max(0.0, temp_c - 80) * 1.5
    score -= max(0.0, vibration_mm_s - 4.5) * 6
    return max(0.0, min(100.0, score))


def status(score):
    return "OK" if score >= 80 else ("WARN" if score >= 50 else "ALARM")


if __name__ == "__main__":
    assert status(health_score(0.9, 65, 2.0)) == "OK"
    assert status(health_score(1.4, 105, 9.0)) == "ALARM"
    print("motor_health checks passed")

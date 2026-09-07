# Adaptive Kinematic Slip Estimator & Dynamic Covariance EKF

An adaptive state-estimation pipeline for Autonomous Mobile Robots (AMRs) encountering dynamic traction loss. Pairs differential-drive forward kinematics with 6-DoF inertial residuals, an advisory Random Forest slip classifier, and an adaptive Extended Kalman Filter that dynamically inflates odometry noise covariance during wheel spin.

---

## The Engineering Problem

Standard mobile robot localization stacks assume non-holonomic no-slip constraints. When an AMR traverses low-friction surfaces (wet epoxy, plastic wrapping, oil patches), the driven wheels spin out. Because classical filters treat measurement noise covariance as a constant, corrupt encoder velocity updates are integrated directly into the state vector, causing severe trajectory drift.

---

## System Dataflow

```text
+------------------------+      +-------------------------+
| Differential Encoders  |      | 6-DoF IMU (Yaw Rate wz) |
+-----------+------------+      +------------+------------+
            |                                |
            v                                v
+---------------------------------------------------------+
| Forward Kinematics Model (Unicycle Plant Dynamics)      |
| Residual Extraction: d_omega = |omega_encoders - wz_imu||
+---------------------------+-----------------------------+
                            | 5-D Residual Vector
                            v
+---------------------------------------------------------+
| Edge Random Forest Classifier (20 Estimators)           |
| Continuous Traction Loss Probability: lambda in [0, 1]  |
+---------------------------+-----------------------------+
                            |
                            v
+---------------------------------------------------------+
| Dynamic Covariance Adaptation                           |
| R_odom(t) = R_nominal * (1.0 + 500.0 * lambda)          |
+---------------------------+-----------------------------+
                            |
                            v
+---------------------------------------------------------+
| Extended Kalman Filter (EKF) State Update (50 Hz)       |
| Dynamic de-weighting prevents dead-reckoning divergence |
+---------------------------------------------------------+

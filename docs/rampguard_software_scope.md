# RampGuard Vision: software scope and hardware handoff

## Implemented software responsibility

- Training and evaluation pipeline for a single-class wheelchair detector using the locally supplied, cleaned dataset.
- Camera/video inference adapter, deterministic IoU tracker, camera-configured ramp zone, and explainable prolonged low-motion dwell rule.
- Event API, local JSONL audit log, demo-only SMS alert boundary, and tests.

The event name is intentionally `RAMP_ASSISTANCE_MAY_BE_NEEDED`. Vision-only prolonged dwell is not proof that a person is stuck.

## Hardware-team handoff

The future device/firmware team can submit calibrated readings to `POST /api/v1/hardware-telemetry`:

```json
{
  "shelter_id": "SHELTER-001",
  "timestamp": "2026-08-08T12:00:00Z",
  "load_kg": 82.4,
  "tof_distance_mm": 440,
  "imu_vibration_rms": 0.18,
  "responder_acknowledged": false,
  "gsm_connected": true
}
```

Those readings are stored but deliberately do not affect event severity until physical installation, calibration, and a labelled validation study establish safe fusion thresholds.

## Accuracy claims

Only report precision, recall, mAP50, and mAP50-95 emitted by `ai/evaluation/evaluate_yolo.py` after a completed held-out test run. Do not claim stuck-detection accuracy, SMS delivery reliability, solar autonomy, or sensor-fusion performance without physical hardware tests.

## Integration sequence

1. Hardware team deploys ESP32/load-cell/ToF/IMU/GSM assembly and verifies calibration.
2. Camera team configures the normalized ramp zone for each shelter.
3. Collect consented, privacy-reviewed bus-ramp video to validate visual dwell rules.
4. Label normal boarding, waiting, and assistance-needed observations.
5. Enable calibrated sensor fusion and GSM escalation only after validation.

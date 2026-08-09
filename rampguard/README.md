# RampGuard Vision

RampGuard Vision is the software-only portion of a future smart bus-shelter accessibility system. It detects wheelchairs from camera frames, monitors a configured ramp zone, and emits a clearly labelled `RAMP_ASSISTANCE_MAY_BE_NEEDED` alert after prolonged low-motion dwell.

It does **not** claim to detect a person being stuck. That conclusion requires hardware sensor fusion and controlled validation.

## Hardware integration boundary

The software defines `HardwareTelemetry` for a future hardware team to send load-cell, ToF, IMU, acknowledgement, and connectivity readings. The current runtime does not require hardware or invent telemetry.

## Run an inference stream

Train the model (the model sees only the cleaned local dataset) and evaluate it:

```powershell
python ai\training\train_yolo.py --device 0 --batch 8
python ai\evaluation\evaluate_yolo.py --model runs\wheelchair\baseline\weights\best.pt
```

After `runs/wheelchair/baseline/weights/best.pt` exists:

```powershell
python -m rampguard.video_runner --model runs/wheelchair/baseline/weights/best.pt --source path\to\camera-or-video.mp4
```

Configure the camera-specific ramp zone in `rampguard/config.example.json`; the values are normalized (0–1) coordinates.

For the downloaded trained model in this project, use:

```powershell
python -m rampguard.video_runner --model runs\best.pt --source 0 --display
```

To publish an assistance event to the local AccessRide dashboard API, add `--api-url http://localhost:8000`. The optional `--vehicle-id` links the event to a dashboard vehicle. Only metadata is sent to the API.

## Run the API

```powershell
$env:PYTHONPATH = "$PWD"
uvicorn rampguard.api:app --reload --port 8010
```

The event API and local JSONL alert sink are usable independently from hardware. Use `POST /api/v1/detections` to integrate an external edge inference client.

# AccessRide AI and RampGuard Vision

> **AI-assisted bus-ramp accessibility monitoring.** RampGuard Vision detects wheelchairs from a local camera, tracks their movement inside a configured boarding-ramp zone, and alerts bus staff when prolonged low movement means **assistance may be needed**.

<img width="1920" height="1020" alt="localhost_5173 - Google Chrome 09-08-2026 16_10_35" src="https://github.com/user-attachments/assets/ca79c4e3-a3d2-4af8-94c5-bec08f4a3236" />


<img width="1920" height="1020" alt="localhost_5173 - Google Chrome 09-08-2026 16_10_46" src="https://github.com/user-attachments/assets/232e6599-c1c3-489c-b347-11b7392a9ae0" />


| --- | --- |
| Problem addressed | A wheelchair user may need boarding assistance while the driver or conductor cannot clearly see the ramp area, particularly in a busy boarding situation. |
| AI capability | Custom single-class YOLO11n wheelchair detector, evaluated on a held-out test split. |
| Verified test result | **96.72% precision**, **97.08% recall**, **98.75% mAP@50**, evaluated on 1,000 held-out images. |
| Decision logic | A wheelchair must be substantially inside the configured ramp zone and show low movement for 45 seconds before an alert is raised. |
| Complete software flow | Local webcam/video -> YOLO detection -> tracking -> ramp rule -> FastAPI -> database/alert policy -> live React dashboard. |
| Privacy approach | Raw webcam frames remain on the local machine; the dashboard receives event metadata only. |
| Human role | The system supports drivers, conductors, and operators. It never automatically declares that a person is stuck or replaces human judgment. |

## The problem and the solution

At a bus stop, accessible boarding can require a ramp and staff attention. A driver or conductor may be busy with passengers, positioned inside the bus, or have a blocked view of the ramp area. RampGuard Vision is an additional software watcher: it observes one camera-facing ramp zone and tells staff to check when a detected wheelchair remains unusually still there.

The alert deliberately says **`RAMP_ASSISTANCE_MAY_BE_NEEDED`**, not “person stuck.” A person may simply be waiting, boarding slowly, or speaking with staff. Human staff decide what action to take.

## Live demo in one minute

1. Start the backend and dashboard (commands are in [Full control-center demonstration](#full-control-center-demonstration)).
2. Start the webcam runner:

   ```powershell
   python -m rampguard.video_runner --model runs\best.pt --source 0 --display --api-url http://localhost:8000
   ```

3. The local camera window shows a **green wheelchair box**, confidence score, live count, and a **yellow ramp zone**.
4. When a wheelchair remains mostly still in that yellow zone for 45 seconds, RampGuard creates a medium-severity assistance alert.
5. The alert is stored by FastAPI and appears in the React control-center dashboard.

> **Demo note:** use a wheelchair image/video or an actual wheelchair in the camera view. The model is not expected to detect a person without a wheelchair.

## System flow

```text
Local webcam or video
        |
        v
YOLO11n wheelchair detection
        |
        v
IoU tracking + movement measurement
        |
        v
Configured bus-ramp zone + 45-second low-motion rule
        |
        v
RAMP_ASSISTANCE_MAY_BE_NEEDED event metadata
        |
        v
FastAPI + SQLite/PostgreSQL + alert policy + WebSocket
        |
        v
React control-center dashboard for bus staff
```

AccessRide AI is a local software prototype for accessible public transport. It does not need physical hardware to run. GPS, fleet movement, occupancy, and generic incident data created by the simulator are clearly labelled as simulated. The trained model recognizes wheelchairs; it does not prove that someone is stuck, identify a person, or replace a human operator.

## What happens in simple words

1. A webcam or video provides frames (individual pictures).
2. The trained YOLO model finds wheelchair-shaped objects and draws green boxes around them.
3. RampGuard follows each detected wheelchair from frame to frame.
4. If one stays mostly in the yellow ramp zone for 45 seconds with very little movement, RampGuard records `RAMP_ASSISTANCE_MAY_BE_NEEDED`.
5. Optionally, RampGuard sends that vision-only event to the AccessRide API.
6. The API stores the event, creates an operator alert, and sends a real-time update to the React dashboard.

## Measured model result

The model in [`runs/best.pt`](runs/best.pt) was trained with YOLO11n on the prepared one-class wheelchair dataset and evaluated once on the held-out test split.

| Metric | Result | Meaning |
| --- | ---: | --- |
| Test images | 1,000 | Images not used for training or validation |
| Test wheelchair boxes | 1,186 | Labelled wheelchairs in the test split |
| Precision | 96.72% | Of detections, the proportion that were correct |
| Recall | 97.08% | Of labelled wheelchairs, the proportion found |
| mAP@50 | 98.75% | Detection quality at 50% box-overlap threshold |
| mAP@50-95 | 73.24% | Stricter average detection quality over multiple thresholds |

The saved source of these results is [`runs/test_metrics.json`](runs/test_metrics.json). These are held-out dataset results, not a guarantee for every webcam, bus stop, lighting condition, or physical deployment.

## Project map

| Folder or file | Purpose |
| --- | --- |
| [`runs/`](runs/) | The trained `best.pt` model and its saved training metrics. |
| [`rampguard/`](rampguard/) | The live local vision application: detector, tracker, ramp rule, alert log, API bridge, and configuration. |
| [`backend/`](backend/) | FastAPI control-center API, database models, alert policy, analytics, WebSocket updates, and tests. |
| [`frontend/`](frontend/) | React/Vite web dashboard for fleet, assistance requests, and alerts. |
| [`simulator/`](simulator/) | Sends deterministic **simulated** vehicle telemetry and events to the backend for a dashboard demonstration. |
| [`ai/training/`](ai/training/) | Dataset validation, cleaning, splitting, and YOLO training scripts. |
| [`ai/evaluation/`](ai/evaluation/) | Evaluates a trained YOLO model and reports detection metrics. |
| [`data/`](data/) | Dataset documentation, original annotation samples, and the prepared YOLO dataset. |
| [`colab/`](colab/) | Google Colab notebook used for GPU training and held-out testing. |
| [`docs/`](docs/) | Architecture, API, deployment, research, and software-scope documentation. |
| [`scripts/`](scripts/) | Local database seeding and demo startup helpers. |
| [`backend/app/`](backend/app/) | Application source: API routes, configuration, database, models, schemas, AI adapters, business services, and WebSockets. |
| [`backend/tests/`](backend/tests/) and [`rampguard/tests/`](rampguard/tests/) | Automated workflow and ramp-rule tests. |
| [`archive.zip`](archive.zip) | Original supplied dataset archive; kept unchanged for reproducibility. |
| [`docker-compose.yml`](docker-compose.yml) | Starts PostGIS, Redis, backend API, and dashboard together. |
| [`.env.example`](.env.example) | Example runtime settings; copy it to `.env` before Docker deployment. |

## Important RampGuard files

| File | Job |
| --- | --- |
| [`rampguard/video_runner.py`](rampguard/video_runner.py) | Opens a webcam/video, shows detections, runs the ramp rule, writes event logs, and can publish alerts to the dashboard API. |
| [`rampguard/detector.py`](rampguard/detector.py) | Loads `best.pt` and converts YOLO boxes into wheelchair detections. |
| [`rampguard/tracker.py`](rampguard/tracker.py) | Gives the same moving wheelchair a stable ID using IoU matching. |
| [`rampguard/monitor.py`](rampguard/monitor.py) | Applies the configured ramp-zone overlap, low-motion, and dwell-time rule. |
| [`rampguard/service.py`](rampguard/service.py) | Connects detection, tracking, monitoring, and alert delivery. |
| [`rampguard/alerts.py`](rampguard/alerts.py) | Writes JSONL audit events and keeps SMS as a demo-only boundary. |
| [`rampguard/config.example.json`](rampguard/config.example.json) | Sets the yellow ramp zone, 45-second threshold, confidence threshold, and event-log path. |
| [`rampguard/api.py`](rampguard/api.py) | Optional small API for external edge clients and future integration. |

## Technology stack

| Layer | Technology |
| --- | --- |
| Programming language | Python 3.12, TypeScript |
| Computer vision | Ultralytics YOLO11n, PyTorch, OpenCV |
| API | FastAPI, Pydantic, Uvicorn |
| Database | SQLAlchemy, Alembic, SQLite for local demo; PostgreSQL/PostGIS for Docker deployment |
| Real-time updates | FastAPI WebSockets |
| Dashboard | React, Vite, CSS |
| Simulation | Python HTTP client with deterministic synthetic telemetry |
| Deployment | Docker Compose, PostgreSQL/PostGIS, Redis |
| Testing | pytest |
| GPU training | Google Colab T4 GPU |

## Quick start: run the wheelchair camera locally

The current local Python environment already has the trained model and vision dependencies.

```powershell
python -m rampguard.video_runner --model runs\best.pt --source 0 --display
```

- `--source 0` means the first webcam. Try `1` if another camera is connected.
- For a video, replace `0` with a path such as `demo-video.mp4`.
- Green box = wheelchair detection.
- Yellow box = configured ramp zone.
- `Wheelchairs detected: 0` means no wheelchair currently meets the model confidence threshold.
- Press `Q` while the video window is selected to close it.

The default ramp rule requires a wheelchair to be at least 50% inside the yellow zone and mostly still for 45 seconds. Configure a real camera's ramp zone in a copy of [`rampguard/config.example.json`](rampguard/config.example.json); its coordinates are normalized from 0 to 1.

## Full control-center demonstration

### 1. Start the API

For the simplest local setup, use SQLite:

```powershell
$env:PYTHONPATH = "$PWD\backend"
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs` to see and try the API.

### 2. Start the dashboard

In a second PowerShell window:

```powershell
Set-Location frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally `http://localhost:5173`).

### 3. Start simulated fleet data

In a third PowerShell window:

```powershell
python simulator\vehicle_simulator.py
```

This provides simulated fleet rows and demo events only. It is separate from real camera vision.

### 4. Connect camera alerts to the dashboard

In a fourth PowerShell window:

```powershell
python -m rampguard.video_runner --model runs\best.pt --source 0 --display --api-url http://localhost:8000
```

When the ramp rule emits an event, the runner sends it to `POST /api/v1/events`. The backend creates a medium-severity operator alert, then the dashboard refreshes through WebSockets.

To attach the alert to an existing simulated vehicle, copy its `id` from `GET http://localhost:8000/api/v1/vehicles` and add:

```powershell
--vehicle-id YOUR-VEHICLE-ID
```

### Docker alternative

Copy the settings file and start all infrastructure:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Then open `http://localhost:5173` for the dashboard and `http://localhost:8000/docs` for the API.

## Training and evaluation history

The dataset was prepared from [`archive.zip`](archive.zip) by [`ai/training/prepare_wheelchair_dataset.py`](ai/training/prepare_wheelchair_dataset.py).

- Seven wheelchair-related XML labels were normalized to one `wheelchair` class.
- Ten distinct `person` annotations were excluded rather than being wrongly labelled.
- Exact duplicate images were removed.
- Related source images were assigned together to deterministic 80% training, 10% validation, and 10% test splits.
- Final prepared dataset: 7,878 training images, 1,058 validation images, and 1,000 test images.

GPU training was completed using [`colab/RampGuard_YOLO_Training.ipynb`](colab/RampGuard_YOLO_Training.ipynb). To retrain, follow [`colab/README.md`](colab/README.md). Do not use the generic COCO `cups` category manifests for wheelchair training; the trusted source is the XML annotation set described in [`data/README.md`](data/README.md).

## Testing

```powershell
$env:PYTHONPATH = "$PWD\backend"
python -m pytest backend\tests -q

$env:PYTHONPATH = "$PWD"
python -m pytest rampguard\tests -q
```

## Safety, privacy, and present limits

- The model detects a visual wheelchair class only.
- A long stay in a ramp zone means **assistance may be needed**, not that a person is confirmed stuck.
- The project does not run hardware logic, sensor fusion, solar monitoring, GSM delivery, or physical safety decisions.
- Keep raw video local whenever possible. The control-center bridge sends event metadata, not webcam frames.
- Before any real deployment, use consented local data, re-evaluate the model for the actual camera placement, configure each ramp zone, add authentication and TLS, secure CORS, and obtain appropriate operational approval.

## Future scope

The present project scope is **bus-ramp accessibility only**. Its core pattern could later be adapted for other carefully configured accessibility zones, including hospital entrances or reception assistance areas. That future work would require hospital-specific data, privacy/consent approval, new validation, and a different alert name such as `ACCESSIBILITY_ASSISTANCE_MAY_BE_NEEDED`. It is not part of the current model claim or demonstration.

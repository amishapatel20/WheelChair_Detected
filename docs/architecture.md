# Architecture

FastAPI is the API gateway and decision/alert boundary. PostgreSQL/PostGIS is the intended durable store and Redis is reserved for distributed cache/event fan-out. The prototype keeps an in-process WebSocket broadcaster for local demonstration; production deployments should replace it with Redis pub/sub. Edge computer vision produces metadata only; raw video is neither required by nor uploaded to the control center.

`Camera -> YOLO wheelchair detector -> IoU tracker -> ramp dwell rule -> event metadata -> API -> alert policy -> WebSocket dashboard`

The local `rampguard.video_runner` can publish vision-only events to `POST /api/v1/events` with `--api-url http://localhost:8000`. The dashboard and simulator communicate exclusively with documented HTTP/WebSocket endpoints. Raw webcam frames are not sent to the control center.

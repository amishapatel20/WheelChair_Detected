# API

Interactive OpenAPI documentation is available at `/docs`.

Key endpoints: `GET/POST/PATCH /api/v1/vehicles`, `POST /api/v1/vehicles/{id}/telemetry`, `POST /api/v1/events`, `GET /api/v1/alerts`, `POST/GET/PATCH /api/v1/assistance`, `POST /api/v1/routes/accessible`, `POST /api/v1/predictions/occupancy`, and `POST /api/v1/anomalies`.

WebSocket channels are `/ws/vehicles`, `/ws/events`, `/ws/alerts`, and `/ws/assistance`; messages are typed (`telemetry.updated`, `event.created`, `alert.created`, or `assistance.*`). Invalid IDs return 404; invalid payloads return 422. JWT role enforcement is an integration boundary to complete before external deployment.

RampGuard can send a vision-only `RAMP_ASSISTANCE_MAY_BE_NEEDED` event through this API by starting the video runner with `--api-url http://localhost:8000`. It posts event metadata only; it does not upload the camera image or claim hardware confirmation.

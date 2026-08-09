# Deployment

Copy `.env.example` to `.env`, change `JWT_SECRET`, and run `docker compose up --build`. Apply schema migrations with `cd backend; alembic upgrade head`. In production, set a managed PostgreSQL/PostGIS URL, secure CORS, terminate TLS, use Redis-backed WebSocket fanout, authenticate every API request, and monitor logs/metrics.


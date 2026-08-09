.PHONY: up down backend-test frontend-build demo

up:
	docker compose up --build

down:
	docker compose down

backend-test:
	python -m pytest backend/tests -q

frontend-build:
	cd frontend && npm run build

demo:
	python scripts/start_demo.py


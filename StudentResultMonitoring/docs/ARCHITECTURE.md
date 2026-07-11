# System Architecture

## Overview

ResultHub follows a classic 3-tier architecture, extended with a monitoring
plane and a container orchestration layer:

1. **Presentation Tier** — Server-rendered HTML (Jinja2) with vanilla CSS/JS,
   served directly by Flask. Pages call small JSON REST endpoints for dynamic
   data (results, CGPA, profile updates).
2. **Application Tier** — A Flask application organized as blueprints:
   - `auth` — registration, login, logout
   - `dashboard` — dashboard, profile, about, contact pages
   - `results_api` — semester results, SGPA/CGPA, search
   - `metrics` — Prometheus `/metrics` endpoint and request instrumentation
3. **Data Tier** — MySQL 8.0, accessed through SQLAlchemy ORM models.
4. **Observability Plane** — Prometheus scrapes `/metrics` from every backend
   pod/container; Grafana visualizes the resulting time-series data.
5. **Orchestration Plane** — Docker Compose for local multi-container runs;
   Kubernetes (Minikube/Docker Desktop) for production-like deployment with
   a Horizontal Pod Autoscaler reacting to CPU load.

## Design Decisions

- **Session-based auth (Flask-Login)** was chosen over JWT for simplicity,
  since the app is primarily server-rendered. The modular route structure
  makes it straightforward to swap in JWT for a pure API/SPA client later.
- **SQLAlchemy ORM** decouples business logic from raw SQL, while
  `database/database.sql` remains the source of truth for schema + demo data,
  useful for direct MySQL inspection or grading.
- **Prometheus client library** is embedded directly in the Flask app rather
  than using a sidecar exporter, which keeps custom business metrics
  (login success/failure, active sessions) easy to define alongside the code
  that produces them.
- **HPA on CPU utilization** was chosen over custom metrics-based scaling
  because it requires no additional metrics-adapter installation, making it
  achievable within a typical final-year project's grading/demo window.

## Request Flow (example: viewing results)

1. Browser requests `/results` → Flask renders `results.html`.
2. Page JS calls `GET /api/results/semesters` and `GET /api/results/search`.
3. `results_api` blueprint queries MySQL via SQLAlchemy, computes SGPA/CGPA.
4. Every request passes through the `metrics` blueprint's `before_request` /
   `after_request` hooks, incrementing `http_requests_total` and recording
   `api_response_time_seconds`.
5. Prometheus scrapes `/metrics` every 15s; Grafana panels query Prometheus
   and refresh every 10s.

See [DIAGRAMS.md](DIAGRAMS.md) for visual diagrams.

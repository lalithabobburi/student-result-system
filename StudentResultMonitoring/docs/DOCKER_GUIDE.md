# Docker Guide

## Images Built

| Service     | Image                          | Purpose                          |
|-------------|----------------------------------|-----------------------------------|
| backend     | built from `backend/Dockerfile` | Flask app served via Gunicorn     |
| mysql       | `mysql:8.0` (official)          | Relational database               |
| prometheus  | `prom/prometheus:v2.53.0`       | Metrics scraping & storage        |
| grafana     | `grafana/grafana:11.1.0`        | Dashboards & visualization        |

## Building the backend image standalone

```bash
cd backend
docker build -t student-result-backend:latest .
docker run -p 5000:5000 --env-file .env.example student-result-backend:latest
```

## Full stack via Compose

```bash
docker compose up --build       # foreground, view logs
docker compose up -d --build    # detached mode
docker compose ps               # check container health
docker compose logs -f backend  # tail backend logs
```

## Networking

All services join the `src_network` bridge network defined in
`docker-compose.yml`. Inside this network, containers reach each other by
service name (e.g. the backend connects to MySQL at host `mysql:3306`, and
Prometheus scrapes the backend at `backend:5000`).

## Importing the Grafana Dashboard

1. Open Grafana at http://localhost:3000 (`admin` / `admin`).
2. Add a Prometheus data source pointing to `http://prometheus:9090`.
3. Go to **Dashboards → Import**, and upload `grafana/dashboard.json`
   (also pre-mounted into the container at
   `/var/lib/grafana/dashboards/dashboard.json`).

## Common Troubleshooting

- **Backend can't connect to MySQL:** wait for the `mysql` healthcheck to
  pass (`docker compose ps` should show `healthy`); the backend's
  `depends_on: condition: service_healthy` already waits for this.
- **Port already in use:** change the left-hand side of the port mapping in
  `docker-compose.yml`, e.g. `"5001:5000"`.
- **Stale schema after editing `database.sql`:** the init script only runs
  on a fresh volume. Run `docker compose down -v` then `docker compose up --build`.

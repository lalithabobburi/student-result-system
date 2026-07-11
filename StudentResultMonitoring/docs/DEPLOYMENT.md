# Deployment Guide

## 1. Local Development (no Docker)

```bash
cd backend
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env: point DB_HOST/DATABASE_URL to a locally running MySQL instance

# Load the schema into your local MySQL:
mysql -u root -p < ../database/database.sql

python run.py
# App available at http://localhost:5000
```

## 2. Docker Compose (recommended for demo)

```bash
docker compose up --build
```
This builds the Flask image, starts MySQL (auto-loading `database.sql`),
starts Prometheus (pre-configured to scrape the backend), and starts Grafana
(with the dashboard JSON available for import).

To stop and remove containers (keeping data volumes):
```bash
docker compose down
```
To remove everything including data:
```bash
docker compose down -v
```

## 3. Kubernetes (Minikube / Docker Desktop)

See [KUBERNETES_GUIDE.md](KUBERNETES_GUIDE.md) for the full walkthrough,
including building the image inside the cluster's Docker daemon, applying
manifests in the correct order, and verifying the Horizontal Pod Autoscaler.

## Environment Variables Reference

| Variable                          | Description                                | Default (dev)          |
|------------------------------------|---------------------------------------------|-------------------------|
| `SECRET_KEY`                       | Flask session signing key                   | dev-secret-key          |
| `DEBUG`                            | Enable Flask debug mode                     | False                    |
| `DB_HOST` / `DB_PORT`               | MySQL host/port                             | mysql / 3306             |
| `DB_NAME`                          | MySQL database name                         | student_result_db       |
| `DB_USER` / `DB_PASSWORD`           | MySQL credentials                           | root / root_password    |
| `DATABASE_URL`                     | Full SQLAlchemy URI (overrides the above)   | derived                 |
| `SESSION_COOKIE_SECURE`            | Require HTTPS for session cookie            | False (dev), True (prod)|
| `PERMANENT_SESSION_LIFETIME_MINUTES`| Session timeout in minutes                  | 60                       |
| `LOG_LEVEL`                        | Python logging level                        | INFO                     |

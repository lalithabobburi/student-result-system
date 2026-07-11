# 🎓 ResultHub — Cloud-Native Student Result Management System

A final-year engineering project demonstrating a full modern software delivery
pipeline: a responsive frontend, a modular Flask REST backend, a MySQL
database, containerization with Docker, orchestration with Kubernetes, and
real-time observability with Prometheus and Grafana.

---

## ✨ Features

- Student registration, login, and logout (bcrypt password hashing)
- Dashboard with quick stats and CGPA summary
- Editable student profile
- Semester-wise result viewing with search/filter
- Automatic SGPA and CGPA computation
- Full server-side form validation and error handling
- Responsive UI (mobile, tablet, desktop)
- `/metrics` endpoint exposing custom Prometheus metrics
- Pre-built Grafana dashboard (logins, errors, response time, RPM)
- Dockerized multi-service stack (`docker-compose up`)
- Kubernetes manifests with a CPU-based Horizontal Pod Autoscaler

## 🧱 Tech Stack

| Layer            | Technology                        |
|------------------|------------------------------------|
| Frontend         | HTML5, CSS3, Vanilla JavaScript    |
| Backend          | Flask (Python), Flask-Login, Flask-SQLAlchemy |
| Database         | MySQL 8.0                          |
| Monitoring       | Prometheus                         |
| Visualization    | Grafana                            |
| Containerization | Docker, Docker Compose             |
| Orchestration    | Kubernetes (Minikube / Docker Desktop) |

## 📂 Project Structure

```
StudentResultMonitoring/
├── backend/
│   ├── app/
│   │   ├── routes/          # auth, dashboard, results, metrics blueprints
│   │   ├── utils/           # password hashing & validation helpers
│   │   ├── templates/       # Jinja2 HTML pages
│   │   ├── static/          # css/js
│   │   ├── __init__.py      # application factory
│   │   ├── config.py
│   │   ├── extensions.py
│   │   └── models.py
│   ├── run.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── database/
│   └── database.sql
├── prometheus/
│   └── prometheus.yml
├── grafana/
│   └── dashboard.json
├── kubernetes/
│   ├── configmap.yaml
│   ├── secret.yaml
│   ├── mysql-deployment.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   └── hpa.yaml
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── DEPLOYMENT.md
│   ├── DOCKER_GUIDE.md
│   ├── KUBERNETES_GUIDE.md
│   ├── TESTING.md
│   └── DIAGRAMS.md
├── docker-compose.yml
└── README.md
```

## 🚀 Quick Start (Docker Compose)

```bash
git clone <your-repo-url>
cd StudentResultMonitoring

# Build and start everything: Flask app, MySQL, Prometheus, Grafana
docker compose up --build
```

| Service    | URL                                | Credentials              |
|------------|-------------------------------------|---------------------------|
| Web App    | http://localhost:5000               | see sample accounts below |
| Prometheus | http://localhost:9090               | —                          |
| Grafana    | http://localhost:3000               | admin / admin              |
| MySQL      | localhost:3306                      | root / root_password       |

### Sample login accounts (password: `Password123`)
- `reddy_lalli`
- `ravi_kumar`
- `sneha_reddy`

> The database schema and sample data auto-load from `database/database.sql`
> on the first MySQL container start.

## ☸️ Quick Start (Kubernetes)

```bash
minikube start
eval $(minikube docker-env)          # build image directly into Minikube
docker build -t student-result-backend:latest ./backend

kubectl apply -f kubernetes/secret.yaml
kubectl apply -f kubernetes/configmap.yaml
kubectl apply -f kubernetes/mysql-deployment.yaml
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl apply -f kubernetes/hpa.yaml

minikube service student-result-backend-service --url
```

See [`docs/KUBERNETES_GUIDE.md`](docs/KUBERNETES_GUIDE.md) for full details.

## 📖 Documentation

- [Architecture Overview](docs/ARCHITECTURE.md)
- [API Documentation](docs/API.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Docker Guide](docs/DOCKER_GUIDE.md)
- [Kubernetes Guide](docs/KUBERNETES_GUIDE.md)
- [Testing Instructions](docs/TESTING.md)
- [System Diagrams (Mermaid)](docs/DIAGRAMS.md)

## 🔒 Security Notes

- Passwords are hashed with bcrypt (`Flask-Bcrypt`), never stored in plaintext.
- Sessions are protected via Flask-Login's "strong" session protection.
- All secrets (DB password, Flask secret key) are supplied via `.env` in
  Docker Compose and via a Kubernetes `Secret` in the cluster deployment —
  never hardcoded in source.
- This project uses base64-encoded Kubernetes Secrets for demonstration
  purposes; production deployments should use a dedicated secrets manager.

## 📜 License

This project was created for academic/educational purposes as a final-year
engineering project. Free to use and adapt for learning.

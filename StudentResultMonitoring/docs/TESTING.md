# Testing Instructions

## Manual Functional Testing Checklist

1. **Registration**
   - Register with a new username/email/roll number → expect success + redirect to login.
   - Retry with the same username → expect a clear validation error.
   - Submit a weak password (e.g. `abc`) → expect a validation error.
2. **Login / Logout**
   - Log in with `anji_lalli` / `Password123` → expect redirect to `/dashboard`.
   - Log in with a wrong password → expect an "Invalid username or password" error
     and confirm `login_failure_total` increments at `/metrics`.
   - Log out → confirm redirect to login page and session is cleared.
3. **Dashboard**
   - Confirm student name, roll number, department, batch year render correctly.
   - Confirm the CGPA summary table populates.
4. **Profile**
   - Update phone/address → confirm success message and persisted change
     (reload page to verify).
5. **Results**
   - Select a semester from the dropdown → confirm subject rows and grades load.
   - Search by subject keyword (e.g. "Data") → confirm filtering works.
6. **Responsive UI**
   - Resize the browser (or use dev-tools device emulation) to confirm the
     navbar collapses into a toggle menu below 768px width.

## API Testing with curl

```bash
# Register
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Test User","roll_number":"TEST0001","username":"testuser","email":"test@example.com","department":"CSE","batch_year":2026,"password":"Password123"}'

# Login (save cookies for session-based requests)
curl -c cookies.txt -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"Password123"}'

# Get CGPA (using saved session cookie)
curl -b cookies.txt http://localhost:5000/api/results/cgpa

# Check Prometheus metrics
curl http://localhost:5000/metrics | grep login_
```

## Database Verification

```bash
docker compose exec mysql mysql -uroot -proot_password -e \
  "USE student_result_db; SELECT username, email FROM users; SELECT * FROM login_logs;"
```

## Monitoring Verification

1. Open Prometheus at http://localhost:9090 → **Status → Targets** → confirm
   `flask_backend` target is `UP`.
2. Run a query: `rate(http_requests_total[1m])` → confirm data points appear
   after generating some traffic (e.g. refresh the app a few times).
3. Open Grafana at http://localhost:3000 → import `grafana/dashboard.json` →
   confirm all six panels render live data.

## Kubernetes Smoke Test

```bash
kubectl get pods                     # all pods Running/Ready
kubectl logs deployment/student-result-backend
kubectl exec -it deployment/student-result-backend -- curl localhost:5000/health
```

## Suggested Automated Testing (extension)

For grading rigor beyond manual testing, consider adding `pytest` +
`pytest-flask` unit tests for the `auth` and `results_api` blueprints, using
an in-memory SQLite database via a test configuration profile.

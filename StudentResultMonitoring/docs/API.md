# API Documentation

Base URL (local Docker Compose): `http://localhost:5000`

All `/api/*` endpoints (except register/login) require an active session
cookie obtained by logging in first.

## Authentication

### `POST /api/register`
Create a new student account.

**Body (JSON):**
```json
{
  "full_name": "Lalitha Gangadevi Bobburi",
  "roll_number": "21A91A0501",
  "username": "anji_lalli",
  "email": "anji.lalli@example.com",
  "department": "Computer Science Engineering",
  "batch_year": 2026,
  "password": "Password123"
}
```
**Response 201:** `{ "success": true, "message": "Registration successful. Please log in." }`
**Response 400:** `{ "success": false, "errors": ["..."] }`

### `POST /api/login`
**Body:** `{ "username": "anji_lalli", "password": "Password123" }`
**Response 200:** `{ "success": true, "redirect": "/dashboard" }`
**Response 401:** `{ "success": false, "errors": ["Invalid username or password."] }`

### `GET /logout`
Ends the current session. Requires login.

## Profile

### `PUT /api/profile`
Update phone/address for the logged-in student.
**Body:** `{ "phone": "9000000001", "address": "Kurnool, AP" }`

## Results

### `GET /api/results/semesters`
Returns the list of semesters that have recorded results for the current student.

### `GET /api/results/semester/<semester_number>`
Returns subject-wise grades and computed SGPA for one semester.

### `GET /api/results/cgpa`
Returns overall CGPA plus a per-semester SGPA breakdown.

### `GET /api/results/search?semester=<n>&subject=<keyword>`
Filters results by semester number and/or a case-insensitive subject name
keyword. Both parameters are optional.

## Contact

### `POST /api/contact`
**Body:** `{ "name": "...", "email": "...", "message": "..." }`

## Monitoring

### `GET /metrics`
Prometheus text-format metrics (no authentication — intended for internal
scraping only; restrict network access to this endpoint in production).

### `GET /health`
Simple liveness/readiness check used by Docker/Kubernetes probes.
Returns `{ "status": "ok" }`.

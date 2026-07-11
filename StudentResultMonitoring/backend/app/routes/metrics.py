"""
Prometheus instrumentation.

Exposes a /metrics endpoint in the Prometheus text exposition format and
defines all custom counters/gauges/histograms used across the app.
"""

import time
from flask import Blueprint, Response, request
from prometheus_client import (
    Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST
)

metrics_bp = Blueprint("metrics", __name__)

# ---- Custom metrics -------------------------------------------------------

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total number of HTTP requests received",
    ["method", "endpoint", "http_status"],
)

LOGIN_SUCCESS_TOTAL = Counter(
    "login_success_total",
    "Total number of successful logins",
)

LOGIN_FAILURE_TOTAL = Counter(
    "login_failure_total",
    "Total number of failed login attempts",
)

ACTIVE_SESSIONS = Gauge(
    "active_sessions",
    "Number of currently active logged-in sessions",
)

API_RESPONSE_TIME = Histogram(
    "api_response_time_seconds",
    "API response time in seconds",
    ["endpoint"],
)

ERROR_COUNT_TOTAL = Counter(
    "error_count_total",
    "Total number of application errors (5xx / handled exceptions)",
    ["endpoint"],
)


def init_metrics(app):
    """Attach before/after request hooks to the Flask app for automatic metrics."""

    @app.before_request
    def _start_timer():
        request._prom_start_time = time.time()

    @app.after_request
    def _record_request_metrics(response):
        endpoint = request.endpoint or "unknown"
        HTTP_REQUESTS_TOTAL.labels(
            method=request.method,
            endpoint=endpoint,
            http_status=response.status_code,
        ).inc()

        start_time = getattr(request, "_prom_start_time", None)
        if start_time is not None:
            elapsed = time.time() - start_time
            API_RESPONSE_TIME.labels(endpoint=endpoint).observe(elapsed)

        if response.status_code >= 500:
            ERROR_COUNT_TOTAL.labels(endpoint=endpoint).inc()

        return response

    @app.errorhandler(Exception)
    def _handle_uncaught_exception(e):
        ERROR_COUNT_TOTAL.labels(endpoint=request.endpoint or "unknown").inc()
        app.logger.exception("Unhandled exception: %s", e)
        return {"error": "Internal server error"}, 500


@metrics_bp.route("/metrics")
def metrics():
    """Expose metrics in Prometheus text format for scraping."""
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

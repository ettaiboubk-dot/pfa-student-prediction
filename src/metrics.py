from time import perf_counter
from fastapi import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

requests = Counter("pfa_http_requests", "HTTP responses", ["route", "status"])
latency = Histogram("pfa_http_duration_seconds", "HTTP duration", ["route"])


def register_metrics(app):
    @app.middleware("http")
    async def record(request, call_next):
        start = perf_counter()
        code = 500
        try:
            response = await call_next(request)
            code = response.status_code
            return response
        finally:
            route = getattr(request.scope.get("route"), "path", "other")
            if route != "/metrics":
                requests.labels(route, str(code)).inc()
                latency.labels(route).observe(perf_counter() - start)

    @app.get("/metrics", include_in_schema=False)
    def metrics():
        return Response(generate_latest(), headers={"Content-Type": CONTENT_TYPE_LATEST})

from __future__ import annotations

import logging
import re
import time
from uuid import uuid4

from prometheus_client import Counter, Histogram
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("clinic_api.request")

REQUESTS_TOTAL = Counter(
    "clinic_api_http_requests_total",
    "HTTP requests processed by the API",
    ["method", "path", "status"],
)
REQUEST_DURATION_SECONDS = Histogram(
    "clinic_api_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "path"],
)

_SAFE_REQUEST_ID = re.compile(r"^[A-Za-z0-9._:-]{1,64}$")


def _header_id(value: str | None) -> str:
    if value and _SAFE_REQUEST_ID.fullmatch(value):
        return value
    return uuid4().hex


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[override]
        request_id = _header_id(request.headers.get("X-Request-ID"))
        correlation_id = _header_id(request.headers.get("X-Correlation-ID"))
        request.state.request_id = request_id
        request.state.correlation_id = correlation_id

        started = time.perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            return response
        finally:
            duration = time.perf_counter() - started
            route = request.scope.get("route")
            route_path = getattr(route, "path", request.url.path)
            REQUESTS_TOTAL.labels(request.method, route_path, str(status_code)).inc()
            REQUEST_DURATION_SECONDS.labels(request.method, route_path).observe(duration)
            logger.info(
                "request_completed",
                extra={
                    "request_id": request_id,
                    "correlation_id": correlation_id,
                    "method": request.method,
                    "path": route_path,
                    "status_code": status_code,
                    "duration_ms": round(duration * 1000, 2),
                },
            )
            try:
                response.headers["X-Request-ID"] = request_id  # type: ignore[possibly-undefined]
                response.headers["X-Correlation-ID"] = correlation_id  # type: ignore[possibly-undefined]
            except UnboundLocalError:
                pass

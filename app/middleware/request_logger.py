import json
import time
from collections.abc import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.database import async_session_maker
from app.models.request_log import RequestLog

SENSITIVE_FIELDS = {"password", "secret", "token", "api_key", "apikey", "secret_key"}


def sanitize_body(body: str | None) -> str | None:
    """Remove sensitive fields from request body."""
    if not body:
        return None

    try:
        data = json.loads(body)
        if isinstance(data, dict):
            sanitized = {
                k: "[REDACTED]" if k.lower() in SENSITIVE_FIELDS else v
                for k, v in data.items()
            }
            return json.dumps(sanitized)
    except (json.JSONDecodeError, TypeError):
        # For form data (login endpoint), check for password field
        if "password=" in body.lower():
            # Redact password from form-urlencoded data
            import re
            return re.sub(r"password=[^&]*", "password=[REDACTED]", body, flags=re.IGNORECASE)

    return body


class RequestLoggerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()

        # Read body (need to cache it since it can only be read once)
        body = None
        if request.method in ("POST", "PUT", "PATCH"):
            body_bytes = await request.body()
            body = body_bytes.decode("utf-8", errors="ignore") if body_bytes else None

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration_ms = int((time.time() - start_time) * 1000)

        # Get client IP (handle proxies)
        client_ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        if not client_ip:
            client_ip = request.client.host if request.client else None

        # Sanitize body before storing
        sanitized_body = sanitize_body(body)

        # Log to database
        async with async_session_maker() as session:
            log_entry = RequestLog(
                method=request.method,
                path=str(request.url.path),
                status_code=response.status_code,
                client_ip=client_ip,
                user_agent=request.headers.get("user-agent"),
                duration_ms=duration_ms,
                request_body=sanitized_body,
            )
            session.add(log_entry)
            await session.commit()

        return response

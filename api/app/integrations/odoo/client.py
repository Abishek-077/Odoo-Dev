from __future__ import annotations

import asyncio
import logging
from typing import Any

import httpx

from app.core.config import Settings
from app.core.exceptions import (
    OdooAuthenticationError,
    OdooAuthorizationError,
    OdooConnectionError,
    OdooServiceError,
)

logger = logging.getLogger("clinic_api.odoo")

_RETRYABLE_STATUSES = {500, 502, 503, 504}


class OdooClient:
    """Async Odoo 19 JSON-2 client.

    The API key belongs to a dedicated, least-privilege Odoo integration user.
    The key is never returned or logged by this class.
    """

    def __init__(
        self,
        settings: Settings,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._settings = settings
        headers = {
            "Authorization": f"Bearer {settings.odoo_api_key.get_secret_value()}",
            "X-Odoo-Database": settings.odoo_database,
            "User-Agent": settings.odoo_user_agent,
            "Content-Type": "application/json; charset=utf-8",
        }
        self._client = httpx.AsyncClient(
            base_url=settings.odoo_url.rstrip("/"),
            headers=headers,
            timeout=httpx.Timeout(settings.odoo_timeout_seconds),
            limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
            transport=transport,
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def call(
        self,
        model: str,
        method: str,
        payload: dict[str, Any] | None = None,
        *,
        retry_safe: bool = False,
    ) -> Any:
        attempts = self._settings.odoo_retry_attempts if retry_safe else 1
        body = payload or {}

        for attempt in range(1, attempts + 1):
            try:
                response = await self._client.post(f"/json/2/{model}/{method}", json=body)
            except httpx.RequestError as exc:
                if retry_safe and attempt < attempts:
                    await asyncio.sleep(0.2 * (2 ** (attempt - 1)))
                    continue
                logger.warning(
                    "odoo_request_failed",
                    extra={"model": model, "method": method, "attempt": attempt},
                )
                raise OdooConnectionError() from exc

            if response.status_code in _RETRYABLE_STATUSES and retry_safe and attempt < attempts:
                await asyncio.sleep(0.2 * (2 ** (attempt - 1)))
                continue

            self._raise_for_status(response)
            try:
                return response.json()
            except ValueError as exc:
                raise OdooServiceError("Odoo returned an invalid response") from exc

        raise OdooConnectionError()

    async def healthcheck(self) -> None:
        await self.call(
            self._settings.odoo_healthcheck_model,
            "search_count",
            {"domain": []},
            retry_safe=True,
        )

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        if 200 <= response.status_code < 300:
            return
        if response.status_code == 401:
            raise OdooAuthenticationError()
        if response.status_code == 403:
            raise OdooAuthorizationError()
        if response.status_code in _RETRYABLE_STATUSES:
            raise OdooConnectionError()
        # Odoo may use 4xx statuses for ORM validation / access errors. Keep the
        # public message generic so internal model and traceback details do not leak.
        raise OdooServiceError()

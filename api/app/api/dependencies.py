from __future__ import annotations

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import Settings, get_settings
from app.core.exceptions import AuthenticationError
from app.core.security import AuthContext, decode_access_token, enforce_scopes
from app.integrations.odoo.client import OdooClient
from app.repositories.clinic_visits import ClinicVisitRepository
from app.services.clinic_visits import ClinicVisitService

_bearer = HTTPBearer(auto_error=False)


def get_odoo_client(request: Request) -> OdooClient:
    return request.app.state.odoo_client


def get_visit_repository(
    client: Annotated[OdooClient, Depends(get_odoo_client)],
) -> ClinicVisitRepository:
    return ClinicVisitRepository(client)


def get_visit_service(
    repository: Annotated[ClinicVisitRepository, Depends(get_visit_repository)],
) -> ClinicVisitService:
    return ClinicVisitService(repository)


async def get_auth_context(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthContext:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AuthenticationError("Bearer access token is required")
    return decode_access_token(settings, credentials.credentials)


def require_scopes(*scopes: str) -> Callable[..., AuthContext]:
    required = frozenset(scopes)

    async def dependency(
        context: Annotated[AuthContext, Depends(get_auth_context)],
    ) -> AuthContext:
        enforce_scopes(context, required)
        return context

    return dependency

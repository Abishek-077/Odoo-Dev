from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta

import jwt
from pydantic import BaseModel

from app.core.config import Settings
from app.core.exceptions import AuthenticationError, AuthorizationError


class AuthContext(BaseModel):
    subject: str
    scopes: frozenset[str]


def authenticate_client(settings: Settings, client_id: str, client_secret: str) -> None:
    valid_id = secrets.compare_digest(settings.auth_client_id, client_id)
    valid_secret = secrets.compare_digest(
        settings.auth_client_secret.get_secret_value(),
        client_secret,
    )
    if not (valid_id & valid_secret):
        raise AuthenticationError("Invalid client credentials")


def create_access_token(settings: Settings, subject: str) -> tuple[str, int]:
    now = datetime.now(UTC)
    expires = now + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": subject,
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": int(now.timestamp()),
        "exp": int(expires.timestamp()),
        "scopes": sorted(settings.auth_scope_set),
    }
    token = jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )
    return token, int((expires - now).total_seconds())


def decode_access_token(settings: Settings, token: str) -> AuthContext:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
            options={"require": ["sub", "iss", "aud", "iat", "exp", "scopes"]},
        )
    except jwt.InvalidTokenError as exc:
        raise AuthenticationError("Invalid or expired access token") from exc

    subject = payload.get("sub")
    scopes = payload.get("scopes")
    if not isinstance(subject, str) or not isinstance(scopes, list):
        raise AuthenticationError("Invalid access token")
    return AuthContext(subject=subject, scopes=frozenset(str(scope) for scope in scopes))


def enforce_scopes(context: AuthContext, required: frozenset[str]) -> None:
    missing = required - context.scopes
    if missing:
        raise AuthorizationError("Access token is missing required permissions")

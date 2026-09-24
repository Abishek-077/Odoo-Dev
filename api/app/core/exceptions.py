from __future__ import annotations

from typing import Any


class AppError(Exception):
    def __init__(
        self,
        *,
        code: str,
        message: str,
        status_code: int,
        details: Any | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details


class AuthenticationError(AppError):
    def __init__(self, message: str = "Authentication failed") -> None:
        super().__init__(code="AUTHENTICATION_FAILED", message=message, status_code=401)


class AuthorizationError(AppError):
    def __init__(self, message: str = "You do not have permission to perform this action") -> None:
        super().__init__(code="FORBIDDEN", message=message, status_code=403)


class ResourceNotFoundError(AppError):
    def __init__(self, resource: str, resource_id: int | str) -> None:
        super().__init__(
            code="RESOURCE_NOT_FOUND",
            message=f"{resource} was not found",
            status_code=404,
            details={"id": resource_id},
        )


class ConflictError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(code="CONFLICT", message=message, status_code=409)


class OdooAuthenticationError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="ODOO_AUTHENTICATION_FAILED",
            message="Odoo integration authentication failed",
            status_code=502,
        )


class OdooAuthorizationError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="ODOO_PERMISSION_DENIED",
            message="Odoo rejected the requested operation",
            status_code=502,
        )


class OdooConnectionError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="ODOO_UNAVAILABLE",
            message="Odoo is temporarily unavailable",
            status_code=503,
        )


class OdooServiceError(AppError):
    def __init__(self, message: str = "Odoo could not process the request") -> None:
        super().__init__(code="ODOO_SERVICE_ERROR", message=message, status_code=502)

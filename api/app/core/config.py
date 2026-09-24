from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-driven application configuration.

    Development defaults are intentionally usable locally. Production and staging
    reject the development credentials at startup.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Clinic API"
    app_env: Literal["development", "test", "staging", "production"] = "development"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"
    docs_enabled: bool = True

    cors_origins: list[str] = ["http://localhost:3000"]
    trusted_hosts: list[str] = ["localhost", "127.0.0.1", "testserver"]

    jwt_secret_key: SecretStr = SecretStr("dev-only-change-me-32-characters!!")
    jwt_algorithm: Literal["HS256", "HS384", "HS512"] = "HS256"
    jwt_issuer: str = "clinic-api"
    jwt_audience: str = "clinic-api-clients"
    access_token_expire_minutes: int = 15

    auth_client_id: str = "clinic-service"
    auth_client_secret: SecretStr = SecretStr("dev-client-secret")
    auth_scopes: str = "visits:read visits:write visits:delete"

    odoo_url: str = "http://127.0.0.1:8069"
    odoo_database: str = "clinic_dev"
    odoo_api_key: SecretStr = SecretStr("dev-odoo-api-key")
    odoo_timeout_seconds: float = 10.0
    odoo_retry_attempts: int = 3
    odoo_user_agent: str = "clinic-fastapi/1.0"
    odoo_healthcheck_model: str = "clinic.visit"

    page_size_default: int = 25
    page_size_max: int = 100

    @property
    def auth_scope_set(self) -> frozenset[str]:
        return frozenset(scope for scope in self.auth_scopes.split() if scope)

    @model_validator(mode="after")
    def validate_security_settings(self) -> "Settings":
        if self.access_token_expire_minutes < 1 or self.access_token_expire_minutes > 1440:
            raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES must be between 1 and 1440")
        if self.odoo_timeout_seconds <= 0:
            raise ValueError("ODOO_TIMEOUT_SECONDS must be greater than zero")
        if self.odoo_retry_attempts < 1 or self.odoo_retry_attempts > 5:
            raise ValueError("ODOO_RETRY_ATTEMPTS must be between 1 and 5")
        if self.page_size_default < 1 or self.page_size_default > self.page_size_max:
            raise ValueError("PAGE_SIZE_DEFAULT must be between 1 and PAGE_SIZE_MAX")

        if self.app_env in {"staging", "production"}:
            jwt_secret = self.jwt_secret_key.get_secret_value()
            client_secret = self.auth_client_secret.get_secret_value()
            odoo_key = self.odoo_api_key.get_secret_value()
            insecure = {
                "jwt": jwt_secret == "dev-only-change-me-32-characters!!" or len(jwt_secret) < 32,
                "client": client_secret == "dev-client-secret" or len(client_secret) < 24,
                "odoo": odoo_key == "dev-odoo-api-key" or len(odoo_key) < 20,
            }
            bad = [name for name, invalid in insecure.items() if invalid]
            if bad:
                raise ValueError(f"Insecure production secrets: {', '.join(bad)}")
            if "*" in self.cors_origins:
                raise ValueError("Wildcard CORS origins are not allowed in staging/production")
            if "*" in self.trusted_hosts:
                raise ValueError("Wildcard trusted hosts are not allowed in staging/production")

        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()

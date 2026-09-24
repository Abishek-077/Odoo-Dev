from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class VisitState(StrEnum):
    DRAFT = "draft"
    CONFIRMED = "confirmed"
    DONE = "done"


class VisitCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str | None = Field(default=None, min_length=1, max_length=128)
    patient_name: str = Field(min_length=1, max_length=128)
    doctor_name: str | None = Field(default=None, max_length=128)
    visit_date: datetime | None = None
    symptoms: str | None = Field(default=None, max_length=5000)
    fee: float = Field(default=0.0, ge=0, le=1_000_000)
    notes: str | None = Field(default=None, max_length=10_000)

    @field_validator("visit_date")
    @classmethod
    def require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("visit_date must include a timezone offset")
        return value


class VisitUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str | None = Field(default=None, min_length=1, max_length=128)
    patient_name: str | None = Field(default=None, min_length=1, max_length=128)
    doctor_name: str | None = Field(default=None, max_length=128)
    visit_date: datetime | None = None
    symptoms: str | None = Field(default=None, max_length=5000)
    fee: float | None = Field(default=None, ge=0, le=1_000_000)
    notes: str | None = Field(default=None, max_length=10_000)

    @field_validator("visit_date")
    @classmethod
    def require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("visit_date must include a timezone offset")
        return value


class VisitResponse(BaseModel):
    id: int
    name: str
    patient_name: str
    doctor_name: str | None = None
    visit_date: datetime | None = None
    symptoms: str | None = None
    fee: float
    state: VisitState
    notes: str | None = None
    create_date: datetime | None = None
    write_date: datetime | None = None

    @field_validator("visit_date", "create_date", "write_date", mode="after")
    @classmethod
    def normalize_odoo_datetime(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value

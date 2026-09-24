from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T=TypeVar("T")

class DataResponse(BaseModel, Generic[T]):
    data: T
    meta: dict[str, Any] = Field(default_factory=dict)

class PaginationMeta(BaseModel):
    page:int
    page_size:int
    total:int
    total_pages:int

class PaginatedResponse(BaseModel, Generic[T]):
    data:list[T]
    meta:PaginationMeta

class ErrorDetail(BaseModel):
    code:str
    message:str
    details:Any|None=None
    request_id:str

class ErrorResponse(BaseModel):
    error:ErrorDetail

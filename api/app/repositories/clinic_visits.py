from __future__ import annotations

import asyncio
from typing import Any

from app.core.exceptions import OdooServiceError
from app.integrations.odoo.client import OdooClient

VISIT_FIELDS = ["id","name","patient_name","doctor_name","visit_date","symptoms","fee","state","notes","create_date","write_date"]


class ClinicVisitRepository:
    MODEL = "clinic.visit"

    def __init__(self, client: OdooClient) -> None:
        self._client = client

    async def list(self, *, domain: list[list[Any]], offset: int, limit: int, order: str) -> tuple[list[dict[str, Any]], int]:
        records, total = await asyncio.gather(
            self._client.call(self.MODEL,"search_read",{"domain":domain,"fields":VISIT_FIELDS,"offset":offset,"limit":limit,"order":order},retry_safe=True),
            self._client.call(self.MODEL,"search_count",{"domain":domain},retry_safe=True),
        )
        if not isinstance(records,list) or not isinstance(total,int):
            raise OdooServiceError("Odoo returned an unexpected visit list response")
        return [self._normalize(record) for record in records], total

    async def get(self, visit_id: int) -> dict[str, Any] | None:
        records = await self._client.call(self.MODEL,"search_read",{"domain":[["id","=",visit_id]],"fields":VISIT_FIELDS,"limit":1},retry_safe=True)
        if not isinstance(records,list):
            raise OdooServiceError("Odoo returned an unexpected visit response")
        return self._normalize(records[0]) if records else None

    async def create(self, values: dict[str, Any]) -> int:
        result = await self._client.call(self.MODEL,"create",{"vals_list":[values]})
        if isinstance(result,int): return result
        if isinstance(result,list) and result and isinstance(result[0],int): return result[0]
        raise OdooServiceError("Odoo did not return the created visit id")

    async def update(self, visit_id: int, values: dict[str, Any]) -> None:
        result = await self._client.call(self.MODEL,"write",{"ids":[visit_id],"vals":values})
        if result is not True: raise OdooServiceError("Odoo did not confirm the visit update")

    async def delete(self, visit_id: int) -> None:
        result = await self._client.call(self.MODEL,"unlink",{"ids":[visit_id]})
        if result is not True: raise OdooServiceError("Odoo did not confirm the visit deletion")

    async def confirm(self, visit_id: int) -> None:
        await self._client.call(self.MODEL,"action_confirm",{"ids":[visit_id]})

    async def complete(self, visit_id: int) -> None:
        await self._client.call(self.MODEL,"action_done",{"ids":[visit_id]})

    @staticmethod
    def _normalize(record: dict[str, Any]) -> dict[str, Any]:
        normalized=dict(record)
        for field in ("doctor_name","visit_date","symptoms","notes","create_date","write_date"):
            if normalized.get(field) is False: normalized[field]=None
        return normalized

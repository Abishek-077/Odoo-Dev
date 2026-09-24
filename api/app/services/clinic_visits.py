from __future__ import annotations

from datetime import UTC, datetime
from math import ceil
from typing import Any

from app.core.exceptions import ResourceNotFoundError
from app.repositories.clinic_visits import ClinicVisitRepository
from app.schemas.common import PaginationMeta
from app.schemas.visit import VisitCreate, VisitResponse, VisitState, VisitUpdate

_SORT_FIELDS={"id","visit_date","patient_name","fee","state"}


class ClinicVisitService:
    def __init__(self, repository: ClinicVisitRepository) -> None:
        self._repository=repository

    async def list(self,*,page:int,page_size:int,state:VisitState|None,patient_name:str|None,sort:str)->tuple[list[VisitResponse],PaginationMeta]:
        domain:list[list[Any]]=[]
        if state is not None: domain.append(["state","=",state.value])
        if patient_name: domain.append(["patient_name","ilike",patient_name])
        descending=sort.startswith("-")
        sort_field=sort[1:] if descending else sort
        if sort_field not in _SORT_FIELDS:
            sort_field="visit_date"; descending=True
        order=f"{sort_field} {'desc' if descending else 'asc'}, id desc"
        offset=(page-1)*page_size
        records,total=await self._repository.list(domain=domain,offset=offset,limit=page_size,order=order)
        data=[VisitResponse.model_validate(record) for record in records]
        return data,PaginationMeta(page=page,page_size=page_size,total=total,total_pages=ceil(total/page_size) if total else 0)

    async def get(self,visit_id:int)->VisitResponse:
        record=await self._repository.get(visit_id)
        if record is None: raise ResourceNotFoundError("Clinic visit",visit_id)
        return VisitResponse.model_validate(record)

    async def create(self,payload:VisitCreate)->VisitResponse:
        visit_id=await self._repository.create(_odoo_values(payload.model_dump(exclude_none=True)))
        return await self.get(visit_id)

    async def update(self,visit_id:int,payload:VisitUpdate)->VisitResponse:
        await self.get(visit_id)
        values=_odoo_values(payload.model_dump(exclude_unset=True,exclude_none=True))
        if values: await self._repository.update(visit_id,values)
        return await self.get(visit_id)

    async def delete(self,visit_id:int)->None:
        await self.get(visit_id); await self._repository.delete(visit_id)

    async def confirm(self,visit_id:int)->VisitResponse:
        await self.get(visit_id); await self._repository.confirm(visit_id); return await self.get(visit_id)

    async def complete(self,visit_id:int)->VisitResponse:
        await self.get(visit_id); await self._repository.complete(visit_id); return await self.get(visit_id)


def _odoo_values(values:dict[str,Any])->dict[str,Any]:
    converted=dict(values)
    value=converted.get("visit_date")
    if isinstance(value,datetime):
        converted["visit_date"]=value.astimezone(UTC).replace(tzinfo=None).strftime("%Y-%m-%d %H:%M:%S")
    return converted

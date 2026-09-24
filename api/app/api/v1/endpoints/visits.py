from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.api.dependencies import get_visit_service, require_scopes
from app.core.security import AuthContext
from app.schemas.common import DataResponse, PaginatedResponse
from app.schemas.visit import VisitCreate, VisitResponse, VisitState, VisitUpdate
from app.services.clinic_visits import ClinicVisitService

router = APIRouter(prefix="/visits", tags=["clinic visits"])

ReadAuth = Annotated[AuthContext, Depends(require_scopes("visits:read"))]
WriteAuth = Annotated[AuthContext, Depends(require_scopes("visits:write"))]
DeleteAuth = Annotated[AuthContext, Depends(require_scopes("visits:delete"))]
VisitService = Annotated[ClinicVisitService, Depends(get_visit_service)]
SortValue = Literal[
    "id",
    "-id",
    "visit_date",
    "-visit_date",
    "patient_name",
    "-patient_name",
    "fee",
    "-fee",
    "state",
    "-state",
]


@router.get("", response_model=PaginatedResponse[VisitResponse])
async def list_visits(
    _: ReadAuth,
    service: VisitService,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 25,
    state_filter: Annotated[VisitState | None, Query(alias="state")] = None,
    patient_name: Annotated[str | None, Query(min_length=1, max_length=128)] = None,
    sort: Annotated[SortValue, Query()] = "-visit_date",
) -> PaginatedResponse[VisitResponse]:
    data, meta = await service.list(
        page=page,
        page_size=page_size,
        state=state_filter,
        patient_name=patient_name,
        sort=sort,
    )
    return PaginatedResponse(data=data, meta=meta)


@router.get("/{visit_id}", response_model=DataResponse[VisitResponse])
async def get_visit(
    _: ReadAuth,
    service: VisitService,
    visit_id: Annotated[int, Path(gt=0)],
) -> DataResponse[VisitResponse]:
    return DataResponse(data=await service.get(visit_id))


@router.post("", response_model=DataResponse[VisitResponse], status_code=status.HTTP_201_CREATED)
async def create_visit(
    payload: VisitCreate,
    _: WriteAuth,
    service: VisitService,
) -> DataResponse[VisitResponse]:
    return DataResponse(data=await service.create(payload))


@router.patch("/{visit_id}", response_model=DataResponse[VisitResponse])
async def update_visit(
    payload: VisitUpdate,
    _: WriteAuth,
    service: VisitService,
    visit_id: Annotated[int, Path(gt=0)],
) -> DataResponse[VisitResponse]:
    return DataResponse(data=await service.update(visit_id, payload))


@router.post("/{visit_id}/confirm", response_model=DataResponse[VisitResponse])
async def confirm_visit(
    _: WriteAuth,
    service: VisitService,
    visit_id: Annotated[int, Path(gt=0)],
) -> DataResponse[VisitResponse]:
    return DataResponse(data=await service.confirm(visit_id))


@router.post("/{visit_id}/complete", response_model=DataResponse[VisitResponse])
async def complete_visit(
    _: WriteAuth,
    service: VisitService,
    visit_id: Annotated[int, Path(gt=0)],
) -> DataResponse[VisitResponse]:
    return DataResponse(data=await service.complete(visit_id))


@router.delete("/{visit_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_visit(
    _: DeleteAuth,
    service: VisitService,
    visit_id: Annotated[int, Path(gt=0)],
) -> Response:
    await service.delete(visit_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

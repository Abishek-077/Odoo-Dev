from __future__ import annotations

from collections.abc import AsyncIterator

import httpx
import pytest

from app.api.dependencies import get_visit_service
from app.core.config import get_settings
from app.core.security import create_access_token
from app.main import create_app
from app.schemas.common import PaginationMeta
from app.schemas.visit import VisitCreate, VisitResponse, VisitState, VisitUpdate


class FakeVisitService:
    def __init__(self) -> None:
        self.visit=VisitResponse(id=1,name="VISIT-001",patient_name="Test Patient",doctor_name="Test Doctor",visit_date="2026-09-24T08:00:00Z",symptoms="Headache",fee=50.0,state=VisitState.DRAFT,notes=None)
    async def list(self,**_:object): return [self.visit],PaginationMeta(page=1,page_size=25,total=1,total_pages=1)
    async def get(self,visit_id:int): return self.visit.model_copy(update={"id":visit_id})
    async def create(self,payload:VisitCreate): return self.visit.model_copy(update={"patient_name":payload.patient_name})
    async def update(self,visit_id:int,payload:VisitUpdate): return self.visit.model_copy(update={"id":visit_id,**payload.model_dump(exclude_unset=True,exclude_none=True)})
    async def confirm(self,visit_id:int): return self.visit.model_copy(update={"id":visit_id,"state":VisitState.CONFIRMED})
    async def complete(self,visit_id:int): return self.visit.model_copy(update={"id":visit_id,"state":VisitState.DONE})
    async def delete(self,visit_id:int)->None: return None

@pytest.fixture
def fake_service(): return FakeVisitService()

@pytest.fixture
def app(fake_service):
    application=create_app(); application.dependency_overrides[get_visit_service]=lambda:fake_service; return application

@pytest.fixture
async def client(app)->AsyncIterator[httpx.AsyncClient]:
    transport=httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport,base_url="http://testserver") as session: yield session

@pytest.fixture
def bearer_headers()->dict[str,str]:
    settings=get_settings(); token,_=create_access_token(settings,settings.auth_client_id); return {"Authorization":f"Bearer {token}"}

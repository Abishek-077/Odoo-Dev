from typing import Any
import pytest
from app.schemas.visit import VisitCreate, VisitState
from app.services.clinic_visits import ClinicVisitService

class FakeRepository:
    def __init__(self):
        self.created:dict[str,Any]|None=None
        self.record={"id":1,"name":"New Visit","patient_name":"Patient","doctor_name":None,"visit_date":"2026-09-24 08:00:00","symptoms":None,"fee":0.0,"state":"draft","notes":None,"create_date":"2026-09-24 08:00:00","write_date":"2026-09-24 08:00:00"}
    async def create(self,values): self.created=values; return 1
    async def get(self,visit_id): return {**self.record,"id":visit_id}

@pytest.mark.asyncio
async def test_create_visit_keeps_state_in_odoo_workflow():
    repo=FakeRepository(); service=ClinicVisitService(repo)  # type: ignore[arg-type]
    visit=await service.create(VisitCreate(patient_name="Patient"))
    assert repo.created is not None; assert "state" not in repo.created; assert visit.state==VisitState.DRAFT

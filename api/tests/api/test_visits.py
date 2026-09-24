import pytest

@pytest.mark.asyncio
async def test_list_visits_requires_auth(client):
    assert (await client.get("/api/v1/visits")).status_code==401

@pytest.mark.asyncio
async def test_list_visits(client,bearer_headers):
    response=await client.get("/api/v1/visits",headers=bearer_headers); assert response.status_code==200
    body=response.json(); assert body["meta"]["total"]==1; assert body["data"][0]["patient_name"]=="Test Patient"

@pytest.mark.asyncio
async def test_create_visit_rejects_direct_state_mutation(client,bearer_headers):
    response=await client.post("/api/v1/visits",headers=bearer_headers,json={"patient_name":"Patient","state":"done"})
    assert response.status_code==422; assert response.json()["error"]["code"]=="VALIDATION_ERROR"

@pytest.mark.asyncio
async def test_confirm_visit(client,bearer_headers):
    response=await client.post("/api/v1/visits/1/confirm",headers=bearer_headers)
    assert response.status_code==200; assert response.json()["data"]["state"]=="confirmed"

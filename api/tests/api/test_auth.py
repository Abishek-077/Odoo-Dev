import pytest

@pytest.mark.asyncio
async def test_issue_token(client):
    response=await client.post("/api/v1/auth/token",json={"client_id":"clinic-service","client_secret":"dev-client-secret"})
    assert response.status_code==200
    body=response.json(); assert body["token_type"]=="bearer"; assert body["access_token"]; assert body["expires_in"]>0

@pytest.mark.asyncio
async def test_reject_bad_client_secret(client):
    response=await client.post("/api/v1/auth/token",json={"client_id":"clinic-service","client_secret":"wrong-secret"})
    assert response.status_code==401
    assert response.json()["error"]["code"]=="AUTHENTICATION_FAILED"

import httpx
import pytest

from app.core.config import Settings
from app.core.exceptions import OdooAuthenticationError, OdooConnectionError
from app.integrations.odoo.client import OdooClient

@pytest.mark.asyncio
async def test_odoo_client_sends_json2_headers():
    captured={}
    async def handler(request:httpx.Request)->httpx.Response:
        captured["authorization"]=request.headers.get("Authorization"); captured["database"]=request.headers.get("X-Odoo-Database"); captured["path"]=request.url.path; return httpx.Response(200,json=2)
    client=OdooClient(Settings(),transport=httpx.MockTransport(handler))
    try: result=await client.call("clinic.visit","search_count",{"domain":[]},retry_safe=True)
    finally: await client.close()
    assert result==2; assert captured["authorization"].startswith("Bearer "); assert captured["database"]=="clinic_dev"; assert captured["path"]=="/json/2/clinic.visit/search_count"

@pytest.mark.asyncio
async def test_odoo_client_maps_401():
    async def handler(_:httpx.Request)->httpx.Response: return httpx.Response(401,json={"message":"Invalid apikey"})
    client=OdooClient(Settings(),transport=httpx.MockTransport(handler))
    try:
        with pytest.raises(OdooAuthenticationError): await client.call("clinic.visit","search_count",{"domain":[]})
    finally: await client.close()

@pytest.mark.asyncio
async def test_odoo_client_retries_safe_503():
    attempts=0
    async def handler(_:httpx.Request)->httpx.Response:
        nonlocal attempts; attempts+=1
        return httpx.Response(503,json={"message":"down"}) if attempts<3 else httpx.Response(200,json=1)
    client=OdooClient(Settings(odoo_retry_attempts=3),transport=httpx.MockTransport(handler))
    try: result=await client.call("clinic.visit","search_count",{"domain":[]},retry_safe=True)
    finally: await client.close()
    assert result==1; assert attempts==3

@pytest.mark.asyncio
async def test_odoo_client_does_not_retry_unsafe_write():
    attempts=0
    async def handler(_:httpx.Request)->httpx.Response:
        nonlocal attempts; attempts+=1; return httpx.Response(503,json={"message":"down"})
    client=OdooClient(Settings(),transport=httpx.MockTransport(handler))
    try:
        with pytest.raises(OdooConnectionError): await client.call("clinic.visit","write",{"ids":[1],"vals":{"fee":20}})
    finally: await client.close()
    assert attempts==1

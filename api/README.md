# Clinic FastAPI

Production-oriented FastAPI façade for the Odoo 19 `clinic.visit` model.

## Architecture

```text
Client
  -> Nginx / API gateway
  -> FastAPI /api/v1
  -> application service
  -> Odoo JSON-2 adapter
  -> Odoo ORM + ACLs + record rules
  -> PostgreSQL
```

FastAPI never writes Odoo PostgreSQL tables directly. Odoo remains the system of record and the existing `action_confirm()` / `action_done()` methods remain the workflow authority.

## Odoo 19 API key

Create a dedicated least-privilege Odoo integration user, grant only the Clinic permissions it requires, then create an API key under **Preferences -> Account Security -> New API Key**. Store that value only in `ODOO_API_KEY` / your secrets manager. Do not use the Odoo administrator account for the integration.

## Native local run

```powershell
cd api
Copy-Item .env.example .env
# Edit .env: set ODOO_API_KEY and local secrets
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs`.

## Get an API access token

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"client_id":"clinic-service","client_secret":"<AUTH_CLIENT_SECRET>"}'
```

Use the returned JWT:

```bash
curl http://127.0.0.1:8000/api/v1/visits \
  -H "Authorization: Bearer <JWT>"
```

## Endpoints

| Method | Endpoint | Scope | Purpose |
|---|---|---|---|
| POST | `/api/v1/auth/token` | client credentials | Issue short-lived JWT |
| GET | `/api/v1/visits` | `visits:read` | Paginated/searchable visit list |
| GET | `/api/v1/visits/{id}` | `visits:read` | Read a visit |
| POST | `/api/v1/visits` | `visits:write` | Create a draft visit |
| PATCH | `/api/v1/visits/{id}` | `visits:write` | Update allowed fields |
| POST | `/api/v1/visits/{id}/confirm` | `visits:write` | Run Odoo `action_confirm` |
| POST | `/api/v1/visits/{id}/complete` | `visits:write` | Run Odoo `action_done` |
| DELETE | `/api/v1/visits/{id}` | `visits:delete` | Delete visit if Odoo allows it |
| GET | `/health/live` | public | Process liveness |
| GET | `/health/ready` | public/internal | Odoo-backed readiness |
| GET | `/metrics` | internal only | Prometheus metrics |

Clients cannot submit arbitrary Odoo model names, methods, domains, fields, or state transitions.

## Tests

```bash
cd api
pytest -q
ruff check app tests
mypy app
```

## Docker

From the repository root:

```bash
cp api/.env.example api/.env
# Set ODOO_URL=http://host.docker.internal:8069 when Odoo runs natively on the host.
docker compose -f compose.api.yml up --build
```

The gateway is then available on `http://localhost:8080`.

## Production notes

- Set `APP_ENV=production`; startup rejects development secrets and wildcard CORS/trusted-host settings.
- Terminate TLS at the ingress/gateway. The included Nginx file is HTTP-only and is intended to sit behind TLS or be adapted with certificates.
- Restrict `/metrics` to your monitoring network in real deployments.
- Rotate the Odoo API key and API client secret regularly.
- The Odoo API key identity determines Odoo ACL/record-rule enforcement. Use a dedicated bot user with minimum required permissions.
- Read calls have bounded retries with exponential backoff. Writes are never retried automatically to prevent duplicate side effects.

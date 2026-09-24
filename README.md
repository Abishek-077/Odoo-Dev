# Odoo Dev

Local Odoo 19 development workspace for custom addons.

## Included Module

`custom_addons/clinic_visit_manager`

This addon adds a Clinic Visit Manager with:

- Clinic visit model
- Visit list and form views
- Clinic and Visits menus
- Draft -> Confirmed -> Done workflow
- Odoo-level validation for visit state transitions and non-negative fees
- Basic legacy JSON-RPC controller endpoint
- Access rights for internal users

## Production FastAPI Layer

A separate production-oriented API façade lives in `api/`. It uses Odoo 19's JSON-2 API and keeps Odoo as the system of record. FastAPI never writes Odoo PostgreSQL tables directly.

```text
Client -> Nginx/API Gateway -> FastAPI -> Service -> Odoo JSON-2 -> Odoo ORM -> PostgreSQL
```

Included API capabilities:

- `/api/v1` versioning
- short-lived JWT machine authentication
- scope-based authorization
- paginated/filterable clinic visit endpoints
- explicit workflow actions instead of direct state mutation
- structured JSON logging and request/correlation IDs
- standardized error responses
- liveness/readiness endpoints
- Prometheus metrics
- Odoo timeouts and bounded retries for safe reads only
- Docker and Nginx configuration
- CI and automated tests

See [`api/README.md`](api/README.md) for full setup instructions.

## Local Odoo Setup

This project is configured for local Windows development without Docker.

Expected local paths:

```text
Python: C:\Users\techn\AppData\Local\Programs\Python\Python312\python.exe
PostgreSQL tools: C:\Program Files\PostgreSQL\18\bin
```

Start the project-local PostgreSQL server:

```cmd
start-local-postgres.cmd
```

Test the database connection:

```cmd
test-odoo-db.cmd
```

Start Odoo with the development database:

```cmd
run-odoo.cmd -d clinic_dev
```

Open:

```text
http://localhost:8069
```

Default login for the initialized development database:

```text
Email: admin
Password: admin
```

The credentials above are local-development defaults only. Do not use them for a shared or production deployment.

## Upgrade The Custom Module

After changing Python, XML, or CSV files in the addon:

```cmd
run-odoo.cmd -d clinic_dev -u clinic_visit_manager --stop-after-init
run-odoo.cmd -d clinic_dev
```

## Notes

- The full upstream Odoo source checkout is intentionally ignored by Git.
- Local virtual environments, PostgreSQL data, Odoo filestore data, logs, API `.env` files, and temp files are ignored.
- Add custom Odoo modules under `custom_addons/`.

# FastAPI production layer

This change adds a production-oriented FastAPI API layer in `api/` while keeping Odoo 19 as the system of record.

Key boundaries:

- public clients never receive Odoo credentials;
- FastAPI never writes Odoo PostgreSQL tables directly;
- Odoo access uses the Odoo 19 JSON-2 API with a dedicated API key user;
- route handlers delegate to services, services delegate to repositories, and repositories delegate to the Odoo adapter;
- `clinic.visit.action_confirm` and `clinic.visit.action_done` remain the authoritative workflow operations;
- request validation prevents public callers from supplying arbitrary Odoo domains/model methods or directly mutating `state`;
- Nginx provides coarse rate limiting and security headers;
- liveness, readiness, metrics, structured JSON logging, request IDs, tests, Docker and CI are included.

See `api/README.md` for setup and endpoint documentation.

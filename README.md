# Odoo Dev

Local Odoo 19 development workspace for custom addons.

## Included Module

`custom_addons/clinic_visit_manager`

This addon adds a simple Clinic Visit Manager with:

- Clinic visit model
- Visit list and form views
- Clinic and Visits menus
- Confirm and Mark Done workflow buttons
- Basic JSON-RPC controller endpoint
- Access rights for internal users

## Local Setup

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

## Upgrade The Custom Module

After changing Python, XML, or CSV files in the addon:

```cmd
run-odoo.cmd -d clinic_dev -u clinic_visit_manager --stop-after-init
run-odoo.cmd -d clinic_dev
```

## Notes

- The full upstream Odoo source checkout is intentionally ignored by Git.
- Local virtual environments, PostgreSQL data, Odoo filestore data, logs, and temp files are ignored.
- Add custom Odoo modules under `custom_addons/`.

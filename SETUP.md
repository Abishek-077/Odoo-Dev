# Odoo Local Setup

This workspace is prepared for Odoo 19 development on Windows.

## Native Windows Setup

Python 3.12 is installed at:

```text
C:\Users\techn\AppData\Local\Programs\Python\Python312\python.exe
```

The project virtual environment is:

```text
.venv
```

Odoo's Python dependencies have been installed into that virtual environment.

PostgreSQL binaries are used from:

```text
C:\Program Files\PostgreSQL\18\bin
```

Create and start the project-local PostgreSQL server:

```cmd
start-local-postgres.cmd
```

This creates `.postgres-data` in the project and runs PostgreSQL on port `5433` with:

```text
user: odoo
password: odoo
```

Check the Odoo database login:

```cmd
test-odoo-db.cmd
```

Start Odoo:

```powershell
.\run-odoo.ps1
```

Or from Command Prompt:

```cmd
run-odoo.cmd
```

Check the Odoo database login:

```cmd
test-odoo-db.cmd
```

If `python --version` is not recognized in Command Prompt, run this inside the project folder:

```cmd
use-python312.cmd
```

That only fixes the current Command Prompt window. The Odoo scripts do not depend on global `python`; they use `.venv\Scripts\python.exe` directly.

Open:

```text
http://localhost:8069
```

On the first screen, create a database. The master password is:

```text
admin
```

The native config file is:

```text
config\odoo-windows.conf
```

For local development, add custom modules under:

```text
custom_addons
```

Update a module after changing code:

```powershell
.\run-odoo.ps1 -d your_database_name -u your_module_name --stop-after-init
```

## Optional Native Tools

- `wkhtmltopdf` is not installed. Odoo can run without it, but PDF reports will need it.
- `rtlcss` is not installed. It is only needed for right-to-left asset generation.
- Node.js is installed and available.

## Notes

- The local checkout is branch `19.0`.
- The `custom_addons` folder is mounted through the local Windows config.
- Change `admin_passwd` in `config\odoo-windows.conf` before using this beyond local development.

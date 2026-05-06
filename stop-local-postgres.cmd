@echo off
setlocal

set "ROOT=%~dp0"
set "PGBIN=C:\Program Files\PostgreSQL\18\bin"
set "PGDATA=%ROOT%.postgres-data"

if not exist "%PGDATA%\PG_VERSION" (
    echo Local PostgreSQL data folder does not exist yet.
    exit /b 0
)

"%PGBIN%\pg_ctl.exe" -D "%PGDATA%" -w stop

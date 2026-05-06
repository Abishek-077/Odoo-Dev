@echo off
setlocal

set "ROOT=%~dp0"
set "PGBIN=C:\Program Files\PostgreSQL\18\bin"
set "PGDATA=%ROOT%.postgres-data"
set "LOGDIR=%ROOT%logs"

if not exist "%PGDATA%\PG_VERSION" (
    call "%ROOT%init-local-postgres.cmd" || exit /b 1
)

mkdir "%LOGDIR%" 2>nul

"%PGBIN%\pg_ctl.exe" -D "%PGDATA%" status >nul 2>nul
if "%ERRORLEVEL%"=="0" (
    echo Local PostgreSQL is already running.
    exit /b 0
)

"%PGBIN%\pg_ctl.exe" -D "%PGDATA%" -l "%LOGDIR%\postgres.log" -w start

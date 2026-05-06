@echo off
setlocal

set "ROOT=%~dp0"
set "PYTHON=%ROOT%.venv\Scripts\python.exe"
set "ODOO_BIN=%ROOT%odoo\odoo-bin"
set "CONFIG=%ROOT%config\odoo-windows.conf"
set "POSTGRES_BIN=C:\Program Files\PostgreSQL\18\bin"

if not exist "%PYTHON%" (
    echo Virtual environment Python was not found at:
    echo %PYTHON%
    exit /b 1
)

if exist "%POSTGRES_BIN%" (
    set "PATH=%POSTGRES_BIN%;%PATH%"
)

"%PYTHON%" "%ODOO_BIN%" -c "%CONFIG%" --dev=reload,qweb,werkzeug,xml %*

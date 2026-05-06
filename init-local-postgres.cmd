@echo off
setlocal

set "ROOT=%~dp0"
set "PGBIN=C:\Program Files\PostgreSQL\18\bin"
set "PGDATA=%ROOT%.postgres-data"
set "LOGDIR=%ROOT%logs"
set "PWFILE=%ROOT%.tmp\postgres-password.txt"

if not exist "%PGBIN%\initdb.exe" (
    echo PostgreSQL binaries were not found at:
    echo %PGBIN%
    echo.
    echo Install PostgreSQL for Windows, then run this again.
    exit /b 1
)

if exist "%PGDATA%\PG_VERSION" (
    echo Local PostgreSQL data folder already exists:
    echo %PGDATA%
    exit /b 0
)

mkdir "%LOGDIR%" 2>nul
mkdir "%ROOT%.tmp" 2>nul

> "%PWFILE%" echo odoo

"%PGBIN%\initdb.exe" -D "%PGDATA%" -U odoo --encoding=UTF8 --locale=C --auth=scram-sha-256 --pwfile="%PWFILE%"
set "INIT_EXIT=%ERRORLEVEL%"
del "%PWFILE%" 2>nul

if not "%INIT_EXIT%"=="0" (
    exit /b %INIT_EXIT%
)

>> "%PGDATA%\postgresql.conf" echo port = 5433
>> "%PGDATA%\postgresql.conf" echo listen_addresses = '127.0.0.1'

echo Local PostgreSQL initialized.
echo user: odoo
echo password: odoo
echo port: 5433

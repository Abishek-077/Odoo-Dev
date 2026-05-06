@echo off
setlocal

set "PSQL=C:\Program Files\PostgreSQL\18\bin\psql.exe"

if not exist "%PSQL%" (
    echo PostgreSQL psql.exe was not found at:
    echo %PSQL%
    exit /b 1
)

set "PGPASSWORD=odoo"
"%PSQL%" -h 127.0.0.1 -p 5433 -U odoo -d postgres -c "SELECT current_user, current_database();"
set "PGPASSWORD="

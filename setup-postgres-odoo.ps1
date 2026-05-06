$ErrorActionPreference = "Stop"

$psql = "C:\Program Files\PostgreSQL\18\bin\psql.exe"
if (-not (Test-Path $psql)) {
    throw "PostgreSQL psql.exe was not found at $psql"
}

$securePassword = Read-Host "PostgreSQL postgres user password" -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($securePassword)
try {
    $env:PGPASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)

    & $psql -h 127.0.0.1 -U postgres -d postgres -v ON_ERROR_STOP=1 -c "DO `$`$ BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'odoo') THEN CREATE ROLE odoo LOGIN PASSWORD 'odoo' CREATEDB; ELSE ALTER ROLE odoo WITH LOGIN PASSWORD 'odoo' CREATEDB; END IF; END `$`$;"
    & $psql -h 127.0.0.1 -U postgres -d postgres -v ON_ERROR_STOP=1 -c "SELECT rolname, rolcreatedb FROM pg_roles WHERE rolname = 'odoo';"
}
finally {
    $env:PGPASSWORD = $null
    if ($bstr -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    }
}

Write-Host "PostgreSQL role 'odoo' is ready. Odoo will use db_user=odoo and db_password=odoo."

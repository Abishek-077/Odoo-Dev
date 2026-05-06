$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $root ".venv\Scripts\python.exe"
$odooBin = Join-Path $root "odoo\odoo-bin"
$config = Join-Path $root "config\odoo-windows.conf"
$postgresBin = "C:\Program Files\PostgreSQL\18\bin"
$dataDir = Join-Path $root ".odoo-data"

if (-not (Test-Path $python)) {
    throw "Virtual environment Python was not found at $python"
}

if (-not (Test-Path $odooBin)) {
    throw "Odoo executable was not found at $odooBin"
}

if (-not (Test-Path $config)) {
    throw "Odoo config was not found at $config"
}

New-Item -ItemType Directory -Force $dataDir | Out-Null

if (Test-Path $postgresBin) {
    $env:PATH = "$postgresBin;$env:PATH"
}

& $python $odooBin -c $config --dev=reload,qweb,werkzeug,xml @args

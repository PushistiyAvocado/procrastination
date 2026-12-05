$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    throw 'The project environment is missing. Create .venv and install requirements.txt first.'
}

& $python -m waitress --listen=127.0.0.1:8003 app:app

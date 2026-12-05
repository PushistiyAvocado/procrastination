$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
$waitressPackage = Join-Path $projectRoot '.venv\Lib\site-packages\waitress'
if (-not (Test-Path $python) -or -not (Test-Path $waitressPackage)) {
    throw 'The project environment is missing. Install requirements.txt in .venv first.'
}
if (-not (Test-Path (Join-Path $projectRoot '.env'))) {
    throw 'The .env file is missing. Copy .env.example to .env and set DJANGO_SECRET_KEY.'
}

& $python manage.py check
if ($LASTEXITCODE -ne 0) {
    throw 'Django checks failed; the site was not started.'
}

& $python -m config.serve
if ($LASTEXITCODE -ne 0) {
    throw 'Waitress stopped with an error.'
}

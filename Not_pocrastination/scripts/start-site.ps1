$port = 8004
if ($args.Count -gt 0) {
    $port = [int]$args[0]
}

$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

$python = Join-Path $projectRoot '.venv-deploy\Scripts\python.exe'
$waitressPackage = Join-Path $projectRoot '.venv-deploy\Lib\site-packages\waitress'
if (-not (Test-Path $python) -or -not (Test-Path $waitressPackage)) {
    throw 'The deployment environment is missing. Run scripts/prepare-site.ps1 first.'
}
if (-not (Test-Path (Join-Path $projectRoot '.env'))) {
    throw 'The .env file is missing. Copy .env.example to .env and set DJANGO_SECRET_KEY.'
}

& $python manage.py check
if ($LASTEXITCODE -ne 0) {
    throw 'Django checks failed; the site was not started.'
}

$env:PORT = [string]$port
& $python -m config.serve
if ($LASTEXITCODE -ne 0) {
    throw 'Waitress stopped with an error.'
}

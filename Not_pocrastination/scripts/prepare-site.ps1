$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

$python = Join-Path $projectRoot '.venv-deploy\Scripts\python.exe'
if (-not (Test-Path $python)) {
    throw 'The project virtual environment is missing. Create .venv and install requirements.txt first.'
}
if (-not (Test-Path (Join-Path $projectRoot '.env'))) {
    throw 'The .env file is missing. Copy .env.example to .env and set DJANGO_SECRET_KEY.'
}

& $python manage.py check --deploy
if ($LASTEXITCODE -ne 0) {
    throw 'Django deployment checks failed.'
}

& $python manage.py migrate --noinput
if ($LASTEXITCODE -ne 0) {
    throw 'Django database migrations failed.'
}

& $python manage.py collectstatic --noinput
if ($LASTEXITCODE -ne 0) {
    throw 'Collecting static files failed.'
}

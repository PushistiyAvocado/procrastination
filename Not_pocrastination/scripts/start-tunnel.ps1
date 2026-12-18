$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$config = Join-Path $projectRoot 'cloudflared\config.yml'
$cloudflared = Get-Command cloudflared -ErrorAction SilentlyContinue

if (-not $cloudflared) {
    throw 'cloudflared was not found in PATH. Install it from the official Cloudflare downloads page and reopen PowerShell.'
}
if (-not (Test-Path $config)) {
    throw 'cloudflared\config.yml is missing. Copy config.yml.example, then set the Tunnel UUID and credentials-file path.'
}

& $cloudflared.Source tunnel --protocol http2 --config $config run procrastination-site
if ($LASTEXITCODE -ne 0) {
    throw 'Cloudflare Tunnel stopped with an error.'
}

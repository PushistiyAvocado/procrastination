param([int]$Port = 8004)

$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot '.venv-deploy\Scripts\python.exe'
$venvConfig = Join-Path $projectRoot '.venv-deploy\pyvenv.cfg'
$startScript = Join-Path $PSScriptRoot 'start-site.ps1'
$stdout = Join-Path $env:TEMP 'np-v2-waitress-out.log'
$stderr = Join-Path $env:TEMP 'np-v2-waitress-err.log'

if (-not (Test-Path $python) -or -not (Test-Path $venvConfig)) {
    throw 'The deployment environment is missing. Run scripts/prepare-site.ps1 first.'
}

$homeLine = Get-Content $venvConfig | Where-Object { $_ -match '^home\s*=' } | Select-Object -First 1
if (-not $homeLine) {
    throw 'Could not identify the Python interpreter for this deployment.'
}
$pythonHome = ($homeLine -split '=', 2)[1].Trim()
$expectedInterpreter = [System.IO.Path]::GetFullPath((Join-Path $pythonHome 'python.exe'))

$listenerLines = @(netstat -ano -p tcp | Select-String "^\s*TCP\s+127\.0\.0\.1:$Port\s+\S+\s+LISTENING\s+(\d+)\s*$")
if ($listenerLines.Count -gt 1) {
    throw "More than one local process is listening on port $Port; no process was stopped."
}

if ($listenerLines.Count -eq 1) {
    $listenerId = [int]$listenerLines[0].Matches[0].Groups[1].Value
    $listener = Get-Process -Id $listenerId -ErrorAction Stop
    $listenerPath = [System.IO.Path]::GetFullPath($listener.Path)
    if (-not [string]::Equals($listenerPath, $expectedInterpreter, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Port $Port belongs to '$listenerPath', not this project's Python. No process was stopped."
    }

    Stop-Process -Id $listenerId -Force
    Start-Sleep -Milliseconds 700
}

$arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$startScript`" $Port"
$launcher = Start-Process -FilePath 'powershell.exe' `
    -ArgumentList $arguments `
    -WorkingDirectory $projectRoot `
    -WindowStyle Hidden `
    -PassThru `
    -RedirectStandardOutput $stdout `
    -RedirectStandardError $stderr

Start-Sleep -Seconds 3
if ($launcher.HasExited) {
    Get-Content $stderr -Tail 30 -ErrorAction SilentlyContinue
    throw 'The site did not stay running. See the startup output above.'
}

Write-Host "Site restart requested on 127.0.0.1:$Port (PID $($launcher.Id))."

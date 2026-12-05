$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$tinkerbeanPidFile = Join-Path $PSScriptRoot '.local\backend.pid'
if (Test-Path -LiteralPath $tinkerbeanPidFile) {
    $tinkerbeanBackendPid = [int](Get-Content -LiteralPath $tinkerbeanPidFile)
    $tinkerbeanBackend = Get-CimInstance Win32_Process -Filter "ProcessId = $tinkerbeanBackendPid"
    if ($tinkerbeanBackend -and $tinkerbeanBackend.CommandLine -like '*uvicorn*backend.main:app*8741*') {
        Stop-Process -Id $tinkerbeanBackendPid
        Write-Host 'Tinkerbean has stopped. Your progress is saved.'
    }
}
$tinkerbeanDbConfig = Join-Path $PSScriptRoot '.local\database.json'
if (Test-Path -LiteralPath $tinkerbeanDbConfig) {
    $env:TINKERBEAN_DB_PASSWORD = (Get-Content -LiteralPath $tinkerbeanDbConfig -Raw | ConvertFrom-Json).password
    docker compose stop db
}

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function New-DemoValue { [guid]::NewGuid().ToString("N") }
$env:LOGIN_PASSWORD = New-DemoValue
$env:SIGNING_KEY = New-DemoValue
Write-Host "Usuario demo | Clave local temporal $env:LOGIN_PASSWORD"
Write-Host "Abre http://127.0.0.1:5000 y presiona Ctrl+C para terminar"
try { python local.py } finally { Remove-Item Env:LOGIN_PASSWORD,Env:SIGNING_KEY }

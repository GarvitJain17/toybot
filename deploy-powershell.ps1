# PowerShell deployment script for JobBot

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  JobBot AWS Deployment (PowerShell)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Load .env file if exists
if (Test-Path .env) {
    Write-Host "Loading credentials from .env file..." -ForegroundColor Yellow
    Get-Content .env | ForEach-Object {
        if ($_ -match '^([^=]+)=(.+)$') {
            $name = $matches[1]
            $value = $matches[2]
            Set-Item -Path "env:$name" -Value $value
        }
    }
}

# Check credentials
if (-not $env:TG_TOKEN) {
    Write-Host "ERROR: TG_TOKEN not set" -ForegroundColor Red
    Write-Host ""
    Write-Host "Set it with:" -ForegroundColor Yellow
    Write-Host '  $env:TG_TOKEN="your_token"' -ForegroundColor White
    Write-Host '  $env:TG_CHAT="your_chat_id"' -ForegroundColor White
    exit 1
}

if (-not $env:TG_CHAT) {
    Write-Host "ERROR: TG_CHAT not set" -ForegroundColor Red
    exit 1
}

Write-Host "Credentials loaded!" -ForegroundColor Green
Write-Host "Token: $($env:TG_TOKEN.Substring(0,10))..." -ForegroundColor Gray
Write-Host "Chat: $env:TG_CHAT" -ForegroundColor Gray
Write-Host ""

# Run the batch file with credentials in environment
cmd /c deploy-windows.bat aws

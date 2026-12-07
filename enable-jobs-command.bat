@echo off
echo ========================================
echo   Enable /jobs Command
echo ========================================
echo.

set AWS_REGION=ap-southeast-2

echo [1/2] Creating Lambda Function URL...
aws lambda create-function-url-config ^
    --function-name jobbot ^
    --auth-type NONE ^
    --region %AWS_REGION% 2>nul

if errorlevel 1 (
    echo   Function URL may already exist, getting it...
)

echo.
echo [2/2] Getting Function URL...
for /f "tokens=*" %%a in ('aws lambda get-function-url-config --function-name jobbot --region %AWS_REGION% --query FunctionUrl --output text 2^>nul') do set FUNC_URL=%%a

if "%FUNC_URL%"=="" (
    echo   ERROR: Could not create/get function URL
    pause
    exit /b 1
)

echo   Done!
echo.

echo ========================================
echo   SUCCESS!
echo ========================================
echo.
echo Function URL: %FUNC_URL%
echo.
echo NEXT STEP: Set Telegram webhook
echo (Do this from home PC or phone, NOT company PC)
echo.
echo Open this URL in ANY browser:
echo.
echo https://api.telegram.org/bot9139199012:AAGPBR2ph21K5E7mo6dhnPuHsqLOkMWT--A/setWebhook?url=%FUNC_URL%
echo.
echo You should see: {"ok":true,"result":true}
echo.
echo Then test in Telegram: /jobs
echo.
pause

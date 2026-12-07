@echo off
echo ========================================
echo   Fix Lambda Function URL Permissions
echo ========================================
echo.

set AWS_REGION=ap-southeast-2

echo [1/3] Adding Function URL invoke permission...
aws lambda add-permission ^
    --function-name jobbot ^
    --statement-id FunctionURLAllowPublicAccess ^
    --action lambda:InvokeFunctionUrl ^
    --principal "*" ^
    --function-url-auth-type NONE ^
    --region %AWS_REGION% 2>nul

if errorlevel 1 (
    echo   Permission already exists or added
) else (
    echo   Permission added
)
echo.

echo [2/3] Getting Function URL...
for /f "tokens=*" %%a in ('aws lambda get-function-url-config --function-name jobbot --region %AWS_REGION% --query FunctionUrl --output text') do set FUNC_URL=%%a
echo   URL: %FUNC_URL%
echo.

echo [3/3] Testing Function URL directly...
curl -X POST "%FUNC_URL%" -H "Content-Type: application/json" -d "{\"body\":\"{\\\"message\\\":{\\\"chat\\\":{\\\"id\\\":\\\"5563970040\\\"},\\\"text\\\":\\\"/jobs\\\"}}\"}"
echo.
echo.

echo ========================================
echo   Complete!
echo ========================================
echo.
echo Try /jobs in Telegram now!
echo.
pause

@echo off
echo ========================================
echo   Test /jobs Command Directly
echo ========================================
echo.

set AWS_REGION=ap-southeast-2

echo Testing Lambda with webhook payload...
aws lambda invoke ^
    --function-name jobbot ^
    --payload file://test-webhook.json ^
    --cli-binary-format raw-in-base64-out ^
    --region %AWS_REGION% ^
    webhook-result.json

if errorlevel 1 (
    echo ERROR: Invocation failed
    pause
    exit /b 1
)

echo.
echo Result:
type webhook-result.json
echo.
echo.

echo Checking logs...
aws logs tail /aws/lambda/jobbot --region %AWS_REGION% --since 1m

echo.
echo ========================================
echo   Done!
echo ========================================
echo.
echo Check your Telegram - did you receive job list?
pause

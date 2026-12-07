@echo off
echo Deploying debug handler...

set AWS_REGION=ap-southeast-2

del debug.zip 2>nul
powershell -Command "Compress-Archive -Path debug-handler.py -DestinationPath debug.zip"

aws lambda create-function ^
    --function-name jobbot-debug ^
    --runtime python3.11 ^
    --handler debug-handler.handler ^
    --role arn:aws:iam::138067046863:role/jobbot-role ^
    --zip-file fileb://debug.zip ^
    --timeout 30 ^
    --region %AWS_REGION% 2>nul

if errorlevel 1 (
    echo Updating existing...
    aws lambda update-function-code ^
        --function-name jobbot-debug ^
        --zip-file fileb://debug.zip ^
        --region %AWS_REGION%
)

echo.
echo Creating Function URL...
aws lambda create-function-url-config ^
    --function-name jobbot-debug ^
    --auth-type NONE ^
    --region %AWS_REGION% 2>nul

echo.
echo Getting URL...
for /f "tokens=*" %%a in ('aws lambda get-function-url-config --function-name jobbot-debug --region %AWS_REGION% --query FunctionUrl --output text') do set DEBUG_URL=%%a

echo.
echo ========================================
echo Debug URL: %DEBUG_URL%
echo ========================================
echo.
echo Temporarily set this as webhook (from home/phone):
echo.
echo https://api.telegram.org/bot9139199012:AAGPBR2ph21K5E7mo6dhnPuHsqLOkMWT--A/setWebhook?url=%DEBUG_URL%
echo.
echo Then send /jobs in Telegram
echo Then check logs here:
echo   aws logs tail /aws/lambda/jobbot-debug --follow --region ap-southeast-2
echo.
pause

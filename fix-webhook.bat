@echo off
echo ========================================
echo   Fix /jobs Command
echo ========================================
echo.

set AWS_REGION=ap-southeast-2

echo [1/2] Packaging updated code...
cd package
powershell -Command "Compress-Archive -Path * -DestinationPath ..\lambda-updated.zip -Force"
cd ..
powershell -Command "Compress-Archive -Update -Path handler.py,bot.py -DestinationPath lambda-updated.zip"
echo   Done!
echo.

echo [2/2] Updating Lambda...
aws lambda update-function-code ^
    --function-name jobbot ^
    --zip-file fileb://lambda-updated.zip ^
    --region %AWS_REGION%

if errorlevel 1 (
    echo   ERROR: Update failed
    pause
    exit /b 1
)

echo   Done!
echo.

echo Waiting for deployment...
timeout /t 10 /nobreak

echo.
echo ========================================
echo   Fix Complete!
echo ========================================
echo.
echo Now test in Telegram: /jobs
echo.
pause

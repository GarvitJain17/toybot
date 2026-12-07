@echo off
echo ========================================
echo   JobBot Cleanup Script
echo ========================================
echo.

set AWS_REGION=ap-southeast-2

echo [1/4] Deleting test Lambda functions...
aws lambda delete-function --function-name jobbot-force-notify --region %AWS_REGION% 2>nul
if not errorlevel 1 (
    echo   Deleted jobbot-force-notify
)

aws lambda delete-function --function-name jobbot-test --region %AWS_REGION% 2>nul
if not errorlevel 1 (
    echo   Deleted jobbot-test
)
echo   Done!
echo.

echo [2/4] Removing duplicate EventBridge rule...
aws events remove-targets --rule jobbot-scrape --ids 1 --region %AWS_REGION% 2>nul
aws events delete-rule --name jobbot-scrape --region %AWS_REGION% 2>nul
if not errorlevel 1 (
    echo   Deleted jobbot-scrape
)
echo   Done!
echo.

echo [3/4] Cleaning up local files...
del force-notify.zip 2>nul
del force-notify-handler.py 2>nul
del force-result.json 2>nul
del test-lambda.zip 2>nul
del test-notify.py 2>nul
del test-response.json 2>nul
del output.json 2>nul
del output2.json 2>nul
del output3.json 2>nul
del output-now.json 2>nul
del output-latest.json 2>nul
del output-check.json 2>nul
del now.json 2>nul
del test-output.json 2>nul
del error.txt 2>nul
del env-vars.json 2>nul
del lambda-env.json 2>nul
del trust.json 2>nul
del dynamodb-table.json 2>nul
del deploy-force-notify.bat 2>nul
del fix-dependencies.bat 2>nul
del fix-minimal.bat 2>nul
del upload-via-s3.bat 2>nul
del fix-api-gateway.bat 2>nul
del enable-webhook.bat 2>nul
del deploy-clean.bat 2>nul
del deploy-sydney.bat 2>nul
del deploy-azure-simple.bat 2>nul
del deploy-azure.bat 2>nul
del deploy-simple.bat 2>nul
rmdir /s /q test-extract 2>nul
echo   Done!
echo.

echo [4/4] Keeping essential files...
echo   bot.py
echo   handler.py
echo   lambda.zip
echo   package/
echo   test_sources.py
echo   test_telegram.py
echo   README.md
echo   QUICKSTART.md
echo   COMPANIES.md
echo.

echo ========================================
echo   Cleanup Complete!
echo ========================================
echo.
echo Active AWS Resources:
echo   Lambda: jobbot
echo   DynamoDB: jobbot
echo   EventBridge: jobbot-schedule
echo   Cost: $0/month (free tier)
echo.
echo Your bot is running cleanly!
echo.
pause

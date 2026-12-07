@echo off
REM JobBot Windows Deployment Script
REM Usage: deploy-windows.bat [local|aws]

setlocal enabledelayedexpansion

echo ========================================
echo   JobBot Windows Deployment
echo ========================================
echo.

REM Check if environment variables are set
if "%TG_TOKEN%"=="" (
    echo ERROR: TG_TOKEN not set
    echo.
    echo Please set it first:
    echo   set TG_TOKEN=your_telegram_bot_token
    echo   set TG_CHAT=your_telegram_chat_id
    echo   set GEMINI_KEY=your_gemini_api_key
    echo.
    pause
    exit /b 1
)

if "%TG_CHAT%"=="" (
    echo ERROR: TG_CHAT not set
    echo.
    echo Please set it first:
    echo   set TG_TOKEN=your_telegram_bot_token
    echo   set TG_CHAT=your_telegram_chat_id
    echo   set GEMINI_KEY=your_gemini_api_key
    echo.
    pause
    exit /b 1
)

set MODE=%1
if "%MODE%"=="" set MODE=local

echo Mode: %MODE%
echo Token: %TG_TOKEN:~0,10%...
echo Chat: %TG_CHAT%
echo.

REM ========== LOCAL MODE ==========
if "%MODE%"=="local" (
    echo [1/3] Installing dependencies...
    pip install boto3 requests >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
    echo     Done!
    echo.

    echo [2/3] Testing Telegram connection...
    python bot.py --test
    if errorlevel 1 (
        echo ERROR: Telegram test failed
        pause
        exit /b 1
    )
    echo.

    echo [3/3] Starting bot (press Ctrl+C to stop)...
    echo.
    python bot.py
    exit /b 0
)

REM ========== AWS MODE ==========
if "%MODE%"=="aws" (
    echo Checking AWS CLI...
    aws --version >nul 2>&1
    if errorlevel 1 (
        echo ERROR: AWS CLI not installed
        echo.
        echo Install from: https://aws.amazon.com/cli/
        pause
        exit /b 1
    )

    REM Get AWS account ID
    for /f "tokens=*" %%a in ('aws sts get-caller-identity --query Account --output text 2^>nul') do set AWS_ACCOUNT=%%a
    if "%AWS_ACCOUNT%"=="" (
        echo ERROR: AWS credentials not configured
        echo.
        echo Run: aws configure
        pause
        exit /b 1
    )

    REM Get region
    for /f "tokens=*" %%a in ('aws configure get region 2^>nul') do set AWS_REGION=%%a
    if "%AWS_REGION%"=="" set AWS_REGION=us-east-1

    echo AWS Account: %AWS_ACCOUNT%
    echo AWS Region: %AWS_REGION%
    echo.

    REM Generate webhook secret
    set WEBHOOK_SECRET=%RANDOM%%RANDOM%%RANDOM%%RANDOM%

    echo [1/6] Creating DynamoDB table...
    aws dynamodb create-table ^
        --table-name jobbot ^
        --attribute-definitions AttributeName=pk,AttributeType=S AttributeName=company,AttributeType=S AttributeName=posted,AttributeType=N AttributeName=gsi,AttributeType=S ^
        --key-schema AttributeName=pk,KeyType=HASH ^
        --billing-mode PAY_PER_REQUEST ^
        --global-secondary-indexes "[{\"IndexName\":\"company-posted\",\"KeySchema\":[{\"AttributeName\":\"company\",\"KeyType\":\"HASH\"},{\"AttributeName\":\"posted\",\"KeyType\":\"RANGE\"}],\"Projection\":{\"ProjectionType\":\"ALL\"}},{\"IndexName\":\"all-posted\",\"KeySchema\":[{\"AttributeName\":\"gsi\",\"KeyType\":\"HASH\"},{\"AttributeName\":\"posted\",\"KeyType\":\"RANGE\"}],\"Projection\":{\"ProjectionType\":\"ALL\"}}]" ^
        --region %AWS_REGION% >nul 2>&1
    
    if errorlevel 1 (
        echo     Table already exists or error occurred
    ) else (
        echo     Done!
        aws dynamodb update-time-to-live --table-name jobbot --time-to-live-specification "Enabled=true,AttributeName=ttl" --region %AWS_REGION% >nul 2>&1
    )
    echo.

    echo [2/6] Creating IAM role...
    echo {"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]} > trust-policy.json
    
    aws iam create-role ^
        --role-name jobbot-lambda-role ^
        --assume-role-policy-document file://trust-policy.json >nul 2>&1
    
    aws iam attach-role-policy ^
        --role-name jobbot-lambda-role ^
        --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole >nul 2>&1
    
    aws iam attach-role-policy ^
        --role-name jobbot-lambda-role ^
        --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess >nul 2>&1
    
    del trust-policy.json >nul 2>&1
    echo     Done!
    echo.

    echo [3/6] Packaging Lambda function...
    if exist package rmdir /s /q package >nul 2>&1
    if exist lambda.zip del lambda.zip >nul 2>&1
    
    mkdir package
    pip install --target .\package boto3 requests --quiet
    
    cd package
    powershell -Command "Compress-Archive -Path * -DestinationPath ..\lambda.zip -Force" >nul 2>&1
    cd ..
    powershell -Command "Compress-Archive -Update -Path handler.py,bot.py -DestinationPath lambda.zip" >nul 2>&1
    echo     Done!
    echo.

    echo [4/6] Creating Lambda function...
    timeout /t 10 /nobreak >nul
    
    REM Escape special characters in environment variables
    set "TG_TOKEN_CLEAN=%TG_TOKEN%"
    set "GEMINI_KEY_CLEAN=%GEMINI_KEY%"
    
    REM Create environment JSON file to avoid command line escaping issues
    echo {"TG_TOKEN":"%TG_TOKEN_CLEAN%","TG_CHAT":"%TG_CHAT%","GEMINI_KEY":"%GEMINI_KEY_CLEAN%","TABLE":"jobbot","WEBHOOK_SECRET":"%WEBHOOK_SECRET%"} > env-vars.json
    
    aws lambda create-function ^
        --function-name jobbot ^
        --runtime python3.11 ^
        --handler handler.handler ^
        --role arn:aws:iam::%AWS_ACCOUNT%:role/jobbot-lambda-role ^
        --zip-file fileb://lambda.zip ^
        --timeout 300 ^
        --memory-size 512 ^
        --environment file://env-vars.json ^
        --region %AWS_REGION% >nul 2>&1
    
    if errorlevel 1 (
        echo     Updating existing function...
        aws lambda update-function-code ^
            --function-name jobbot ^
            --zip-file fileb://lambda.zip ^
            --region %AWS_REGION% >nul 2>&1
        
        aws lambda update-function-configuration ^
            --function-name jobbot ^
            --environment file://env-vars.json ^
            --region %AWS_REGION% >nul 2>&1
    )
    
    del env-vars.json >nul 2>&1
    echo     Done!
    echo.

    echo [5/6] Creating EventBridge schedule...
    aws events put-rule ^
        --name jobbot-scrape ^
        --schedule-expression "rate(15 minutes)" ^
        --region %AWS_REGION% >nul 2>&1
    
    aws events put-targets ^
        --rule jobbot-scrape ^
        --targets "Id=1,Arn=arn:aws:lambda:%AWS_REGION%:%AWS_ACCOUNT%:function:jobbot" ^
        --region %AWS_REGION% >nul 2>&1
    
    aws lambda add-permission ^
        --function-name jobbot ^
        --statement-id jobbot-scrape ^
        --action lambda:InvokeFunction ^
        --principal events.amazonaws.com ^
        --source-arn arn:aws:events:%AWS_REGION%:%AWS_ACCOUNT%:rule/jobbot-scrape ^
        --region %AWS_REGION% >nul 2>&1
    
    echo     Done!
    echo.

    echo [6/6] Creating API Gateway...
    for /f "tokens=*" %%a in ('aws apigatewayv2 get-apis --query "Items[?Name=='jobbot-api'].ApiId" --output text --region %AWS_REGION% 2^>nul') do set API_ID=%%a
    
    if "%API_ID%"=="" (
        for /f "tokens=*" %%a in ('aws apigatewayv2 create-api --name jobbot-api --protocol-type HTTP --target arn:aws:lambda:%AWS_REGION%:%AWS_ACCOUNT%:function:jobbot --query ApiId --output text --region %AWS_REGION%') do set API_ID=%%a
    )
    
    aws lambda add-permission ^
        --function-name jobbot ^
        --statement-id apigateway-invoke ^
        --action lambda:InvokeFunction ^
        --principal apigateway.amazonaws.com ^
        --source-arn "arn:aws:execute-api:%AWS_REGION%:%AWS_ACCOUNT%:%API_ID%/*/*" ^
        --region %AWS_REGION% >nul 2>&1
    
    echo     Done!
    echo.

    set API_URL=https://%API_ID%.execute-api.%AWS_REGION%.amazonaws.com

    echo ========================================
    echo   DEPLOYMENT COMPLETE!
    echo ========================================
    echo.
    echo API Gateway URL: %API_URL%
    echo Webhook Secret: %WEBHOOK_SECRET%
    echo.
    echo FINAL STEP: Set Telegram webhook
    echo.
    echo Run this command:
    echo.
    echo curl -X POST "https://api.telegram.org/bot%TG_TOKEN%/setWebhook" -H "Content-Type: application/json" -d "{\"url\":\"%API_URL%\",\"secret_token\":\"%WEBHOOK_SECRET%\"}"
    echo.
    echo Or copy the command above and run it in your browser or Postman
    echo.
    echo ========================================
    echo.
    pause
    exit /b 0
)

echo ERROR: Invalid mode '%MODE%'
echo Usage: deploy-windows.bat [local^|aws]
pause
exit /b 1

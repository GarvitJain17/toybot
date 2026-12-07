@echo off
REM Simple setup script for JobBot on Windows

echo ========================================
echo   JobBot Setup Wizard
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not installed
    echo Please install Python 3.11 from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Step 1: Get Telegram Credentials
echo ========================================
echo.
echo 1. Open Telegram and message @BotFather
echo 2. Send: /newbot
echo 3. Follow prompts and save your TOKEN
echo.
echo 4. Message @userinfobot
echo 5. It will reply with your CHAT ID
echo.
echo Press any key when you have both...
pause >nul
echo.

set /p TG_TOKEN="Enter your Telegram Bot TOKEN: "
set /p TG_CHAT="Enter your Telegram Chat ID: "
echo.

echo Step 2: Get Gemini API Key (Optional - for AI scoring)
echo ========================================
echo.
echo Visit: https://aistudio.google.com/apikey
echo Create a free API key
echo.
echo Press ENTER to skip or paste your key:
set /p GEMINI_KEY="Gemini API Key (optional): "
echo.

echo Step 3: Save Configuration
echo ========================================
echo.
echo Creating .env file...

(
echo TG_TOKEN=%TG_TOKEN%
echo TG_CHAT=%TG_CHAT%
echo GEMINI_KEY=%GEMINI_KEY%
) > .env

echo Done!
echo.

echo Step 4: Choose Deployment Method
echo ========================================
echo.
echo [1] Local (Run on this PC, free but PC must be on^)
echo [2] AWS (Run in cloud 24/7, ^< $1/month^)
echo.
set /p CHOICE="Enter 1 or 2: "

if "%CHOICE%"=="1" (
    echo.
    echo Installing dependencies...
    pip install boto3 requests
    echo.
    echo Testing Telegram connection...
    python bot.py --test
    echo.
    echo ========================================
    echo   Setup Complete!
    echo ========================================
    echo.
    echo To start the bot, run:
    echo   python bot.py
    echo.
    echo Press Ctrl+C to stop it
    echo.
    pause
    exit /b 0
)

if "%CHOICE%"=="2" (
    echo.
    echo Checking AWS CLI...
    aws --version >nul 2>&1
    if errorlevel 1 (
        echo.
        echo AWS CLI not installed!
        echo.
        echo Install from: https://aws.amazon.com/cli/
        echo Then run: aws configure
        echo.
        echo After that, run: deploy-windows.bat aws
        pause
        exit /b 1
    )
    
    echo.
    echo AWS CLI found!
    echo.
    echo Starting deployment...
    call deploy-windows.bat aws
    exit /b 0
)

echo.
echo Invalid choice. Please run setup again.
pause

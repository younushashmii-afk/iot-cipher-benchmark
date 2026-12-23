@echo off
title IoT Cipher Benchmark - Stop Application
echo ============================================
echo   IoT Cipher Benchmark - Application Stopper
echo ============================================
echo.

set /p PI_IP="Enter Raspberry Pi IP address: "

if "%PI_IP%"=="" (
    echo ERROR: No IP address entered.
    pause
    exit /b 1
)

echo.
echo Connecting to Raspberry Pi at %PI_IP%...
echo.

echo [1/2] Sending stop signal...
ssh pi@%PI_IP% "pkill -f 'python3 app.py'" 2>nul
timeout /t 2 /nobreak >nul

echo [2/2] Verifying application stopped...
ssh pi@%PI_IP% "pgrep -f 'python3 app.py'" >nul 2>&1
if errorlevel 1 (
    echo.
    echo ============================================
    echo   APPLICATION STOPPED SUCCESSFULLY!
    echo ============================================
) else (
    echo App still running, force killing...
    ssh pi@%PI_IP% "pkill -9 -f 'python3 app.py'" 2>nul
    timeout /t 1 /nobreak >nul
    echo.
    echo ============================================
    echo   APPLICATION FORCE STOPPED!
    echo ============================================
)
echo.
pause

@echo off
title IoT Cipher Benchmark - Open Dashboard
echo ============================================
echo   IoT Cipher Benchmark - Open Dashboard
echo ============================================
echo.

set /p PI_IP="Enter Raspberry Pi IP address: "

if "%PI_IP%"=="" (
    echo ERROR: No IP address entered.
    pause
    exit /b 1
)

echo.
echo Opening http://%PI_IP%:5000 in your browser...
start http://%PI_IP%:5000

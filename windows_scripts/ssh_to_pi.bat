@echo off
title IoT Cipher Benchmark - SSH to Pi
echo ============================================
echo   IoT Cipher Benchmark - SSH Terminal
echo ============================================
echo.

set /p PI_IP="Enter Raspberry Pi IP address: "

if "%PI_IP%"=="" (
    echo ERROR: No IP address entered.
    pause
    exit /b 1
)

echo.
echo Connecting to pi@%PI_IP%...
echo Password: toor
echo.
ssh pi@%PI_IP%

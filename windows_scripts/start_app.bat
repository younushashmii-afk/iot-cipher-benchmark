@echo off
title IoT Cipher Benchmark - Start Application
echo ============================================
echo   IoT Cipher Benchmark - Application Starter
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

echo [1/3] Stopping any existing instance...
ssh pi@%PI_IP% "pkill -f 'python3 app.py'" 2>nul
timeout /t 2 /nobreak >nul

echo [2/3] Starting the application...
ssh pi@%PI_IP% "cd ~/crypto_app && nohup python3 app.py > /dev/null 2>&1 &"
timeout /t 3 /nobreak >nul

echo [3/3] Verifying application is running...
curl -s -o nul -w "%%{http_code}" http://%PI_IP%:5000/ > temp_status.txt 2>nul
set /p STATUS=<temp_status.txt
del temp_status.txt 2>nul

if "%STATUS%"=="200" (
    echo.
    echo ============================================
    echo   APPLICATION STARTED SUCCESSFULLY!
    echo   Open in browser: http://%PI_IP%:5000
    echo ============================================
    echo.
    echo Press any key to open in default browser...
    pause >nul
    start http://%PI_IP%:5000
) else (
    echo.
    echo WARNING: Could not verify app status.
    echo The app may still be starting up.
    echo Try opening http://%PI_IP%:5000 in your browser.
    echo.
    pause
)

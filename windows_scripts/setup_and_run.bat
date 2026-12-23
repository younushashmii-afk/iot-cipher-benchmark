@echo off
title IoT Cipher Benchmark - Full Setup
echo ============================================
echo   IoT Cipher Benchmark - First Time Setup
echo ============================================
echo.
echo This script will:
echo   1. Connect to your Raspberry Pi via SSH
echo   2. Install required Python packages
echo   3. Copy the application files
echo   4. Start the web application
echo.

set /p PI_IP="Enter Raspberry Pi IP address: "

if "%PI_IP%"=="" (
    echo ERROR: No IP address entered.
    pause
    exit /b 1
)

echo.
echo SSH credentials for Raspberry Pi:
echo   Username: pi
echo   Password: toor (enter when prompted)
echo.

echo [1/5] Testing SSH connection...
ssh pi@%PI_IP% "echo Connection successful" 2>nul
if errorlevel 1 (
    echo.
    echo ERROR: Cannot connect to %PI_IP%
    echo Make sure:
    echo   - The Raspberry Pi VM is running
    echo   - The IP address is correct
    echo   - SSH is enabled on the Pi
    echo.
    pause
    exit /b 1
)

echo.
echo [2/5] Creating application directory on Pi...
ssh pi@%PI_IP% "mkdir -p ~/crypto_app/templates"

echo.
echo [3/5] Copying application files to Pi...
scp iot_crypto_app\ciphers.py pi@%PI_IP%:~/crypto_app/
scp iot_crypto_app\app.py pi@%PI_IP%:~/crypto_app/
scp iot_crypto_app\templates\index.html pi@%PI_IP%:~/crypto_app/templates/

echo.
echo [4/5] Installing Python dependencies on Pi...
ssh pi@%PI_IP% "pip3 install flask psutil pycrypto 2>/dev/null || pip3 install --break-system-packages flask psutil pycrypto 2>/dev/null"

echo.
echo [5/5] Starting the application...
ssh pi@%PI_IP% "cd ~/crypto_app && nohup python3 app.py > /dev/null 2>&1 &"
timeout /t 4 /nobreak >nul

echo.
echo ============================================
echo   SETUP COMPLETE!
echo   Open in browser: http://%PI_IP%:5000
echo ============================================
echo.
echo Press any key to open in default browser...
pause >nul
start http://%PI_IP%:5000

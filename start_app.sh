#!/bin/bash
# Start IoT Cipher Benchmark App on Raspberry Pi
PI_HOST="192.168.26.132"
PI_USER="pi"
PI_PASS="toor"

echo "=== Starting IoT Cipher Benchmark on Raspberry Pi ==="
echo ""

# Kill any existing instance first
sshpass -p "$PI_PASS" ssh -o StrictHostKeyChecking=no "$PI_USER@$PI_HOST" \
  'pkill -f "python3.*app.py" 2>/dev/null; sleep 1'

# Start the app in background
sshpass -p "$PI_PASS" ssh -o StrictHostKeyChecking=no "$PI_USER@$PI_HOST" \
  'cd /home/pi/crypto_app && nohup python3 app.py > server.log 2>&1 &'

sleep 2

# Verify it started
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "http://$PI_HOST:5000/" 2>/dev/null)

if [ "$STATUS" = "200" ]; then
  echo "[OK] Application is running!"
  echo ""
  echo "  Open in browser:  http://$PI_HOST:5000"
  echo ""
  echo "  To stop run:      ./stop_app.sh"
else
  echo "[ERROR] Application failed to start."
  echo "Check logs:"
  sshpass -p "$PI_PASS" ssh -o StrictHostKeyChecking=no "$PI_USER@$PI_HOST" \
    'cat /home/pi/crypto_app/server.log'
fi

#!/bin/bash
# Stop IoT Cipher Benchmark App on Raspberry Pi
PI_HOST="192.168.26.132"
PI_USER="pi"
PI_PASS="toor"

echo "=== Stopping IoT Cipher Benchmark on Raspberry Pi ==="
echo ""

sshpass -p "$PI_PASS" ssh -o StrictHostKeyChecking=no "$PI_USER@$PI_HOST" \
  'pkill -f "python3.*app.py" 2>/dev/null'

sleep 1

# Verify it stopped
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "http://$PI_HOST:5000/" 2>/dev/null)

if [ "$STATUS" = "200" ]; then
  echo "[WARNING] Application is still running. Trying force kill..."
  sshpass -p "$PI_PASS" ssh -o StrictHostKeyChecking=no "$PI_USER@$PI_HOST" \
    'pkill -9 -f "python3.*app.py" 2>/dev/null'
  echo "[OK] Force killed."
else
  echo "[OK] Application stopped."
fi

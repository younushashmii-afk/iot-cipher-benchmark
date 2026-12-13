# Benchmarking Lightweight Ciphers on IoT Devices for Secure Sensor Data

Academic project benchmarking **RECTANGLE-80**, **LED-128**, and **AES-128** (baseline) in CTR mode on a Raspberry Pi, with a live web dashboard for demonstration.

## Ciphers Implemented

| Cipher | Block Size | Key Size | Rounds | Type |
|--------|-----------|----------|--------|------|
| RECTANGLE-80 | 64-bit | 80-bit | 25 | SPN bit-slice |
| LED-128 | 64-bit | 128-bit | 48 (12 steps) | Nibble-oriented SPN |
| AES-128 | 128-bit | 128-bit | 10 | SPN (baseline) |

All ciphers operate in **CTR (Counter) mode**, turning them into stream ciphers for arbitrary-length data.

## Features

- **Test-vector validation** for all three ciphers
- **Live benchmarking** — execution time, throughput, peak RAM, code size, energy estimate
- **Sensor-to-receiver demo** — simulated temperature/humidity sensor with encrypted SSE streaming
- **File encryption/decryption** — upload images, text, DOCX, PDF; download encrypted `.enc` files
- **Security analysis** — known attacks table, security margins, recommendation guide
- **Interactive charts** — Chart.js bar charts, radar chart, live sensor graphs

## Project Structure

```
├── iot_crypto_app/
│   ├── ciphers.py          # RECTANGLE, LED, AES implementations + CTR mode
│   ├── app.py              # Flask web server (benchmarks, sensor demo, file enc/dec)
│   ├── templates/
│   │   └── index.html      # Web dashboard (Bootstrap 4 + Chart.js)
│   └── USAGE.txt           # Usage documentation
├── start_app.sh            # Start the app on Raspberry Pi via SSH
├── stop_app.sh             # Stop the app on Raspberry Pi via SSH
├── IoT_Cipher_Benchmark_Report.docx      # Detailed assignment report
├── IoT_Cipher_Benchmark_Presentation.pptx # Class presentation
├── Salsa20_AES128_Lab_Solutions.ipynb     # Salsa20 vs AES-128 lab notebook
├── benchmark.py            # Standalone benchmark script
├── compact_crypto.py       # Reference cipher implementations
├── sensor_demo.py          # Standalone sensor demo script
└── test_vectors.py         # Standalone test vector validation
```

## Quick Start

### On Raspberry Pi (target device)

```bash
# SSH into the Pi
ssh pi@192.168.26.132

# Navigate to the app
cd ~/crypto_app

# Install dependencies
pip3 install flask psutil pycrypto

# Run the application
python3 app.py
```

Access the dashboard at `http://192.168.26.132:5000` from your browser.

### From Kali Linux (remote management)

```bash
# Start the app
./start_app.sh

# Stop the app
./stop_app.sh
```

## Target Device

- **Raspberry Pi** (Debian 4.19, ARM, 4GB RAM)
- Python 3.7.3
- Flask 1.0.2

## Deliverables

1. Cipher implementations with test-vector validation
2. Benchmarking results with tables and charts
3. Sensor-to-receiver encrypted demo
4. Security and performance analysis
5. Final report and recommendation guide

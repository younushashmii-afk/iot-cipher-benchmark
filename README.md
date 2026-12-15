# Benchmarking Lightweight Ciphers on IoT Devices for Secure Sensor Data

Academic project benchmarking **RECTANGLE-80**, **LED-128**, and **AES-128** (baseline) in CTR mode on a Raspberry Pi, with a live web dashboard for demonstration and analysis.

---

## Project Architecture

![Project Architecture](docs/images/architecture.png)

The system runs on a **Raspberry Pi VM** (192.168.26.132) accessible from a **Kali Linux host**. The Flask web server serves a responsive dashboard that provides encryption/decryption, benchmarking, sensor simulation, and security analysis — all in the browser.

---

## Ciphers Implemented

| Cipher | Block Size | Key Size | Rounds | Type | Security Margin |
|--------|-----------|----------|--------|------|----------------|
| RECTANGLE-80 | 64-bit | 80-bit | 25 | SPN bit-slice | 44% |
| LED-128 | 64-bit | 128-bit | 48 (12 steps) | Nibble-oriented SPN | 67% |
| AES-128 | 128-bit | 128-bit | 10 | SPN (NIST standard) | 60% |

All ciphers operate in **CTR (Counter) mode**, turning them into stream ciphers for arbitrary-length data encryption.

### CTR Mode Operation

![CTR Mode](docs/images/ctr_mode.png)

In CTR mode, the block cipher encrypts `Nonce || Counter` to produce a keystream block. The plaintext is XORed with this keystream. The same operation is used for both encryption and decryption, and any block can be decrypted independently (random access).

### RECTANGLE-80 Structure

![RECTANGLE Structure](docs/images/rectangle_structure.png)

RECTANGLE is a lightweight block cipher designed for constrained devices. It uses a bit-slice approach with a 4-bit S-box applied column-wise (SubColumn), followed by row rotations (ShiftRow). The key schedule rotates the 80-bit key left by 8 bits, applies the S-box to the top nibble, and XORs the round counter.

### LED-128 Structure

![LED Structure](docs/images/led_structure.png)

LED (Lightweight Encryption Device) uses a nibble-oriented SPN structure with no key schedule — the 128-bit key is XORed directly every 4 rounds. Each round applies the PRESENT S-box (SubCells), row-wise nibble rotations (ShiftRows), and an MDS matrix multiplication over GF(2^4) for diffusion (MixColumnsSerial).

---

## Raspberry Pi Deployment

![Deployment Architecture](docs/images/deployment.png)

### Target Device Specifications

| Property | Value |
|----------|-------|
| Device | Raspberry Pi (VM) |
| OS | Debian 4.19 (ARM) |
| RAM | 4 GB |
| CPU | 2 cores |
| Python | 3.7.3 |
| IP Address | 192.168.26.132 |
| SSH Port | 22 |
| App Port | 5000 |

### Installation on Raspberry Pi

```bash
# 1. SSH into the Raspberry Pi
ssh pi@192.168.26.132
# password: toor

# 2. Create the application directory
mkdir -p ~/crypto_app/templates

# 3. Copy application files (from Kali host)
scp iot_crypto_app/ciphers.py pi@192.168.26.132:~/crypto_app/
scp iot_crypto_app/app.py pi@192.168.26.132:~/crypto_app/
scp iot_crypto_app/templates/index.html pi@192.168.26.132:~/crypto_app/templates/

# 4. Install dependencies on the Pi
ssh pi@192.168.26.132 "pip3 install flask psutil pycrypto"

# 5. Run the application
ssh pi@192.168.26.132 "cd ~/crypto_app && python3 app.py"
```

### Remote Management Scripts

**Start the application:**
```bash
./start_app.sh
```
This script SSHs into the Pi, kills any existing instance, starts the Flask app in the background, and verifies it responds with HTTP 200.

**Stop the application:**
```bash
./stop_app.sh
```
This script sends a kill signal via SSH, verifies the port is no longer listening, and force-kills as a fallback if needed.

---

## Web Application Dashboard

![Web Application Structure](docs/images/webapp_structure.png)

Access the dashboard at **http://192.168.26.132:5000** from your browser.

### Tab 1: Encrypt / Decrypt

- **Text encryption** with real-time metrics (time, throughput, blocks processed)
- **Compare All** button for side-by-side cipher comparison
- **File encryption**: Upload any file (image, text, DOCX, PDF) → encrypt → download `.enc` file
- **File decryption**: Upload `.enc` file → auto-detects cipher and nonce → download original file

### File Encryption Flow

![File Encryption Flow](docs/images/file_encryption_flow.png)

The `.enc` file format is self-contained with an `IOTC` magic header containing the cipher name, nonce, and original filename — so decryption is fully automatic.

### Tab 2: Benchmarks

- Configure number of rounds and message size
- Results table with all metrics explained below
- Five interactive charts: time comparison, throughput, RAM usage, energy consumption, radar overview

### Benchmark Results

![Benchmark Charts](docs/images/benchmark_charts.png)

### Benchmark Metrics Explained

| Metric | Unit | What It Measures | How It's Calculated |
|--------|------|-----------------|---------------------|
| **Time (us/block)** | Microseconds | Time to encrypt one cipher block | `total_elapsed × 1,000,000 / total_blocks` — lower is faster |
| **Throughput (kbps)** | Kilobits/sec | Data encrypted per second | `(msg_size × rounds × 8) / elapsed / 1000` — higher is better |
| **Blocks/sec** | Count | Cipher blocks processed per second | `total_blocks / elapsed` — higher is better |
| **Peak RAM (KB)** | Kilobytes | Maximum memory used during encryption | Measured with Python `tracemalloc` — lower suits constrained devices |
| **Code Size (bytes)** | Bytes | Cipher implementation file size | `os.path.getsize('ciphers.py')` — proxy for flash/ROM usage on MCUs |
| **Energy (mJ)** | Millijoules | Estimated energy consumed | `elapsed × power_mw / 1000` at assumed 250 mW — estimate, not hardware measurement |

**Why these metrics matter for IoT:**
- **Time/Throughput** — Real-time sensor nodes need fast encryption to avoid delays
- **Peak RAM** — IoT devices (Arduino, ESP32) have as little as 2–32 KB of RAM
- **Code Size** — Flash memory on microcontrollers is typically 32–256 KB
- **Energy** — Battery-powered sensors must minimise energy per encrypted packet to extend battery life

### Tab 3: Sensor Demo

![Sensor Pipeline](docs/images/sensor_pipeline.png)

- **Live SSE streaming** of simulated temperature and humidity readings
- Animated pipeline visualization: Sensor → Encrypt → Transmit → Decrypt → Display
- Real-time charts for temperature data and encrypt/decrypt timing
- Scrollable packet log showing each encrypted/decrypted reading
- Integrity verification: each decrypted reading is checked against the original

### Tab 4: Security Analysis

- **Cipher specifications table** with block size, key size, rounds, structure details
- **Known attacks table**: differential, linear, related-key, algebraic, side-channel — per cipher
- **Security margins**: RECTANGLE 44%, LED 67%, AES 60%
- **Recommendation guide** with use-case specific advice
- **Decision matrix** with star ratings: speed, memory, security, standardisation, SCA resistance, IoT suitability

---

## Running Application Screenshots

Screenshots captured from the live application running on Raspberry Pi with real benchmark data.

### Dashboard — Encrypt/Decrypt Tab

![Dashboard](docs/screenshots/01_dashboard.png)

The main dashboard showing text encryption/decryption, file upload encryption, and test vector validation with all three ciphers passing.

### Test Vector Validation

![Test Vectors](docs/screenshots/02_test_vectors.png)

All three cipher implementations validated against known test vectors. RECTANGLE-80 produces `96abe609ec1f32f0`, LED-64/128 produces `e7d09dfc73906eb7`, and AES-128 produces `fde4fbae4a09e020eff722969f83832b`.

### Benchmark Results Table

![Benchmark Table](docs/screenshots/03_benchmark_table.png)

Benchmark results from 100 rounds of encrypting 64-byte messages on the Raspberry Pi, showing time per block, throughput, blocks/sec, peak RAM, and energy estimate for each cipher.

### Benchmark Comparison Charts

![Benchmark Charts](docs/screenshots/04_benchmark_charts.png)

Side-by-side bar charts comparing encryption time (us/block), throughput (kbps), and peak RAM (KB). AES-128 is fastest due to its C library backend. RECTANGLE-80 is significantly faster than LED-128 in pure Python.

### Cipher Comparison Radar

![Radar Chart](docs/screenshots/05_radar_chart.png)

Multi-dimensional radar chart comparing all three ciphers across speed, throughput, low RAM usage, low energy consumption, and security level. Each cipher has distinct strengths.

### Compare All — Side-by-Side Encryption

![Compare All](docs/screenshots/06_compare_all.png)

Encrypting the same IoT sensor reading with all three ciphers simultaneously. Shows each cipher's ciphertext output, encryption time, and block count. LED-128 is the slowest (222ms) while AES-128 is fastest (99us).

### Security Analysis

![Security Analysis](docs/screenshots/07_security_analysis.png)

Known attacks table showing best-known attack rounds for each cipher type (differential, linear, related-key, algebraic, side-channel) with security margins: RECTANGLE 44%, LED 67%, AES 60%.

### Sensor Demo — Live Encrypted Stream

![Sensor Demo](docs/screenshots/08_sensor_demo.png)

Live encrypted temperature sensor stream using RECTANGLE-80. Shows real-time temperature readings and per-packet encrypt/decrypt timing.

---

## Project Structure

```
iot-cipher-benchmark/
├── iot_crypto_app/
│   ├── ciphers.py              # RECTANGLE, LED, AES implementations + CTR mode
│   ├── app.py                  # Flask web server (all API endpoints)
│   ├── templates/
│   │   └── index.html          # Web dashboard (Bootstrap 4 + Chart.js)
│   └── USAGE.txt               # Detailed usage documentation
├── docs/
│   └── images/                 # Architecture and flow diagrams
│       ├── architecture.png    # Overall project architecture
│       ├── ctr_mode.png        # CTR mode operation diagram
│       ├── rectangle_structure.png  # RECTANGLE cipher internals
│       ├── led_structure.png   # LED cipher internals
│       ├── sensor_pipeline.png # Sensor-to-receiver flow
│       ├── file_encryption_flow.png # File enc/dec flow
│       ├── webapp_structure.png     # Dashboard tab structure
│       ├── deployment.png      # Pi deployment architecture
│       └── benchmark_charts.png     # Benchmark result charts
├── start_app.sh                # Launch app on Pi via SSH
├── stop_app.sh                 # Stop app on Pi via SSH
├── benchmark.py                # Standalone benchmark script
├── compact_crypto.py           # Reference cipher implementations
├── sensor_demo.py              # Standalone sensor demo
├── test_vectors.py             # Test vector validation
└── results/
    ├── benchmark.csv           # Benchmark data
    ├── benchmark.png           # Benchmark chart
    └── report.md               # Benchmark report
```

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard web interface |
| `/api/ciphers` | GET | List available ciphers |
| `/api/test-vectors` | GET | Run test vector validation |
| `/api/encrypt` | POST | Encrypt text data |
| `/api/decrypt` | POST | Decrypt text data |
| `/api/benchmark` | POST | Run benchmarks |
| `/api/compare` | POST | Compare all ciphers |
| `/api/encrypt-file` | POST | Encrypt uploaded file |
| `/api/decrypt-file` | POST | Decrypt .enc file |
| `/api/sensor/stream` | GET | SSE sensor data stream |
| `/api/device-info` | GET | Raspberry Pi specs |

---

## Quick Start

### Option 1: Remote (from Kali)
```bash
./start_app.sh                           # Start on Pi
# Open http://192.168.26.132:5000 in browser
./stop_app.sh                            # Stop when done
```

### Option 2: Directly on Pi
```bash
ssh pi@192.168.26.132
cd ~/crypto_app
python3 app.py                           # Runs on port 5000
```

### Option 3: Standalone scripts
```bash
python3 test_vectors.py                  # Validate all ciphers
python3 benchmark.py --rounds 200        # Run benchmarks
python3 sensor_demo.py --once            # Single sensor reading
```

---

## Technologies Used

| Component | Technology |
|-----------|-----------|
| Backend | Python 3.7, Flask 1.0.2 |
| Frontend | Bootstrap 4, Chart.js 3.9, jQuery 3.5 |
| Crypto (AES) | PyCrypto / cryptography library |
| Streaming | Server-Sent Events (SSE) |
| Profiling | tracemalloc, time.perf_counter |
| Deployment | SSH, sshpass |

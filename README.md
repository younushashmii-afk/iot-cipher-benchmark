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

## Detailed Cipher Comparison: S-box, MixColumns & Practical Implementations

### S-box Operation Comparison

| Aspect | RECTANGLE-80 | LED-128 | AES-128 |
|--------|-------------|---------|---------|
| **S-box size** | 4-bit → 4-bit (16 entries) | 4-bit → 4-bit (16 entries) | 8-bit → 8-bit (256 entries) |
| **Application** | Column-wise (SubColumn) | Nibble-wise (SubCells) | Byte-wise (SubBytes) |
| **Origin** | Custom bit-slice optimised | PRESENT cipher S-box | GF(2^8) inverse + affine |
| **Lookup table size** | 16 bytes | 16 bytes | 256 bytes |

**RECTANGLE S-box** operates column-wise: the 64-bit state is 4 rows × 16 bits. For each of the 16 column positions, one bit is extracted from each row (4 bits), passed through the S-box, and the 4 output bits are written back. This "bit-slice" approach enables 16 parallel S-box evaluations in hardware using simple bitwise operations.

**LED S-box** operates nibble-wise: the 64-bit state is split into 16 × 4-bit nibbles, and the PRESENT S-box is applied independently to each nibble. This is simpler than RECTANGLE's column extraction but still requires only a 16-entry lookup table.

**AES S-box** operates byte-wise: each of the 16 bytes in the 128-bit state is substituted using a 256-entry table derived from the multiplicative inverse in GF(2^8) followed by an affine transformation. This provides the strongest non-linearity but requires 16× more storage.

### MixColumns Comparison

| Aspect | RECTANGLE-80 | LED-128 | AES-128 |
|--------|-------------|---------|---------|
| **Has MixColumns?** | **NO** | **YES** | **YES** |
| **Diffusion method** | ShiftRow (bit rotations only) | MDS matrix over GF(2^4) | MDS matrix over GF(2^8) |
| **Operates on** | 16-bit rows | 4-bit nibbles | 8-bit bytes |
| **Galois Field** | N/A | GF(2^4) with x⁴+x+1 | GF(2^8) with x⁸+x⁴+x³+x+1 |
| **Branch number** | N/A | 5 (maximum) | 5 (maximum) |
| **Hardware cost** | Zero (wire rotations) | Low (4-bit multipliers) | Medium (8-bit multipliers) |

**RECTANGLE** deliberately omits MixColumns. Diffusion is achieved solely through **ShiftRow** — rotating each of the 4 rows by different amounts (0, 1, 12, 13 bits). In hardware, bit rotations cost zero gates (just wiring), making RECTANGLE extremely small in silicon. This is compensated by using 25 rounds instead of the typical 10–12.

**LED** uses **MixColumnsSerial** — multiplying each column of 4 nibbles by an MDS (Maximum Distance Separable) matrix over GF(2^4):
```
| 4  1  2  2 |
| 8  6  5  6 |
| B  E  A  9 |
| 2  2  F  B |
```
The larger coefficients (up to 0xF) compensate for the smaller field, ensuring maximum diffusion. The irreducible polynomial is x⁴+x+1 (binary: 0011 = decimal 3).

**AES** uses **MixColumns** — multiplying each column of 4 bytes by an MDS matrix over GF(2^8):
```
| 2  3  1  1 |
| 1  2  3  1 |
| 1  1  2  3 |
| 3  1  1  2 |
```
Both LED and AES achieve the maximum branch number of 5, meaning changing 1 input element guarantees at least 5 elements change in the output. LED works on 4-bit nibbles while AES works on 8-bit bytes, trading field size for implementation cost.

### Practical Implementations & Use Cases

| Application Domain | RECTANGLE-80 | LED-128 | AES-128 |
|-------------------|-------------|---------|---------|
| **RFID tags** | Yes (< 2000 GE) | Yes | No (too large) |
| **Wireless sensor networks** | ZigBee, 6LoWPAN | Low-data-rate nodes | Gateway devices |
| **Smart cards** | — | Transit, payment, EMV | EMV (with HW accel) |
| **Electronic passports** | — | Identity chips | With HW support |
| **Medical implants** | — | Pacemakers, insulin pumps | — |
| **Wearables** | Fitness trackers | — | Smartwatches (HW accel) |
| **Automotive** | TPMS sensors | — | ECU communication |
| **WiFi / TLS** | — | — | WPA2/WPA3, HTTPS |
| **Cloud / server** | — | — | Storage at rest, AWS/Azure |
| **IoT gateways** | — | — | Raspberry Pi, ESP32 |

**RECTANGLE** targets ultra-constrained devices: its bit-slice design needs only ~1600 gate equivalents, making it one of the smallest block ciphers. Ideal for RFID tags, tire pressure sensors, and wireless sensor motes where gate count and power are the primary constraints.

**LED** targets high-security embedded applications: no key schedule saves RAM, and its 67% security margin is the highest of the three. The PRESENT S-box is well-studied for side-channel resistance, making LED suitable for smart cards, electronic passports, and medical implants where security must not be compromised.

**AES-128** is the NIST standard deployed everywhere hardware acceleration exists. Modern CPUs (Intel AES-NI), microcontrollers (ESP32, STM32), and smartphones have dedicated AES instructions. It dominates WiFi, TLS, cloud encryption, and any device with >32 KB RAM and hardware support.

**In this project**, all three are implemented in Python and deployed on a Raspberry Pi, demonstrating a real IoT sensor encryption scenario with live benchmarking.

---

## Decision Matrix (Based on Actual Benchmark Data)

Ratings derived from live benchmarks on the Raspberry Pi (64B message × 100 rounds).

| Criterion | RECTANGLE-80 | LED-128 | AES-128 |
|-----------|:---:|:---:|:---:|
| **Speed (Software)** | ★★★☆☆ | ★☆☆☆☆ | ★★★★★ |
| **Speed (Hardware)** | ★★★★★ | ★★★☆☆ | ★★★★★ |
| **Memory / Code Size** | ★★★★★ | ★★★☆☆ | ★★★★☆ |
| **Security Level** | ★★★☆☆ | ★★★★☆ | ★★★★★ |
| **Security Margin** | ★★☆☆☆ (44%) | ★★★★☆ (67%) | ★★★☆☆ (60%) |
| **Standardisation** | ★★☆☆☆ | ★★★☆☆ | ★★★★★ |
| **SCA Resistance** | ★★★★☆ | ★★★★★ | ★★★☆☆ |
| **Energy Efficiency** | ★★★★☆ | ★★☆☆☆ | ★★★★★ |
| **IoT Suitability** | ★★★★★ | ★★★★☆ | ★★★☆☆ |

### Justifications

- **Speed (Software):** AES is fastest at 31 us/block due to its C library backend (PyCrypto). RECTANGLE takes 7,422 us/block in pure Python. LED is slowest at 53,470 us/block — 7× slower than RECTANGLE due to 48 rounds with MDS matrix multiplication per round.

- **Speed (Hardware):** RECTANGLE's bit-slice design maps directly to hardware — row rotations cost zero gates (just wiring), making it one of the fastest lightweight ciphers in FPGA/ASIC. AES benefits from dedicated AES-NI instructions on modern CPUs. LED's MDS matrix requires 4-bit multipliers, making it costlier in hardware.

- **Memory / Code Size:** RECTANGLE uses only 461 bytes of RAM and needs ~1,600 gate equivalents — the smallest footprint. AES uses 439 bytes of RAM but requires a 256-entry S-box lookup table (more ROM/flash). LED uses the most RAM at 759 bytes due to MDS computation state and 16-nibble arrays.

- **Security Level:** AES provides the strongest security with a 128-bit key and 128-bit block (NIST standard, extensively cryptanalysed). LED offers 128-bit key security but is limited by its 64-bit block. RECTANGLE has only an 80-bit key — the weakest key security of the three (~2^80 brute force).

- **Security Margin:** LED has the highest margin at 67% — the best known attack breaks only 16 of 48 rounds. AES has a 60% margin (best attack reaches 7 of 10 rounds). RECTANGLE has the lowest at 44% (best attack reaches 14 of 25 rounds).

- **Standardisation:** AES is the NIST/ISO global standard, mandatory for government and widely adopted in industry. LED is published, peer-reviewed, and used in academic/research contexts. RECTANGLE is an academic cipher with no formal standardisation body endorsement.

- **SCA Resistance:** LED uses the PRESENT S-box, specifically designed for side-channel resistance — constant-time operations with minimal data-dependent leakage. RECTANGLE's bit-slice architecture naturally resists timing-based side-channel attacks. AES requires expensive masking countermeasures to protect against power analysis and timing attacks.

- **Energy Efficiency:** AES consumes only 0.0016 mJ per benchmark run (C library optimisation). RECTANGLE uses 0.74 mJ — efficient for a pure Python cipher. LED consumes 5.35 mJ — 3,300× more than AES and 7× more than RECTANGLE, making it the least energy-efficient.

- **IoT Suitability:** RECTANGLE was purpose-designed for IoT — ultra-small gate count, low energy, bit-slice parallelism. LED excels in high-security IoT applications (smart cards, medical implants) where security margin matters more than speed. AES requires hardware acceleration (AES-NI, ESP32 crypto module) to be practical on constrained IoT devices.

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
├── windows_scripts/            # Windows batch files for friends/portability
│   ├── setup_and_run.bat       # First-time setup: copy files, install deps, start
│   ├── start_app.bat           # Start the application on Pi
│   ├── stop_app.bat            # Stop the application on Pi
│   ├── open_dashboard.bat      # Open dashboard in browser
│   ├── ssh_to_pi.bat           # Open SSH terminal to Pi
│   └── README.txt              # Windows usage instructions
├── start_app.sh                # Launch app on Pi via SSH (Linux/Kali)
├── stop_app.sh                 # Stop app on Pi via SSH (Linux/Kali)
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

### Option 3: Windows (for exported VM)

If you imported the Raspberry Pi VM on a Windows host:
```
1. Double-click windows_scripts\setup_and_run.bat   (first time only)
2. Enter the Pi's IP address when prompted
3. The script copies files, installs dependencies, and opens the dashboard
4. Use start_app.bat / stop_app.bat for subsequent runs
```
Requires OpenSSH Client (built into Windows 10/11: Settings > Apps > Optional Features).

### Option 4: Standalone scripts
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

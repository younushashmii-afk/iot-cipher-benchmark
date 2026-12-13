#!/usr/bin/env python3
"""
IoT Lightweight Cipher Benchmarking Web Application
====================================================
Flask server providing encrypt/decrypt, live benchmarking,
sensor-to-receiver demo, and security analysis.
"""
import base64
import json
import math
import os
import random
import time
import tracemalloc
import threading

from flask import Flask, render_template, request, jsonify, Response

from ciphers import CIPHERS, DEFAULT_KEYS, ctr_crypt, validate_all, Rectangle80, LED128, AES128

app = Flask(__name__)

# ─── Helpers ──────────────────────────────────────────────────────────

def _get_cipher(name, key_hex=None):
    cls = CIPHERS.get(name)
    if cls is None:
        raise ValueError("Unknown cipher: %s" % name)
    if key_hex:
        key = bytes.fromhex(key_hex)
    else:
        key = DEFAULT_KEYS[name]
    return cls(key), key


def _nonce_for(cipher):
    return os.urandom(cipher.block_size // 2)


def _measure(fn):
    tracemalloc.start()
    t0 = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, elapsed, peak


def _pack_encrypted(cipher_name, nonce, original_filename, encrypted_data):
    cn = cipher_name.encode('utf-8')
    fn = original_filename.encode('utf-8')
    header = b'IOTC\x01'
    header += bytes([len(cn)]) + cn
    header += bytes([len(nonce)]) + nonce
    header += len(fn).to_bytes(2, 'big') + fn
    return header + encrypted_data


def _unpack_encrypted(data):
    if len(data) < 6 or data[:4] != b'IOTC':
        raise ValueError("Invalid encrypted file format")
    pos = 5
    cn_len = data[pos]; pos += 1
    cipher_name = data[pos:pos + cn_len].decode('utf-8'); pos += cn_len
    n_len = data[pos]; pos += 1
    nonce = data[pos:pos + n_len]; pos += n_len
    fn_len = int.from_bytes(data[pos:pos + 2], 'big'); pos += 2
    original_filename = data[pos:pos + fn_len].decode('utf-8'); pos += fn_len
    return cipher_name, nonce, original_filename, data[pos:]


# ─── Routes ───────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/ciphers')
def list_ciphers():
    info = []
    for name, cls in CIPHERS.items():
        info.append({
            "name": name,
            "block_size": cls.block_size,
            "key_size": cls.key_size,
            "rounds": cls.rounds_count,
            "structure": cls.structure,
            "default_key_hex": DEFAULT_KEYS[name].hex(),
        })
    return jsonify(info)


@app.route('/api/test-vectors')
def test_vectors():
    return jsonify(validate_all())


@app.route('/api/encrypt', methods=['POST'])
def encrypt():
    d = request.get_json(force=True)
    name = d.get('cipher', 'RECTANGLE-80')
    plaintext = d.get('plaintext', '')
    key_hex = d.get('key_hex')

    cipher, key = _get_cipher(name, key_hex)
    nonce = _nonce_for(cipher)
    plain_bytes = plaintext.encode('utf-8')

    def do():
        return ctr_crypt(cipher, plain_bytes, nonce)

    ct, elapsed, peak = _measure(do)
    blocks = math.ceil(len(plain_bytes) / cipher.block_size) or 1

    return jsonify({
        "cipher": name,
        "plaintext": plaintext,
        "plaintext_hex": plain_bytes.hex(),
        "ciphertext_hex": ct.hex(),
        "nonce_hex": nonce.hex(),
        "key_hex": key.hex(),
        "blocks": blocks,
        "time_us": round(elapsed * 1e6, 2),
        "time_per_block_us": round(elapsed * 1e6 / blocks, 2),
        "peak_ram_bytes": peak,
    })


@app.route('/api/decrypt', methods=['POST'])
def decrypt():
    d = request.get_json(force=True)
    name = d.get('cipher', 'RECTANGLE-80')
    ct_hex = d.get('ciphertext_hex', '')
    nonce_hex = d.get('nonce_hex', '')
    key_hex = d.get('key_hex')

    cipher, key = _get_cipher(name, key_hex)
    ct = bytes.fromhex(ct_hex)
    nonce = bytes.fromhex(nonce_hex)

    def do():
        return ctr_crypt(cipher, ct, nonce)

    pt, elapsed, peak = _measure(do)
    blocks = math.ceil(len(ct) / cipher.block_size) or 1

    try:
        plaintext = pt.decode('utf-8')
    except UnicodeDecodeError:
        plaintext = pt.hex()

    return jsonify({
        "cipher": name,
        "plaintext": plaintext,
        "plaintext_hex": pt.hex(),
        "ciphertext_hex": ct_hex,
        "nonce_hex": nonce_hex,
        "key_hex": key.hex(),
        "blocks": blocks,
        "time_us": round(elapsed * 1e6, 2),
        "time_per_block_us": round(elapsed * 1e6 / blocks, 2),
        "peak_ram_bytes": peak,
    })


@app.route('/api/benchmark', methods=['POST'])
def benchmark():
    d = request.get_json(force=True) if request.is_json else {}
    msg_size = d.get('message_size', 64)
    rounds = d.get('rounds', 100)
    power_mw = d.get('power_mw', 250.0)

    msg = bytes((i * 17) & 0xFF for i in range(msg_size))
    results = []

    for name, cls in CIPHERS.items():
        key = DEFAULT_KEYS[name]
        cipher = cls(key)
        nonce = b'\x00' * (cipher.block_size // 2)
        blocks_per_msg = math.ceil(msg_size / cipher.block_size)

        for _ in range(5):
            ctr_crypt(cipher, msg, nonce)

        tracemalloc.start()
        t0 = time.perf_counter()
        for _ in range(rounds):
            ctr_crypt(cipher, msg, nonce)
        elapsed = time.perf_counter() - t0
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        total_blocks = blocks_per_msg * rounds
        us_per_msg = elapsed * 1e6 / rounds
        us_per_block = elapsed * 1e6 / total_blocks
        throughput_bps = (msg_size * rounds * 8) / elapsed
        energy_mj = elapsed * power_mw / 1000.0
        code_size = os.path.getsize(os.path.join(os.path.dirname(__file__), 'ciphers.py'))

        results.append({
            "cipher": name,
            "message_bytes": msg_size,
            "rounds": rounds,
            "total_time_ms": round(elapsed * 1000, 2),
            "us_per_message": round(us_per_msg, 2),
            "us_per_block": round(us_per_block, 2),
            "blocks_per_second": round(total_blocks / elapsed, 1),
            "throughput_kbps": round(throughput_bps / 1000, 2),
            "peak_ram_bytes": peak,
            "code_size_bytes": code_size,
            "energy_estimate_mj": round(energy_mj, 4),
            "power_mw": power_mw,
        })

    return jsonify({"results": results, "device": _device_info()})


@app.route('/api/compare', methods=['POST'])
def compare():
    d = request.get_json(force=True) if request.is_json else {}
    plaintext = d.get('plaintext', 'Hello from IoT sensor node!')
    plain_bytes = plaintext.encode('utf-8')
    results = []

    for name, cls in CIPHERS.items():
        key = DEFAULT_KEYS[name]
        cipher = cls(key)
        nonce = _nonce_for(cipher)
        blocks = math.ceil(len(plain_bytes) / cipher.block_size) or 1

        tracemalloc.start()
        t0 = time.perf_counter()
        ct = ctr_crypt(cipher, plain_bytes, nonce)
        enc_time = time.perf_counter() - t0
        _, enc_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        tracemalloc.start()
        t0 = time.perf_counter()
        pt = ctr_crypt(cipher, ct, nonce)
        dec_time = time.perf_counter() - t0
        _, dec_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        results.append({
            "cipher": name,
            "plaintext": plaintext,
            "ciphertext_hex": ct.hex(),
            "decrypted": pt.decode('utf-8', errors='replace'),
            "nonce_hex": nonce.hex(),
            "key_hex": key.hex(),
            "blocks": blocks,
            "encrypt_us": round(enc_time * 1e6, 2),
            "decrypt_us": round(dec_time * 1e6, 2),
            "encrypt_ram": enc_peak,
            "decrypt_ram": dec_peak,
            "verified": pt == plain_bytes,
        })

    return jsonify(results)


@app.route('/api/encrypt-file', methods=['POST'])
def encrypt_file():
    f = request.files.get('file')
    if not f:
        return jsonify({"error": "No file uploaded"}), 400

    cipher_name = request.form.get('cipher', 'RECTANGLE-80')
    key_hex = request.form.get('key_hex') or None
    cipher, key = _get_cipher(cipher_name, key_hex)
    nonce = _nonce_for(cipher)

    file_data = f.read()
    original_filename = f.filename or 'untitled'

    t0 = time.perf_counter()
    encrypted_data = ctr_crypt(cipher, file_data, nonce)
    elapsed = time.perf_counter() - t0

    packed = _pack_encrypted(cipher_name, nonce, original_filename, encrypted_data)
    blocks = math.ceil(len(file_data) / cipher.block_size) or 1

    return jsonify({
        "cipher": cipher_name,
        "original_filename": original_filename,
        "original_size": len(file_data),
        "encrypted_size": len(packed),
        "blocks": blocks,
        "time_ms": round(elapsed * 1000, 2),
        "time_per_block_us": round(elapsed * 1e6 / blocks, 2),
        "throughput_kbps": round(len(file_data) * 8 / max(elapsed, 1e-9) / 1000, 2),
        "nonce_hex": nonce.hex(),
        "key_hex": key.hex(),
        "encrypted_b64": base64.b64encode(packed).decode('ascii'),
        "download_filename": original_filename + ".enc",
    })


@app.route('/api/decrypt-file', methods=['POST'])
def decrypt_file():
    f = request.files.get('file')
    if not f:
        return jsonify({"error": "No file uploaded"}), 400

    key_hex = request.form.get('key_hex') or None

    try:
        packed = f.read()
        cipher_name, nonce, original_filename, encrypted_data = _unpack_encrypted(packed)
    except Exception as e:
        return jsonify({"error": "Invalid .enc file: %s" % str(e)}), 400

    cipher, key = _get_cipher(cipher_name, key_hex)

    t0 = time.perf_counter()
    decrypted_data = ctr_crypt(cipher, encrypted_data, nonce)
    elapsed = time.perf_counter() - t0

    blocks = math.ceil(len(encrypted_data) / cipher.block_size) or 1

    return jsonify({
        "cipher": cipher_name,
        "original_filename": original_filename,
        "encrypted_size": len(packed),
        "decrypted_size": len(decrypted_data),
        "blocks": blocks,
        "time_ms": round(elapsed * 1000, 2),
        "time_per_block_us": round(elapsed * 1e6 / blocks, 2),
        "throughput_kbps": round(len(encrypted_data) * 8 / max(elapsed, 1e-9) / 1000, 2),
        "nonce_hex": nonce.hex(),
        "decrypted_b64": base64.b64encode(decrypted_data).decode('ascii'),
        "download_filename": original_filename,
    })


@app.route('/api/sensor/stream')
def sensor_stream():
    cipher_name = request.args.get('cipher', 'RECTANGLE-80')
    interval = float(request.args.get('interval', '1.5'))
    count = int(request.args.get('count', '30'))

    def generate():
        key = DEFAULT_KEYS.get(cipher_name, DEFAULT_KEYS["RECTANGLE-80"])
        cls = CIPHERS.get(cipher_name, Rectangle80)
        cipher = cls(key)
        nonce_half = cipher.block_size // 2
        base_temp = 22.0 + random.uniform(0, 3)

        for seq in range(count):
            temp = base_temp + 1.5 * math.sin(seq * 0.3) + random.uniform(-0.3, 0.3)
            humidity = 45.0 + 10 * math.cos(seq * 0.2) + random.uniform(-1, 1)

            reading = json.dumps({
                "node": "SENSOR-01",
                "seq": seq,
                "temp_c": round(temp, 2),
                "humidity": round(humidity, 1),
                "ts": round(time.time(), 3),
            }, separators=(',', ':'))
            plain_bytes = reading.encode('utf-8')
            nonce = bytes([seq & 0xFF]) + b'\x00' * (nonce_half - 1)

            t0 = time.perf_counter()
            ct = ctr_crypt(cipher, plain_bytes, nonce)
            enc_time = time.perf_counter() - t0

            t0 = time.perf_counter()
            pt = ctr_crypt(cipher, ct, nonce)
            dec_time = time.perf_counter() - t0

            event = {
                "seq": seq,
                "cipher": cipher_name,
                "sensor_reading": json.loads(reading),
                "encrypted_hex": ct.hex(),
                "encrypted_len": len(ct),
                "decrypted": json.loads(pt),
                "encrypt_us": round(enc_time * 1e6, 2),
                "decrypt_us": round(dec_time * 1e6, 2),
                "nonce_hex": nonce.hex(),
                "verified": pt == plain_bytes,
            }
            yield "data: %s\n\n" % json.dumps(event)
            time.sleep(interval)

        yield "data: %s\n\n" % json.dumps({"done": True})

    return Response(generate(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


def _device_info():
    info = {"platform": "Raspberry Pi (VM)"}
    try:
        import psutil
        mem = psutil.virtual_memory()
        info["total_ram_mb"] = round(mem.total / (1024 * 1024))
        info["available_ram_mb"] = round(mem.available / (1024 * 1024))
        info["cpu_count"] = psutil.cpu_count()
        info["cpu_freq_mhz"] = round(psutil.cpu_freq().current) if psutil.cpu_freq() else None
    except ImportError:
        pass
    try:
        with open('/proc/cpuinfo') as f:
            for line in f:
                if 'model name' in line:
                    info["cpu_model"] = line.split(':')[1].strip()
                    break
    except Exception:
        pass
    return info


@app.route('/api/device-info')
def device_info():
    return jsonify(_device_info())


if __name__ == '__main__':
    print("=== IoT Lightweight Cipher Benchmark ===")
    print("Running test vector validation...")
    for r in validate_all():
        print("  %s: %s" % (r['cipher'], r['status']))
    print()
    print("Starting web server on http://0.0.0.0:5000")
    print("Access from host browser at http://192.168.26.132:5000")
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)

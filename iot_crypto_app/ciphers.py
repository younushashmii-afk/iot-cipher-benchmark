"""
Lightweight Cipher Implementations for IoT Benchmarking
========================================================
RECTANGLE-80, LED-64/128, and AES-128 in CTR mode.
Pure Python (AES uses PyCrypto when available).
"""

MASK16 = 0xFFFF
MASK64 = 0xFFFFFFFFFFFFFFFF

# ─── RECTANGLE Block Cipher ──────────────────────────────────────────
# Zhang et al., "RECTANGLE: A Bit-slice Lightweight Block Cipher"
# 64-bit block, 80-bit key, 25 rounds.
# State: 4 rows of 16 bits. S-box applied column-wise. ShiftRow per row.

RECT_SBOX = (6, 5, 12, 10, 1, 14, 7, 9, 11, 0, 3, 13, 8, 15, 4, 2)


class Rectangle80:
    block_size = 8
    key_size = 10
    name = "RECTANGLE-80"
    rounds_count = 25
    structure = "SPN (bit-slice)"

    def __init__(self, key):
        if len(key) < 10:
            raise ValueError("RECTANGLE-80 needs at least 10 bytes")
        self._schedule(key[:10])

    def _schedule(self, kb):
        K = int.from_bytes(kb, 'big')
        M80 = (1 << 80) - 1
        self.rks = []
        for i in range(26):
            self.rks.append(K & MASK64)
            if i < 25:
                K = ((K << 8) | (K >> 72)) & M80
                top = (K >> 76) & 0xF
                K = (K & ((1 << 76) - 1)) | (RECT_SBOX[top] << 76)
                K ^= (i & 0x1F)

    def encrypt_block(self, blk):
        s = int.from_bytes(blk[:8], 'big')
        r0, r1 = s & MASK16, (s >> 16) & MASK16
        r2, r3 = (s >> 32) & MASK16, (s >> 48) & MASK16

        for i in range(25):
            rk = self.rks[i]
            r0 ^= rk & MASK16
            r1 ^= (rk >> 16) & MASK16
            r2 ^= (rk >> 32) & MASK16
            r3 ^= (rk >> 48) & MASK16
            nr0 = nr1 = nr2 = nr3 = 0
            for j in range(16):
                nib = (((r3 >> j) & 1) << 3 | ((r2 >> j) & 1) << 2 |
                       ((r1 >> j) & 1) << 1 | ((r0 >> j) & 1))
                out = RECT_SBOX[nib]
                nr0 |= (out & 1) << j
                nr1 |= ((out >> 1) & 1) << j
                nr2 |= ((out >> 2) & 1) << j
                nr3 |= ((out >> 3) & 1) << j
            r0 = nr0
            r1 = ((nr1 << 1) | (nr1 >> 15)) & MASK16
            r2 = ((nr2 << 12) | (nr2 >> 4)) & MASK16
            r3 = ((nr3 << 13) | (nr3 >> 3)) & MASK16

        rk = self.rks[25]
        r0 ^= rk & MASK16
        r1 ^= (rk >> 16) & MASK16
        r2 ^= (rk >> 32) & MASK16
        r3 ^= (rk >> 48) & MASK16
        s = r0 | (r1 << 16) | (r2 << 32) | (r3 << 48)
        return s.to_bytes(8, 'big')


# ─── LED Block Cipher ────────────────────────────────────────────────
# Guo et al., "The LED Block Cipher"
# 64-bit block, 128-bit key, 48 rounds (steps of 4).
# Nibble-oriented SPN with MDS MixColumns over GF(2^4).

LED_SBOX = (0xC, 5, 6, 0xB, 9, 0, 0xA, 0xD, 3, 0xE, 0xF, 8, 4, 7, 1, 2)
LED_MC = ((4, 1, 2, 2), (8, 6, 5, 6), (0xB, 0xE, 0xA, 9), (2, 2, 0xF, 0xB))


def _gf4_mul(a, b):
    z = 0
    for _ in range(4):
        if b & 1:
            z ^= a
        a = ((a << 1) ^ 3) if a & 8 else a << 1
        b >>= 1
    return z & 15


class LED128:
    block_size = 8
    key_size = 16
    name = "LED-64/128"
    rounds_count = 48
    structure = "SPN (nibble-oriented)"

    def __init__(self, key):
        if len(key) < 16:
            raise ValueError("LED-64/128 needs at least 16 bytes")
        self.key = key[:16]
        self.rounds = 48

    def _add_key(self, s, r):
        start = (r // 4 * 8) % 16
        k = (self.key[start:] + self.key)[:8]
        for i, v in enumerate(k):
            s[i] ^= v >> 4
            s[i + 8] ^= v & 15

    def encrypt_block(self, b):
        s = [x >> 4 for x in b[:8]] + [x & 15 for x in b[:8]]
        for r in range(self.rounds):
            if r % 4 == 0:
                self._add_key(s, r)
            s = [LED_SBOX[x] for x in s]
            s = [s[(i // 4) * 4 + (i - i // 4 - r % 4) % 4] for i in range(16)]
            s = [sum(_gf4_mul(LED_MC[i][j], s[4 * j + c])
                     for j in range(4)) & 15
                 for i in range(4) for c in range(4)]
        self._add_key(s, self.rounds)
        return bytes((s[i * 2] << 4) | s[i * 2 + 1] for i in range(8))


# ─── AES-128 Baseline ────────────────────────────────────────────────

class AES128:
    block_size = 16
    key_size = 16
    name = "AES-128"
    rounds_count = 10
    structure = "SPN (byte-oriented)"

    def __init__(self, key):
        if len(key) < 16:
            raise ValueError("AES-128 needs 16 bytes")
        try:
            from Crypto.Cipher import AES
            self._c = AES.new(key[:16], AES.MODE_ECB)
        except ImportError:
            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
            c = Cipher(algorithms.AES(key[:16]), modes.ECB())
            enc = c.encryptor()
            self._c = type('E', (), {'encrypt': lambda self2, b: enc.update(b)})()

    def encrypt_block(self, b):
        return self._c.encrypt(bytes(b[:16]))


# ─── CTR Mode ─────────────────────────────────────────────────────────

def ctr_crypt(cipher, data, nonce, initial_counter=0):
    bs = cipher.block_size
    nonce_len = bs // 2
    if len(nonce) != nonce_len:
        raise ValueError("nonce must be %d bytes" % nonce_len)
    out = bytearray()
    for off in range(0, len(data), bs):
        ctr = (initial_counter + off // bs).to_bytes(nonce_len, 'big')
        stream = cipher.encrypt_block(nonce + ctr)
        chunk = data[off:off + bs]
        out.extend(a ^ b for a, b in zip(chunk, stream))
    return bytes(out)


# ─── Registry ─────────────────────────────────────────────────────────

CIPHERS = {
    "RECTANGLE-80": Rectangle80,
    "LED-64/128": LED128,
    "AES-128": AES128,
}

DEFAULT_KEYS = {
    "RECTANGLE-80": bytes.fromhex("00112233445566778899"),
    "LED-64/128": bytes.fromhex("00112233445566778899aabbccddeeff"),
    "AES-128": bytes.fromhex("00112233445566778899aabbccddeeff"),
}


def validate_all():
    results = []
    for name, cls in CIPHERS.items():
        key = DEFAULT_KEYS[name]
        c = cls(key)
        nonce = b'\x00' * (c.block_size // 2)
        msg = b'IoT lightweight cipher benchmark test!'
        enc = ctr_crypt(c, msg, nonce)
        dec = ctr_crypt(c, enc, nonce)
        ok = dec == msg
        ct_hex = c.encrypt_block(b'\x00' * c.block_size).hex()
        results.append({
            "cipher": name,
            "block_encrypt_hex": ct_hex,
            "ctr_roundtrip": "PASS" if ok else "FAIL",
            "status": "PASS" if ok else "FAIL",
        })
    return results

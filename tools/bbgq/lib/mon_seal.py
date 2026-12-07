"""Sealed file for the monitor's licensed fifths (MONITOR_PROTOCOL.md 1.5, monitor-1.0.1, check M5). Standard library only,
so it runs on the user's PC runner (local\\lib; no compiled packages: Smart App Control blocked one before).

Scheme = the site payload's (qs.portal.Sealer): gzip of the JSON, AES-256-GCM, key = PBKDF2-SHA256(password, salt,
250,000 iterations). Here the salt is random per file and stored in a one-line JSON header, which is also the GCM
associated data (the header cannot be changed without the tag failing). File layout:
    b"MONSEAL1\\n" + header JSON + b"\\n" + nonce (12 bytes) + ciphertext + tag (16 bytes)
The password is the site password (MACRO_BOOK_PASSWORD), which the user saves once in a text file on her PC; it is never
printed, logged or written anywhere else. The site build (gm_site/build.py) opens the file with the `cryptography`
package; tests/monitor_smoke.py checks that both implementations agree.
"""
import base64
import gzip
import hashlib
import hmac
import json
import os

VERSION = "mon_seal-1.0.0"
MAGIC = b"MONSEAL1\n"
ITER = 250000


# ---------------------------------------------------------------- AES (FIPS-197), pure Python
def _sbox():
    sb, p, q = [0] * 256, 1, 1
    while True:
        p = p ^ ((p << 1) & 0xFF) ^ (0x1B if p & 0x80 else 0)          # p * 3 in GF(2^8)
        q ^= q << 1
        q ^= q << 2
        q ^= q << 4
        q &= 0xFF
        if q & 0x80:
            q ^= 0x09                                                     # q / 3
        x = q ^ ((q << 1) | (q >> 7)) ^ ((q << 2) | (q >> 6)) ^ ((q << 3) | (q >> 5)) ^ ((q << 4) | (q >> 4))
        sb[p] = (x ^ 0x63) & 0xFF
        if p == 1:
            break
    sb[0] = 0x63
    return sb


SBOX = _sbox()


def _xt(a):
    return ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else a << 1


def _expand(key):
    """AES-256 key schedule -> 15 round keys of 16 bytes."""
    if len(key) != 32:
        raise ValueError("AES-256 needs a 32-byte key")
    w = [list(key[4 * i:4 * i + 4]) for i in range(8)]
    rcon = 1
    for i in range(8, 60):
        t = list(w[i - 1])
        if i % 8 == 0:
            t = [SBOX[b] for b in t[1:] + t[:1]]
            t[0] ^= rcon
            rcon = _xt(rcon)
        elif i % 8 == 4:
            t = [SBOX[b] for b in t]
        w.append([a ^ b for a, b in zip(w[i - 8], t)])
    return [sum(w[4 * r:4 * r + 4], []) for r in range(15)]


def _encrypt_block(rk, block):
    s = [b ^ k for b, k in zip(block, rk[0])]
    for r in range(1, 15):
        s = [SBOX[b] for b in s]
        s = [s[(i + 4 * (i % 4)) % 16] for i in range(16)]                # shift rows (column-major state)
        if r != 14:
            m = []
            for c in range(4):
                a = s[4 * c:4 * c + 4]
                t = a[0] ^ a[1] ^ a[2] ^ a[3]
                m += [a[i] ^ t ^ _xt(a[i] ^ a[(i + 1) % 4]) for i in range(4)]
            s = m
        s = [b ^ k for b, k in zip(s, rk[r])]
    return bytes(s)


# ---------------------------------------------------------------- GCM (NIST SP 800-38D), 96-bit nonce
_R = 0xE1 << 120


def _gmul(x, y):
    z, v = 0, y
    for i in range(127, -1, -1):
        if (x >> i) & 1:
            z ^= v
        v = (v >> 1) ^ _R if v & 1 else v >> 1
    return z


def _ghash(h, aad, ct):
    def blocks(b):
        b = b + b"\0" * (-len(b) % 16)
        return [int.from_bytes(b[i:i + 16], "big") for i in range(0, len(b), 16)]
    y = 0
    for x in blocks(aad) + blocks(ct) + [((len(aad) * 8) << 64) | (len(ct) * 8)]:
        y = _gmul(y ^ x, h)
    return y


def _ctr(rk, j0, data):
    out = bytearray()
    ctr = int.from_bytes(j0, "big")
    for i in range(0, len(data), 16):
        ctr = (ctr & ~0xFFFFFFFF) | ((ctr + 1) & 0xFFFFFFFF)
        ks = _encrypt_block(rk, ctr.to_bytes(16, "big"))
        out += bytes(a ^ b for a, b in zip(data[i:i + 16], ks))
    return bytes(out)


def gcm_encrypt(key, nonce, plain, aad=b""):
    """-> ciphertext + 16-byte tag (same output as cryptography's AESGCM(key).encrypt(nonce, plain, aad))."""
    if len(nonce) != 12:
        raise ValueError("nonce must be 12 bytes")
    rk = _expand(key)
    h = int.from_bytes(_encrypt_block(rk, b"\0" * 16), "big")
    j0 = nonce + b"\0\0\0\1"
    ct = _ctr(rk, j0, plain)
    tag = (_ghash(h, aad, ct) ^ int.from_bytes(_encrypt_block(rk, j0), "big")).to_bytes(16, "big")
    return ct + tag


def gcm_decrypt(key, nonce, data, aad=b""):
    rk = _expand(key)
    ct, tag = data[:-16], data[-16:]
    h = int.from_bytes(_encrypt_block(rk, b"\0" * 16), "big")
    j0 = nonce + b"\0\0\0\1"
    want = (_ghash(h, aad, ct) ^ int.from_bytes(_encrypt_block(rk, j0), "big")).to_bytes(16, "big")
    if not hmac.compare_digest(want, tag):
        raise ValueError("wrong password or damaged file (tag check failed)")
    return _ctr(rk, j0, ct)


# ---------------------------------------------------------------- the sealed file
def derive(password, salt, iterations=ITER):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations, 32)


def read_key(path):
    """The site password from the user's text file (first line, surrounding spaces and a BOM removed); None when the
    file is missing or empty. Never print what this returns."""
    if not path or not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8-sig", errors="strict") as f:
        line = f.readline()
    pw = line.strip()
    return pw or None


def seal(obj, password, salt=None, nonce=None):
    """JSON-able obj -> sealed bytes."""
    if not password:
        raise ValueError("no password")
    salt = salt or os.urandom(16)
    nonce = nonce or os.urandom(12)
    head = json.dumps({"cipher": "AES-256-GCM", "iter": ITER, "kdf": "PBKDF2-SHA256",
                       "salt": base64.b64encode(salt).decode(), "v": VERSION}, sort_keys=True).encode() + b"\n"
    plain = gzip.compress(json.dumps(obj, separators=(",", ":"), sort_keys=True).encode("utf-8"), 9, mtime=0)
    aad = MAGIC + head
    return aad + nonce + gcm_encrypt(derive(password, salt), nonce, plain, aad)


def header(blob):
    """-> (header dict, associated data, nonce, ciphertext+tag); ValueError when it is not a sealed file."""
    if not blob.startswith(MAGIC):
        raise ValueError("not a MONSEAL1 file")
    end = blob.index(b"\n", len(MAGIC)) + 1
    head = json.loads(blob[len(MAGIC):end].decode())
    if head.get("cipher") != "AES-256-GCM" or head.get("kdf") != "PBKDF2-SHA256":
        raise ValueError("unknown scheme")
    return head, blob[:end], blob[end:end + 12], blob[end + 12:]


def open_sealed(blob, password):
    """Pure-Python opening (the site build uses `cryptography`; same result)."""
    head, aad, nonce, data = header(blob)
    key = derive(password, base64.b64decode(head["salt"]), int(head["iter"]))
    return json.loads(gzip.decompress(gcm_decrypt(key, nonce, data, aad)))

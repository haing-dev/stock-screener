#!/usr/bin/env python3
"""Open one container of the screens feed (screens/feed.py) with the private key that only the Claude session holds.
The opened payload names companies: it never goes into the repository, a log or a status.

  python3 screens/feed_open.py FEED.bin PRIVATE_KEY.pem OUT.json
"""
import base64
import gzip
import hashlib
import json
import os
import sys

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ALG = "RSA-OAEP-256+A256GCM+gzip"


def kid_of(pub):
    der = pub.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    return hashlib.sha256(der).hexdigest()[:16]


def open_feed(blob, private_pem):
    c = json.loads(blob)
    if c.get("v") != 1 or c.get("alg") != ALG:
        raise SystemExit("not a screens feed container")
    key = serialization.load_pem_private_key(private_pem, password=None)
    if kid_of(key.public_key()) != c["kid"]:
        raise SystemExit("wrong key: the container was sealed to kid %s" % c["kid"])
    k = key.decrypt(base64.b64decode(c["key"]),
                    padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    if len(k) != 32:
        raise SystemExit("not an AES-256 key")
    gz = AESGCM(k).decrypt(base64.b64decode(c["nonce"]), base64.b64decode(c["body"]), c["kid"].encode("ascii"))
    return gzip.decompress(gz)


def main(feed, key_path, out):
    with open(feed, "rb") as f:
        blob = f.read()
    with open(key_path, "rb") as f:
        pem = f.read()
    raw = open_feed(blob, pem)
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)     # the opened payload names companies: owner only
    with os.fdopen(fd, "wb") as f:
        f.write(raw)
    os.chmod(out, 0o600)
    d = json.loads(raw)
    print("opened: %s, made %s, %d screens" % ((d.get("feed") or {}).get("version"), (d.get("feed") or {}).get("made"),
                                               len(d.get("screens") or {})))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:4])

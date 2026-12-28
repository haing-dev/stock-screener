#!/usr/bin/env python3
"""Open a names report of the time-machine test (tm.py sealed_for_lead) with the test's private key, which only the
lead holds. The opened report names companies: it never goes into the repository.

  python tools/equity/timemachine/open_report.py REPORT.bin PRIVATE_KEY.pem OUT.json
"""
import base64
import json
import sys

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def main(report, key_path, out):
    blob = json.load(open(report, encoding="utf-8"))
    key = serialization.load_pem_private_key(open(key_path, "rb").read(), password=None)
    k = key.decrypt(base64.b64decode(blob["key"]), padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    body = AESGCM(k).decrypt(base64.b64decode(blob["nonce"]), base64.b64decode(blob["body"]), None)
    with open(out, "wb") as f:
        f.write(body)
    d = json.loads(body)
    print("opened: part %s, stand %s, %d companies" % (d.get("part"), d.get("t"), len(d.get("rows") or [])))


if __name__ == "__main__":
    main(*sys.argv[1:4])

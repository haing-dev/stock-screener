"""Input check of the risk version gm-3.1.0-risk2 on the PC store (gm/CHANGES.md, entry "risk version gm-3.1.0-risk2",
ADDENDUM 2026-12-21 item 1, steps (a)-(g), in that order). Used by both PC jobs (gm_risk2_v1, gm_risk2_gate_a_v1)
INSTEAD of tools/gm_risk/run.py check_manifest (which stays unchanged and is not called on the PC store).

The PC store work\\free holds raw\\ and research\\; 17 of its 239 files (binary .xls) are shipped as xlsx content under
the same name (tools/bbgq/build_engine.py), recorded in work\\free\\gm_free_inputs.zip's inputs_manifest.json. A STOP in
(a)-(f) is entry item 8 (b): "not run: registered inputs not available". Standard library only; reads no data value.
"""
import hashlib
import json
import os
import zipfile

VERSION = "gm-3.1.0-risk2 inputs2 1.0.1"
MANIFEST_SHA = "ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76"
ZIP_NAME = "gm_free_inputs.zip"


class InputStop(Exception):
    """A STOP of addendum item 1 (a)-(f): entry item 8 (b)."""


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def original_digest(zm):
    """= gm_engine.original_digest (sha256 over sorted 'rel\\0original_sha256\\n')."""
    h = hashlib.sha256()
    for rel in sorted(zm["files"]):
        h.update(("%s\0%s\n" % (rel, zm["files"][rel]["original_sha256"])).encode())
    return h.hexdigest()


def zrel(p):
    """Manifest path -> the zip's / engine_ref.json's relative path (raw/ prefix as engine_ref.json maps it)."""
    return p if p.startswith("research/") else "raw/" + p


def read_manifest(path):
    want = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.strip():
                p, h = line.rsplit(" ", 1)
                want[p] = h
    return want


def record_digest(zip_sha, byrec):
    """S8 of CHECK_RISK2_CODE.md: one digest of the zip's sha256 and the (name, sha256 on disk) of every file accepted
    as converted by record, so that the two PC reports (gate (a) job and deciding job) can be compared on one line:
    sha256 over 'zip <sha>\n' + sorted '<rel> <sha>\n'."""
    h = hashlib.sha256(("zip %s\n" % zip_sha).encode())
    for rel, s in sorted(byrec.items()):
        h.update(("%s %s\n" % (rel, s)).encode())
    return h.hexdigest()


def check(free, manifest_path, freeze_digest, out=print, manifest_sha=MANIFEST_SHA):
    """Addendum item 1 (a)-(g). -> {"exact": N, "converted": M, "zip_sha": ..., "files": {zip rel: absolute path},
    "sha": {zip rel: the sha256 step (f) accepted (the manifest's for an exact file, the zip's recorded 'sha256' for
    a file converted by record)}, "record_digest": record_digest(...)}. Raises InputStop at the first failing step."""
    # (a)
    ms = sha_file(manifest_path)
    out("INPUT CHECK (a) manifest %s sha256 %s | registered %s | %s" % (os.path.basename(manifest_path), ms,
                                                                       manifest_sha, "PASS" if ms == manifest_sha
                                                                       else "FAIL"))
    if ms != manifest_sha:
        raise InputStop("(a) the manifest file is not the registered one")
    want = read_manifest(manifest_path)
    # (b)
    zp = os.path.join(free, ZIP_NAME)
    if not os.path.exists(zp):
        out("INPUT CHECK (b) %s not found | FAIL" % zp)
        raise InputStop("(b) work\\free\\%s not found" % ZIP_NAME)
    zs = sha_file(zp)
    try:
        with zipfile.ZipFile(zp) as z:
            zm = json.loads(z.read("inputs_manifest.json").decode("utf-8"))
        if not isinstance(zm.get("files"), dict):
            raise ValueError("no files")
    except Exception as e:  # noqa: BLE001
        out("INPUT CHECK (b) %s sha256 %s | inputs_manifest.json not readable (%s) | FAIL" % (ZIP_NAME, zs,
                                                                                          type(e).__name__))
        raise InputStop("(b) the zip's inputs_manifest.json cannot be read")
    out("INPUT CHECK (b) %s sha256 %s | inputs_manifest.json read (%d files, %d listed as converted) | PASS" % (
        ZIP_NAME, zs, len(zm["files"]), len(zm.get("converted", []))))
    # (c)
    try:
        od = original_digest(zm)
    except Exception as e:  # noqa: BLE001
        od = "not computable (%s)" % type(e).__name__
    ok = od == freeze_digest
    out("INPUT CHECK (c) original digest of the zip's manifest %s | freeze record %s | %s" % (
        od, freeze_digest, "PASS" if ok else "FAIL"))
    if not ok:
        raise InputStop("(c) the zip's original digest is not the freeze record's")
    # (d)
    wz = {zrel(p): h for p, h in want.items()}
    zf = zm["files"]
    bad_set = sorted(set(wz) ^ set(zf))
    bad_orig = sorted(r for r in set(wz) & set(zf) if zf[r].get("original_sha256") != wz[r])
    ok = not bad_set and not bad_orig
    out("INPUT CHECK (d) zip file set = the manifest's %d paths: %s | original_sha256 = manifest sha256: %d differ | %s"
        % (len(wz), "yes" if not bad_set else "no (%d differ: %s)" % (len(bad_set), ", ".join(bad_set[:5])),
           len(bad_orig), "PASS" if ok else "FAIL"))
    if not ok:
        raise InputStop("(d) the zip's file list or original sha256 differ from the manifest")
    # (e)
    have = {}
    for sub in ("raw", "research"):
        d = os.path.join(free, sub)
        if not os.path.isdir(d):
            continue
        for dp, _dn, fl in os.walk(d):
            for f in fl:
                rel = sub + "/" + os.path.relpath(os.path.join(dp, f), d).replace(os.sep, "/")
                have[rel] = os.path.join(dp, f)
    extra = sorted(set(have) - set(wz))
    missing = sorted(set(wz) - set(have))
    ok = not extra and not missing
    out("INPUT CHECK (e) files on disk under raw\\ and research\\ %d | not listed %d%s | missing %d%s | %s" % (
        len(have), len(extra), (" (%s)" % ", ".join(extra[:5])) if extra else "", len(missing),
        (" (%s)" % ", ".join(missing[:5])) if missing else "", "PASS" if ok else "FAIL"))
    if not ok:
        raise InputStop("(e) a file on disk is not listed or a listed file is missing")
    # (f)
    conv = set(zm.get("converted", []))
    exact, byrec, bad = [], [], []
    accepted, byrec_sha = {}, {}
    for rel in sorted(wz):
        h = sha_file(have[rel])
        if h == wz[rel]:
            exact.append(rel)
            accepted[rel] = wz[rel]
            continue
        z = zf.get(rel, {})
        if rel.lower().endswith(".xls") and rel in conv and z.get("converted") and h == z.get("sha256"):
            byrec.append(rel)
            accepted[rel] = z["sha256"]
            byrec_sha[rel] = h
            out("INPUT %s converted by record (on disk sha256 %s = the zip's recorded sha256; original_sha256 = the "
                "manifest's)" % (rel, h))
        else:
            bad.append(rel)
            why = ("not .xls" if not rel.lower().endswith(".xls") else
                   "not in the zip's converted list" if rel not in conv else
                   "the zip's entry carries no 'converted'" if not z.get("converted") else
                   "on-disk sha256 differs from the zip's recorded sha256")
            out("INPUT %s DIFFERS (sha256 %s; %s)" % (rel, h, why))
    out("INPUT CHECK (f) every file exact or converted by record: %s" % ("PASS" if not bad else "FAIL (%d)" % len(bad)))
    if bad:
        raise InputStop("(f) %d file(s) differ from the manifest and are not converted by record" % len(bad))
    # (g)
    out("INPUT CHECK (g) exact %d, converted by record %d (222 / 17 expected) | PASS" % (len(exact), len(byrec)))
    rd = record_digest(zs, byrec_sha)
    out("INPUT RECORD DIGEST %s (sha256 over the zip's sha256 and the %d files converted by record; the run check "
        "compares this line between the gate (a) job's report and the deciding job's report)" % (rd, len(byrec_sha)))
    return {"exact": len(exact), "converted": len(byrec), "zip_sha": zs, "files": have, "sha": accepted,
            "record_digest": rd}

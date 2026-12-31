"""The sealed feed of the investor screens (V04_REGISTRATION A22 items 8 and 9): the site's payload, handed to a Claude
session as ciphertext so that it can be published to the user's private Claude artifact.

  python -m screens.run feed --out DIR [--ledger DIR]
  python -m screens.feed --out DIR [--ledger DIR]

It reads the picks of the last run (cache/screens/out/<key>.json.gz, with the replay) and the record summaries the site
got (cache/screens/out/record.json, written by `python -m screens.run all`), or, with --ledger, works the summaries out
on a temporary COPY of the sealed ledger (the rehearsal: the ledger itself is never written). It writes:
  DIR/feed.bin          the payload sealed to the standing key screens/data/feed_pub.pem
  DIR/feed_<kid>.bin    the same payload sealed to the key in SCREENS_FEED_KEY_B64 (base64 PEM), when it is set
  DIR/status.md         counts only (no company, no return)
The payload is never written unsealed (the only unsealed payload is the invented demo of tests/screens_feed_smoke.py).

The hold of A22 item 9 (registration 24.6 of the desk system) is applied inside build() before anything is sealed;
its switch is screens/data/feed_holds.json. Container: RSA-OAEP (SHA-256) wrapping an AES-256-GCM key; the payload is
JSON, gzip-compressed before encryption; kid = first 16 hex digits of sha256 of the public key's DER bytes; the kid is
the GCM associated data, so a container cannot be relabelled. Open with screens/feed_open.py.
"""
import base64
import copy
import gzip
import hashlib
import json
import math
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone

VERSION = "feed-1.0.3"
MIN_BITS = 3072                                 # a public key under this size is refused (standing or extra)
ALG = "RSA-OAEP-256+A256GCM+gzip"
HERE = os.path.dirname(os.path.abspath(__file__))
HOLDS_FILE = os.path.join(HERE, "data", "feed_holds.json")
PUB_FILE = os.path.join(HERE, "data", "feed_pub.pem")
SPEC_FILE = os.path.join(HERE, "data", "verified.json")
RET_KEYS = ("picks", "univ", "spy", "ret")      # where a return of a list (or of one company) sits in the payload
END_KEYS = ("through", "to", "end")             # the end of the period a return covers, first one present wins
LIST_KEYS = ("picks", "ret")                    # a list's own return (a replay quarter's picks; S, B, O: ret)
COMPANY_KEY = "c"                               # a dict with this key and a return is one company's return


# ------------------------------------------------------------------------------------------------- keys and seal
def _pub(pem):
    from cryptography.hazmat.primitives import serialization
    if isinstance(pem, str):
        pem = pem.encode("ascii")
    return serialization.load_pem_public_key(pem)


def kid_of(pub):
    """first 16 hex digits of the sha256 of the public key's DER (SubjectPublicKeyInfo) bytes"""
    from cryptography.hazmat.primitives import serialization
    if isinstance(pub, (bytes, str)):
        pub = _pub(pub)
    der = pub.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    return hashlib.sha256(der).hexdigest()[:16]


def clean(x):
    """NaN / +-Infinity -> None, recursively (as qs.portal._clean: a browser's JSON reader refuses them)"""
    if isinstance(x, float):
        return x if math.isfinite(x) else None
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    return x


def _gz(payload):
    raw = json.dumps(clean(payload), ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return raw, gzip.compress(raw, mtime=0)


def _seal_one(gz, pem):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    pub = _pub(pem)
    if getattr(pub, "key_size", 0) < MIN_BITS:
        raise ValueError("refused: a public key of %s bits (at least %d)" % (getattr(pub, "key_size", "?"), MIN_BITS))
    kid = kid_of(pub)
    key, nonce = AESGCM.generate_key(bit_length=256), os.urandom(12)
    body = AESGCM(key).encrypt(nonce, gz, kid.encode("ascii"))
    wrapped = pub.encrypt(key, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    b = lambda x: base64.b64encode(x).decode("ascii")          # noqa: E731
    return json.dumps({"v": 1, "alg": ALG, "kid": kid, "key": b(wrapped), "nonce": b(nonce), "body": b(body)}).encode()


def seal(payload, pub_pems):
    """pub_pems: one PEM public key (bytes or str) -> one container (bytes); a list of PEMs -> a list of containers,
    one per key, each with its own AES key"""
    _raw, gz = _gz(payload)
    if isinstance(pub_pems, (bytes, str)):
        return _seal_one(gz, pub_pems)
    return [_seal_one(gz, p) for p in pub_pems]


def open_container(blob, private_pem):
    """the payload of one container (the private key must be the one its kid names)"""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    c = json.loads(blob)
    if c.get("v") != 1 or c.get("alg") != ALG:
        raise ValueError("not a screens feed container")
    key = serialization.load_pem_private_key(private_pem, password=None)
    if kid_of(key.public_key()) != c["kid"]:
        raise ValueError("this private key is not the key the container was sealed to (kid %s)" % c["kid"])
    k = key.decrypt(base64.b64decode(c["key"]),
                    padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    if len(k) != 32:
        raise ValueError("not an AES-256 key")
    gz = AESGCM(k).decrypt(base64.b64decode(c["nonce"]), base64.b64decode(c["body"]), c["kid"].encode("ascii"))
    return json.loads(gzip.decompress(gz).decode("utf-8"))


# ------------------------------------------------------------------------------------------------- the hold (A22 item 9)
def load_holds(path=None):
    """the hold's switch; a missing or broken file stops the feed (nothing is sealed without it)"""
    with open(path or HOLDS_FILE, encoding="utf-8") as f:
        h = json.load(f)
    for k in ("rule", "screen", "after", "released"):
        if k not in h:
            raise ValueError("screens/data/feed_holds.json: key %s missing" % k)
    if not isinstance(h["released"], bool):
        raise ValueError("screens/data/feed_holds.json: 'released' must be true or false")
    return h


def field_test(key):
    """the field test of screen `key` (its own sector rule in screens/ver.py): sic -> True / False; None when the
    screen cannot be loaded (then no company can be decided)"""
    from . import ver
    try:
        with open(SPEC_FILE, encoding="utf-8") as f:
            spec = [s for s in json.load(f)["screens"] if s["key"] == key][0]
        scr = ver.Screen(spec, need_sha=True)
    except Exception:  # noqa: BLE001 - no field test: every company counts as undecided
        return None
    if not scr.sector or scr.sector.get("mode") != "focus":
        return None
    return lambda sic: (not scr.exclusion(sic)[0]) and scr.sector_fail(sic) is None


def sic_known(sic):
    """an industry code that can be read: a whole number above zero (None, empty text, 0, "0000", other text: not)"""
    try:
        return int(str(sic).strip()) > 0
    except (TypeError, ValueError):
        return False


def _end(d):
    for k in END_KEYS:
        v = d.get(k)
        if isinstance(v, str) and v:
            return v
    return None


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _walk(o, fn):
    if isinstance(o, dict):
        fn(o)
        for v in o.values():
            _walk(v, fn)
    elif isinstance(o, list):
        for v in o:
            _walk(v, fn)


def apply_hold(payload, holds, sic_of=None, members_of=None):
    """Hold, in place: (a) every return in the blocks of screen holds['screen'] (its screen block, its filings block)
    for a period that ends after holds['after']; a return without a period end there is held too; (b) every single
    company's return after holds['after'] anywhere in the payload when the company is in that screen's field, or when
    its field cannot be decided (no industry code, no field test); (c) every list return (a dict with a return and a
    `members` list, or a replay quarter whose members `members_of(screen key, from)` gives) for a period that ends after
    holds['after'] when EVERY member is in that field or cannot be decided (a list of one company is the plain case).
    Returns the hold entry (counts only)."""
    out = {"rule": holds["rule"], "screen": holds["screen"], "after": holds["after"], "released": holds["released"],
           "values": {}, "undecided_companies": 0, "no_members": 0, "notes": []}
    if holds["released"]:
        out["notes"].append("released: nothing held")
        return out
    after, key = holds["after"], holds["screen"]
    test = field_test(key)
    if test is None:
        out["notes"].append("no field test for %s: every single company's later return is held" % key)
    cnt = {}

    def hold(d, k, where):
        d[k] = None
        d["held"] = True
        cnt[where] = cnt.get(where, 0) + 1

    def screen_block(where):
        def fn(d):
            for k in RET_KEYS:
                if _num(d.get(k)):
                    e = _end(d)
                    if e is None or e > after:
                        hold(d, k, where)
        return fn
    blocks = [((payload.get("screens") or {}).get(key), key)]
    blocks.append(((payload.get("filings") or {}).get(key) if isinstance(payload.get("filings"), dict) else None, key))
    for blk, where in blocks:
        if blk is not None:
            _walk(blk, screen_block(where))
    undecided = set()

    def inside(cik):
        sic = None
        if sic_of is not None:
            sic = sic_of(str(cik)) if callable(sic_of) else sic_of.get(str(cik))
        res = None if (test is None or not sic_known(sic)) else bool(test(sic))
        if res is None:
            undecided.add(str(cik))
        return res

    def members_hold(d, mem, where):
        if not mem or not any(_num(d.get(k)) for k in RET_KEYS):
            return
        e = _end(d)
        if e is not None and e <= after:
            return
        if all(inside(c) is not False for c in mem):
            for k in LIST_KEYS:                     # the list's own return only (not the universe's, not SPY)
                if _num(d.get(k)):
                    hold(d, k, where)

    def lists(where):
        def fn(d):
            if isinstance(d.get("members"), list):
                members_hold(d, d["members"], where)
        return fn

    def company(where):
        def fn(d):
            if COMPANY_KEY not in d:
                return
            for k in RET_KEYS:
                if not _num(d.get(k)):
                    continue
                e = _end(d)
                if e is not None and e <= after:
                    continue
                if inside(d[COMPANY_KEY]) is not False:
                    hold(d, k, where)
        return fn
    for top in ("screens", "filings"):
        blk = payload.get(top)
        if isinstance(blk, dict):
            for sk, sb in blk.items():
                _walk(sb, company(sk))
                _walk(sb, lists(sk))
    no_mem = 0                                      # the replay quarters of every screen: members from the engine's marks
    for sk, sb in (payload.get("screens") or {}).items():
        for q in (((sb or {}).get("live") or {}).get("replay") or {}).get("quarters") or []:
            mem = members_of(sk, q.get("from")) if members_of is not None else None
            if mem:
                members_hold(q, mem, sk)
            elif mem is None and _num(q.get("picks")):      # members cannot be read: cannot be decided = held
                e = _end(q)
                if e is None or e > after:
                    hold(q, "picks", sk)
                    no_mem += 1
    if no_mem:
        out["notes"].append("%d replay quarters held because their members cannot be read (no marks for their scan)" % no_mem)
    out["no_members"] = no_mem
    out["values"] = cnt
    out["undecided_companies"] = len(undecided)
    return out


def panel_sic(outs):
    """cik -> SIC code from the triage panel of the scan the picks used (None when the panel cannot be read)"""
    try:
        from triage import panel as PN
        scan = max(o["scan"] for o in (outs or {}).values() if o)
        pan = PN.load(scan) or {}
        return {str(c): v.get("sic") for c, v in (pan.get("companies") or {}).items()}
    except Exception:  # noqa: BLE001 - no panel: every company is undecided
        return None


# ------------------------------------------------------------------------------------------------- payload
def marks_members(outs, marks):
    """members_of(screen key, scan) -> the replay's paper portfolio at that scan (rank <= the screen's `held`, or the
    whole list), from the engine's marks (cache/screens/out/marks.json.gz)"""
    def fn(key, d):
        m = ((marks or {}).get(key) or {}).get(d)
        if not m:
            return None
        top = ((outs or {}).get(key) or {}).get("held")
        return sorted(c for c, v in m.items() if not v[0] and not v[1] and v[2] and (not top or v[2] <= top))
    return fn


def build(outs, recs=None, filings=None, holds=None, sic_of=None, marks=None):
    """the feed's payload: screens.run.site_data(outs, recs) + 'feed' (version, made, holds) + 'filings'; the hold of
    A22 item 9 is applied before it is returned"""
    from . import run
    holds = holds if holds is not None else load_holds()
    outs, recs, filings = copy.deepcopy(outs), copy.deepcopy(recs), copy.deepcopy(filings)   # never change what it is given
    d = run.site_data(outs, recs)
    d["filings"] = filings
    if sic_of is None and not holds["released"]:
        sic_of = panel_sic(outs)
    h = apply_hold(d, holds, sic_of, marks_members(outs, marks))
    d["feed"] = {"version": VERSION, "made": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "holds": [h]}
    return d


def status_lines(payload, sizes, kids):
    """counts only: no company, no ticker, no return"""
    L = ["# Investor screens feed (%s), made %s" % (payload["feed"]["version"], payload["feed"]["made"]), "",
         "screens in the feed: %d" % sum(1 for s in payload["screens"].values() if s.get("live"))]
    for k in payload["order"]:
        s = payload["screens"][k]
        lv = s.get("live")
        if not lv:
            L.append("- %s: no picks in this run" % k)
            continue
        cs = lv.get("companies") or []
        q = (lv.get("replay") or {}).get("quarters") or []
        rec = s.get("record") or {}
        L.append("- %s: scan %s, companies %d, passers %d, replay quarters %d (held %d), record snapshots %d, formations %d" % (
            k, lv.get("scan"), len(cs), sum(1 for c in cs if c.get("rank")), len(q), sum(1 for x in q if x.get("held")),
            len(rec.get("snapshots") or []), len(rec.get("formations") or [])))
    for h in payload["feed"]["holds"]:
        L.append("hold (%s; screen %s; returns of periods ending after %s): %s; values held %s; companies undecided %d%s" % (
            h["rule"], h["screen"], h["after"], "RELEASED" if h["released"] else "in force",
            ", ".join("%s %d" % kv for kv in sorted(h["values"].items())) or "0", h["undecided_companies"],
            ("; " + "; ".join(h["notes"])) if h["notes"] else ""))
    fb = payload.get("filings")
    L.append("filings block: %s" % ("none" if fb is None else "%d screens (%s)" % (len(fb), ", ".join(sorted(fb)))))
    hb = payload.get("holders")
    if hb:
        L.append("holders block: %d investors (%d with a book), %d companies" % (
            len(hb.get("investors") or []), sum(1 for i in hb.get("investors") or [] if i.get("period")), len(hb.get("companies") or {})))
        ac = (hb.get("coverage") or {}).get("added")          # holders-0.2.0: the fifth figure of a holding (A23 item 4)
        if isinstance(ac, dict):
            L.append("holders added in the quarter: investors with an earlier book %d; holdings added %d, cut %d, unchanged %d, "
                     "new %d, marked as split %d, without a figure %d" % tuple(int(ac.get(k) or 0) for k in (
                         "investors_with_prev", "added", "cut", "unchanged", "new", "split", "no_figure")))
    L.append("payload bytes: raw %d, gzip %d, sealed %s" % (sizes["raw"], sizes["gzip"],
                                                            ", ".join("%s %d" % kv for kv in sizes["sealed"].items())))
    L.append("sealed to kids: " + ", ".join(kids))
    return L


# ------------------------------------------------------------------------------------------------- command
def _recs_from_ledger(outs, ledger_dir):
    """the record summaries the site would get, worked out on a temporary copy of the ledger (never written back)"""
    from . import run
    pw = os.environ.get("SCREENS_PASSWORD") or ""
    src = os.path.join(ledger_dir, "ledger.bin")
    if not pw or not os.path.exists(src):
        return None
    tmp = tempfile.mkdtemp()
    try:
        shutil.copy(src, os.path.join(tmp, "ledger.bin"))
        return run.record(outs, pw, tmp, old=[os.environ.get("SCREENS_PASSWORD_OLD") or ""])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv):
    from . import run
    from qs.backtest_support import read_json
    args = list(argv)
    if any(a in ("--plain", "--unsealed", "--no-seal") for a in args):
        print("refused: the feed is never written unsealed (the invented demo is in tests/screens_feed_smoke.py)")
        return 2
    if "--out" not in args:
        print("usage: python -m screens.feed --out DIR [--ledger DIR]")
        return 2
    out_dir = args[args.index("--out") + 1]
    ledger = args[args.index("--ledger") + 1] if "--ledger" in args else None
    if not os.path.exists(PUB_FILE):
        print("refused: no standing key screens/data/feed_pub.pem (the feed is never written unsealed)")
        return 2
    pems = [open(PUB_FILE, "rb").read()]
    extra = (os.environ.get("SCREENS_FEED_KEY_B64") or "").strip()
    if extra:
        pems.append(base64.b64decode(extra))
    outs = {m.KEY: read_json(os.path.join(run.OUT, "%s.json.gz" % m.KEY)) for m in run.SCREENS}
    outs = {k: v for k, v in outs.items() if v}
    if not outs:
        print("refused: no picks output in cache/screens/out (run `python -m screens.run picks` first)")
        return 2
    recs = _recs_from_ledger(outs, ledger) if ledger else (read_json(os.path.join(run.OUT, "record.json")) or None)
    fp = os.path.join(run.OUT, "filings.json.gz")     # the 13F comparison of this run (screens/filings.py), if it ran
    filings = read_json(fp) if os.path.exists(fp) else None
    mp = os.path.join(run.OUT, "marks.json.gz")       # the engine's marks: the members of the replay lists (the hold, c)
    marks = read_json(mp) if os.path.exists(mp) else None
    payload = build(outs, recs, filings, marks=marks)
    hp = os.path.join(run.OUT, "holders.json.gz")     # who of the roster holds a company (screens/holders.py), if it ran;
    if os.path.exists(hp):                            # it holds no return, so the hold has nothing to act on in it
        payload["holders"] = read_json(hp)
    raw, gz = _gz(payload)
    boxes = seal(payload, pems)
    kids = [json.loads(b)["kid"] for b in boxes]
    os.makedirs(out_dir, exist_ok=True)
    names = ["feed.bin"] + ["feed_%s.bin" % k for k in kids[1:]]
    for nm, b in zip(names, boxes):
        with open(os.path.join(out_dir, nm), "wb") as f:
            f.write(b)
    sizes = {"raw": len(raw), "gzip": len(gz), "sealed": {nm: len(b) for nm, b in zip(names, boxes)}}
    text = "\n".join(status_lines(payload, sizes, kids)) + "\n"
    with open(os.path.join(out_dir, "status.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

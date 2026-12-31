"""Smoke test of the sealed screens feed (screens/feed.py, screens/feed_open.py; V04_REGISTRATION A22 items 8 and 9).
Invented companies and invented returns only. No network.

  python3 tests/screens_feed_smoke.py              run the checks
  python3 tests/screens_feed_smoke.py --demo DIR   also write an UNSEALED demo payload DIR/payload.json (invented names)
  python3 tests/screens_feed_smoke.py --mutants    run the checks against planted one-line faults of screens/feed.py
"""
import base64
import copy
import gzip
import hashlib
import importlib.util
import io
import json
import os
import random
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["Y10"] = "0.02"
for k in ("SCREENS_FEED_KEY_B64", "SCREENS_VER_ALL", "SCREENS_COUNTS_ONLY"):
    os.environ.pop(k, None)

from cryptography.hazmat.primitives import serialization          # noqa: E402
from cryptography.hazmat.primitives.asymmetric import rsa          # noqa: E402

import screens                                                     # noqa: E402,F401
from screens import kan, run, ver                                  # noqa: E402

if os.environ.get("FEED_UNDER_TEST"):        # a planted-fault copy of screens/feed.py (see --mutants)
    _spec = importlib.util.spec_from_file_location("screens.feed", os.environ["FEED_UNDER_TEST"])
    feed = importlib.util.module_from_spec(_spec)
    sys.modules["screens.feed"] = feed
    _spec.loader.exec_module(feed)
    _D = os.path.join(ROOT, "screens", "data")        # a copy's data paths point at the real data (the copy sits elsewhere)
    feed.HOLDS_FILE, feed.PUB_FILE, feed.SPEC_FILE = (os.path.join(_D, n) for n in ("feed_holds.json", "feed_pub.pem", "verified.json"))
else:
    from screens import feed                                       # noqa: E402

N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise AssertionError(what)


def keypair(bits=3072):
    k = rsa.generate_private_key(public_exponent=65537, key_size=bits)
    priv = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    pub = k.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    der = k.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    return priv, pub, hashlib.sha256(der).hexdigest()[:16]


# ---------------------------------------------------------------------------------- 1. seal and open
P1, U1, K1 = keypair()
P2, U2, K2 = keypair()
obj = {"a": "Invented Co", "n": [1, 2, 3], "x": "\u00e9"}
box = feed.seal(obj, U1)
ok(isinstance(box, bytes), "seal of one key gives bytes")
c = json.loads(box)
ok(set(c) == {"v", "alg", "kid", "key", "nonce", "body"} and c["v"] == 1 and c["alg"] == "RSA-OAEP-256+A256GCM+gzip", "container keys")
ok(c["kid"] == K1 and feed.kid_of(U1) == K1 and len(K1) == 16, "kid = first 16 hex of sha256 of the DER public key")
ok(b"Invented" not in box and b"Invented" not in base64.b64decode(c["body"]), "nothing in clear")
ok(feed.open_container(box, P1) == obj, "round trip")
ok(len(base64.b64decode(c["nonce"])) == 12 and len(base64.b64decode(c["key"])) == 384, "nonce 12 bytes, wrapped key")
try:
    feed.open_container(box, P2)
    ok(False, "a wrong key must fail")
except ValueError as e:
    ok("not the key" in str(e), "a wrong key is named by its kid: %s" % e)
bad = dict(c, kid=K2)                       # a relabelled container: the kid is the associated data
try:
    feed.open_container(json.dumps(bad).encode(), P2)
    ok(False, "a relabelled container must fail")
except Exception:  # noqa: BLE001
    ok(True, "relabel")
two = feed.seal(obj, [U1, U2])
ok(isinstance(two, list) and len(two) == 2, "two keys give two containers")
ok([json.loads(b)["kid"] for b in two] == [K1, K2] and json.loads(two[0])["key"] != json.loads(two[1])["key"], "own key each")
ok(feed.open_container(two[1], P2) == obj and feed.open_container(two[0], P1) == obj, "each opens with its own key")
g = json.loads(two[0])
from cryptography.hazmat.primitives import hashes                      # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding          # noqa: E402
from cryptography.hazmat.primitives.ciphers.aead import AESGCM         # noqa: E402
_k = serialization.load_pem_private_key(P1, None).decrypt(base64.b64decode(g["key"]), padding.OAEP(
    mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
_gzb = AESGCM(_k).decrypt(base64.b64decode(g["nonce"]), base64.b64decode(g["body"]), K1.encode())
ok(_gzb[:2] == b"\x1f\x8b" and gzip.decompress(_gzb) == json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode(),
   "body = gzip of the compact JSON, kid as associated data")
# the opener script (standard library + cryptography)
tmp = tempfile.mkdtemp()
fb, kp, oj = (os.path.join(tmp, n) for n in ("f.bin", "k.pem", "o.json"))
open(fb, "wb").write(box)
open(kp, "wb").write(P1)
r = subprocess.run([sys.executable, os.path.join(ROOT, "screens", "feed_open.py"), fb, kp, oj], capture_output=True, text=True)
ok(r.returncode == 0 and json.load(open(oj, encoding="utf-8")) == obj, "feed_open.py opens " + r.stderr[-200:])
open(kp, "wb").write(P2)
r = subprocess.run([sys.executable, os.path.join(ROOT, "screens", "feed_open.py"), fb, kp, oj + "2"], capture_output=True, text=True)
ok(r.returncode != 0 and not os.path.exists(oj + "2"), "feed_open.py refuses a wrong key")
ok(os.path.samefile(feed.PUB_FILE, os.path.join(ROOT, "screens", "data", "feed_pub.pem")) and len(feed.kid_of(open(feed.PUB_FILE, "rb").read())) == 16, "standing key")
# non-finite numbers become null before sealing (the browser's JSON reader refuses NaN); nothing else changes
nanp = {"a": float("nan"), "b": [float("inf"), -float("inf"), 1.5], "c": {"d": float("nan"), "e": "x"}, "f": 2, "g": True}
ok(feed.open_container(feed.seal(nanp, U1), P1) == {"a": None, "b": [None, None, 1.5], "c": {"d": None, "e": "x"}, "f": 2,
                                                   "g": True}, "NaN and Infinity -> null")
ok(feed.clean(obj) == obj, "clean leaves finite values")
try:
    json.dumps({"x": float("nan")}, allow_nan=False)
    ok(False, "encoder must refuse")
except ValueError:
    ok(True, "the encoder used refuses a non-finite number")
# keys under 3,072 bits are refused; a container with an AES-128 key or another alg does not open
_P3, _U3, _K3 = keypair(2048)
try:
    feed.seal(obj, _U3)
    ok(False, "a 2,048-bit key must be refused")
except ValueError:
    ok(True, "small key refused")
from cryptography.hazmat.primitives import hashes as _h                 # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding as _pd    # noqa: E402
from cryptography.hazmat.primitives.ciphers.aead import AESGCM as _A    # noqa: E402
_k16, _n = _A.generate_key(bit_length=128), os.urandom(12)
_c16 = dict(c, key=base64.b64encode(serialization.load_pem_public_key(U1).encrypt(_k16, _pd.OAEP(
    mgf=_pd.MGF1(_h.SHA256()), algorithm=_h.SHA256(), label=None))).decode(), nonce=base64.b64encode(_n).decode(),
    body=base64.b64encode(_A(_k16).encrypt(_n, gzip.compress(b'{"a":1}'), K1.encode())).decode())
for _bad in (_c16, dict(c, alg="RSA-OAEP-256+A128GCM+gzip"), dict(c, v=2)):
    try:
        feed.open_container(json.dumps(_bad).encode(), P1)
        ok(False, "must refuse: %s" % _bad.get("alg"))
    except ValueError:
        ok(True, "refused")
ok(feed.clean((float("nan"), 1, [float("inf")])) == [None, 1, [None]] and feed.clean({"t": (float("nan"),)}) == {"t": [None]}, "NaN in a tuple")
os.chmod(fb, 0o644)
open(kp, "wb").write(P1)
r = subprocess.run([sys.executable, os.path.join(ROOT, "screens", "feed_open.py"), fb, kp, oj + "3"], capture_output=True, text=True)
ok(r.returncode == 0 and (os.stat(oj + "3").st_mode & 0o777) == 0o600, "the opened payload is written owner-only")
print("seal and open: round trip, wrong key, relabel, two keys, kid rule, opener script: OK")

# ---------------------------------------------------------------------------------- 2. invented outputs
VZ = [m for m in run.SCREENS if m.KEY == "v_zla"]
ok(VZ and VZ[0].sector["mode"] == "focus", "v_zla runs and has a focus field")
IN_SIC = VZ[0].ranges[0][0]                 # a code inside v_zla's field, taken from the screen itself
OUT_SIC = 2080                              # beverages: outside it
ok(VZ[0].sector_fail(IN_SIC) is None and VZ[0].sector_fail(OUT_SIC) is not None, "field codes")
SIC = {"9001": IN_SIC, "9002": OUT_SIC, "9003": None}


def out_for(mod, quarters, scan="2027-01-29"):
    o = {k: None for k in run.LIVE_KEYS}
    o.update(key=mod.KEY, engine=mod.VERSION, recipe=mod.RECIPE, recipe_sha=mod.RECIPE_SHA, asof="2027-01-30", y10=0.04,
             first_formation=mod.FIRST_FORMATION, scan=scan, rules=list(mod.RULES), n_universe=3, n_eligible=3, n_pass=1,
             companies=[{"c": "9001", "t": "INVA", "n": "Invented Alpha", "rank": 1, "px": 10.0, "f": "1" * len(mod.RULES)},
                        {"c": "9002", "t": "INVB", "n": "Invented Beta", "rank": None, "f": "0" * len(mod.RULES)},
                        {"c": "9003", "t": "INVC", "n": "Invented Gamma", "rank": None, "f": "0" * len(mod.RULES)}])
    o["replay"] = {"quarters": copy.deepcopy(quarters), "lists": {}, "note": "invented"}
    return o


Q = [{"from": "2026-06-30", "to": "2026-09-30", "through": "2026-09-30", "complete": True, "live": False, "n": 3, "n_elig": 9,
      "picks": 0.011, "univ": 0.012, "spy": 0.013},                                    # ends before: stays
     {"from": "2026-09-30", "to": "2026-12-31", "through": "2026-12-31", "complete": True, "live": False, "n": 3, "n_elig": 9,
      "picks": 0.021, "univ": 0.022, "spy": 0.023},                                    # ends on the day: stays
     {"from": "2026-12-31", "to": None, "through": "2027-01-29", "complete": False, "live": True, "n": 3, "n_elig": 9,
      "picks": 0.031, "univ": 0.032, "spy": 0.033},                                    # ends after: held
     {"from": "2027-01-29", "to": None, "through": None, "complete": False, "live": True, "n": 3, "n_elig": 9,
      "picks": None, "univ": None, "spy": None}]                                       # no return yet
OUTS = {m.KEY: out_for(m, Q) for m in run.SCREENS}
CO = lambda cik, to, v: {"c": cik, "to": to, "ret": v}                                 # noqa: E731
RECS = {m.KEY: {"changes": None, "snapshots": [{"scan": "2027-01-29", "n": 1}], "formations": [], "earlier": []}
        for m in run.SCREENS}
RECS["v_zla"]["perf"] = [{"to": "2027-02-26", "ret": 0.05}, {"to": "2026-11-30", "ret": 0.06}, {"ret": 0.07}]
OTHER = [k for k in OUTS if k != "v_zla"][0]
RECS[OTHER]["perf"] = [CO("9001", "2027-02-26", 0.1), CO("9002", "2027-02-26", 0.2), CO("9003", "2027-02-26", 0.3),
                       CO("9001", "2026-12-31", 0.4), {"c": "9001", "ret": 0.5}]
FIL = {OTHER: {"lists": [CO("9001", "2027-03-31", 0.6), CO("9002", "2027-03-31", 0.7)]},
       "v_zla": {"B": [{"to": "2027-03-31", "ret": 0.8}, {"to": "2026-12-31", "ret": 0.9}]}}
HOLD = {"rule": "desk registration 24.6", "screen": "v_zla", "after": "2026-12-31", "released": False}
REL = dict(HOLD, released=True)
ok(feed.load_holds() == HOLD, "the committed hold file")


def norm(p):
    p = copy.deepcopy(p)
    p.pop("feed", None)
    p.pop("filings", None)
    p["updated"] = "-"
    return p


# site_data is unchanged: released, the payload minus feed and filings is site_data itself
pr = feed.build(copy.deepcopy(OUTS), copy.deepcopy(RECS), None, REL, SIC)
ok(norm(pr) == norm(run.site_data(copy.deepcopy(OUTS), copy.deepcopy(RECS))), "payload = site_data + feed + filings")
ok(pr["filings"] is None and pr["feed"]["version"] == "feed-1.0.3" and pr["feed"]["holds"][0]["released"] is True, "feed key")
ok(set(pr) == set(run.site_data(OUTS, RECS)) | {"feed", "filings"}, "keys")
ok(pr["feed"]["holds"][0]["values"] == {}, "released: nothing held")
# nothing to hold (every period ends on or before the day): the same as site_data
QE = [q for q in Q[:2]]
OE = {m.KEY: out_for(m, QE) for m in run.SCREENS}
pe = feed.build(copy.deepcopy(OE), None, None, HOLD, SIC)
ok(norm(pe) == norm(run.site_data(copy.deepcopy(OE), None)) and pe["feed"]["holds"][0]["values"] == {}, "nothing to hold")
# with no SIC map and no panel, the other screens' company returns are all held
print("payload = site_data plus the two keys; released and empty holds change nothing: OK")

# ---------------------------------------------------------------------------------- 3. the hold
# marks in which every replay list holds a company outside the field (9002): no replay quarter is held by part (c)
MK_OUT = {k: {q["from"]: {"9002": [0, [], 1]} for q in Q} for k in OUTS}
ph = feed.build(copy.deepcopy(OUTS), copy.deepcopy(RECS), copy.deepcopy(FIL), HOLD, SIC, marks=MK_OUT)
want = copy.deepcopy(feed.build(copy.deepcopy(OUTS), copy.deepcopy(RECS), copy.deepcopy(FIL), REL, SIC, marks=MK_OUT))
zq = want["screens"]["v_zla"]["live"]["replay"]["quarters"][2]
zq.update(picks=None, univ=None, spy=None, held=True)
want["screens"]["v_zla"]["record"]["perf"][0].update(ret=None, held=True)
want["screens"]["v_zla"]["record"]["perf"][2].update(ret=None, held=True)              # no period end: held
ot = want["screens"][OTHER]["record"]["perf"]
for i in (0, 2, 4):                          # in the field after the day; undecided (no SIC); no period end
    ot[i].update(ret=None, held=True)
want["filings"][OTHER]["lists"][0].update(ret=None, held=True)
want["filings"]["v_zla"]["B"][0].update(ret=None, held=True)
ok(norm(ph) == norm(want), "exactly these values are held")
ok(ph["filings"] == want["filings"], "filings block: exactly these held")
for k in OUTS:                               # the other screens' list returns (not v_zla) stay as they are
    if k != "v_zla":
        ok(ph["screens"][k]["live"]["replay"]["quarters"][2]["picks"] == 0.031, "other screen's list return stays")
h = ph["feed"]["holds"][0]
ok(h["values"] == {"v_zla": 3 + 2 + 1, OTHER: 4} and h["undecided_companies"] == 1, h)
ok(h["rule"] == "desk registration 24.6" and h["after"] == "2026-12-31" and h["released"] is False, "hold entry")
# the end keys in their order (through before to), booleans are no returns, notes and status carry no company id
pk = {"screens": {"v_zla": {"x": [{"picks": 0.1, "through": "2026-12-31", "to": "2027-03-31"},
                                  {"ret": True, "to": "2027-03-31"}, {"univ": 0.2, "to": "2026-12-31", "end": "2027-02-01"}]}}}
hk = feed.apply_hold(pk, HOLD, SIC)
ok(pk["screens"]["v_zla"]["x"][0]["picks"] == 0.1 and pk["screens"]["v_zla"]["x"][1]["ret"] is True
   and pk["screens"]["v_zla"]["x"][2]["univ"] == 0.2 and hk["values"] == {}, pk)
ok(not any(c_ in json.dumps(h) for c_ in SIC), "no company id in the hold entry")
# (c) list returns whose members are all in the field (or undecided): lists of one, two and three members
pl = {"screens": {}, "filings": {OTHER: {"lists": {"B": [
    {"to": "2027-03-31", "ret": 0.1, "members": ["9001"]},                      # one company in the field: held
    {"to": "2027-03-31", "ret": 0.2, "members": ["9001", "9003"]},              # in the field + undecided: held
    {"to": "2027-03-31", "ret": 0.3, "members": ["9001", "9002", "9003"]},      # one outside: stays
    {"to": "2026-12-31", "ret": 0.4, "members": ["9001"]},                      # ends on the day: stays
    {"to": "2027-03-31", "ret": 0.5, "members": ["9002"]},                      # outside: stays
    {"to": "2027-03-31", "ret": None, "members": []}]}}}}
hl_ = feed.apply_hold(pl, HOLD, SIC)
ok([x["ret"] for x in pl["filings"][OTHER]["lists"]["B"]] == [None, None, 0.3, 0.4, 0.5, None] and hl_["values"] == {OTHER: 2}, pl)
# the replay quarters of any screen through the engine's marks
MK = {OTHER: {"2026-12-31": {"9001": [0, [], 1], "9002": [0, ["x"], None]}, "2026-09-30": {"9001": [0, [], 1], "9002": [0, [], 2]}}}
pm = feed.build(copy.deepcopy(OUTS), None, None, HOLD, SIC, marks=MK)
qq = pm["screens"][OTHER]["live"]["replay"]["quarters"]
ok(qq[2]["picks"] is None and qq[2]["held"] and qq[1]["picks"] == 0.021 and qq[0]["picks"] == 0.011, qq[:3])
ok(pm["feed"]["holds"][0]["values"].get(OTHER) == 1 and qq[2]["univ"] == 0.032 and qq[2]["spy"] == 0.033, pm["feed"]["holds"][0])
MK[OTHER]["2026-12-31"]["9002"] = [0, [], 2]                                     # a member outside the field: the list stays
pm2 = feed.build(copy.deepcopy(OUTS), None, None, HOLD, SIC, marks=MK)
ok(pm2["screens"][OTHER]["live"]["replay"]["quarters"][2]["picks"] == 0.031, "mixed list stays")
_oh = copy.deepcopy(OUTS)
_oh[OTHER]["held"] = 1                                                           # the paper portfolio = the first one
pm3 = feed.build(_oh, None, None, HOLD, SIC, marks=MK)
ok(pm3["screens"][OTHER]["live"]["replay"]["quarters"][2]["picks"] is None, "members = the replay's own portfolio (held)")
_o = copy.deepcopy(OUTS)
_r = copy.deepcopy(RECS)
_f = copy.deepcopy(FIL)
feed.build(_o, _r, _f, HOLD, SIC, marks=MK)
ok(_o == OUTS and _r == RECS and _f == FIL, "build changes nothing it is given")
ok(feed.field_test("v_hoh") is None, "an exclusion screen has no field")
# the panel of the picks' newest scan
import triage.panel as _TP                                                      # noqa: E402
_seen, _ld = [], _TP.load
_TP.load = lambda s_: (_seen.append(s_) or {"companies": {"1": {"sic": "3674"}}})
ok(feed.panel_sic({"a": {"scan": "2026-10-30"}, "b": {"scan": "2026-11-30"}}) == {"1": "3674"} and _seen == ["2026-11-30"], _seen)
_TP.load = _ld
# F2: an industry code missing in any form cannot be decided: single returns and lists of one and two are held
ok(all(not feed.sic_known(x) for x in (None, "", "  ", 0, "0", "0000", "abc", "36x4")) and feed.sic_known("3674") and feed.sic_known(7372), "codes")
for miss in (None, "", "  ", 0, "0000", "abc"):
    sm = {"9001": IN_SIC, "9002": OUT_SIC, "9005": miss}
    pf = {"screens": {}, "filings": {OTHER: {"x": [{"c": "9005", "to": "2027-03-31", "ret": 0.1},
                                                  {"to": "2027-03-31", "ret": 0.2, "members": ["9005"]},
                                                  {"to": "2027-03-31", "ret": 0.3, "members": ["9005", "9001"]},
                                                  {"to": "2027-03-31", "ret": 0.4, "members": ["9005", "9002"]},
                                                  {"c": "9005", "to": "2026-12-31", "ret": 0.5}]}}}
    hf = feed.apply_hold(pf, HOLD, sm)
    ok([x["ret"] for x in pf["filings"][OTHER]["x"]] == [None, None, None, 0.4, 0.5] and hf["undecided_companies"] == 1,
       "missing code %r: %s" % (miss, pf))
# F4: replay quarters whose members cannot be read (no marks file; the quarter's scan not in it) are held when they end
# after the day; quarters that end on or before it never are
p0_ = feed.build(copy.deepcopy(OUTS), None, None, HOLD, SIC)                     # no marks at all
for k in OUTS:
    qk = p0_["screens"][k]["live"]["replay"]["quarters"]
    ok(qk[2]["picks"] is None and qk[2]["held"] and qk[0]["picks"] == 0.011 and qk[1]["picks"] == 0.021 and (k == "v_zla" or qk[2]["univ"] == 0.032), k)
ok(p0_["feed"]["holds"][0]["no_members"] == len(OUTS) - 1 and "%d replay quarters held because" % (len(OUTS) - 1) in p0_["feed"]["holds"][0]["notes"][0],
   p0_["feed"]["holds"][0])
mk_part = {k: {"2026-06-30": {"9002": [0, [], 1]}, "2026-09-30": {"9002": [0, [], 1]}} for k in OUTS}   # 2026-12-31 not in it
p1_ = feed.build(copy.deepcopy(OUTS), None, None, HOLD, SIC, marks=mk_part)
ok(all(p1_["screens"][k]["live"]["replay"]["quarters"][2]["picks"] is None for k in OUTS) and p1_["feed"]["holds"][0]["no_members"] == len(OUTS) - 1, "scan missing (v_zla held by part a)")
p2_ = feed.build(copy.deepcopy(OUTS), None, None, HOLD, SIC, marks=MK_OUT)
ok(p2_["feed"]["holds"][0]["no_members"] == 0 and p2_["feed"]["holds"][0]["notes"] == [], p2_["feed"]["holds"][0])
ok(feed.build(copy.deepcopy(OUTS), None, None, REL, SIC)["feed"]["holds"][0]["no_members"] == 0, "released")
# the seal draws a fresh key and nonce each time
_b1, _b2 = json.loads(feed.seal(obj, U1)), json.loads(feed.seal(obj, U1))
ok(_b1["nonce"] != _b2["nonce"] and _b1["key"] != _b2["key"] and _b1["body"] != _b2["body"], "fresh nonce and key")
# no SIC known at all: every single company's later return is held, and counted as undecided
pn = feed.build(copy.deepcopy(OUTS), copy.deepcopy(RECS), copy.deepcopy(FIL), HOLD, {})
ok(pn["screens"][OTHER]["record"]["perf"][1]["ret"] is None and pn["filings"][OTHER]["lists"][1]["ret"] is None, "undecided held")
ok(pn["screens"][OTHER]["record"]["perf"][3]["ret"] == 0.4 and pn["feed"]["holds"][0]["undecided_companies"] == 3, "before stays")
# a callable SIC look-up works the same as a map
pc_ = feed.build(copy.deepcopy(OUTS), copy.deepcopy(RECS), copy.deepcopy(FIL), HOLD, lambda c: SIC.get(c), marks=MK_OUT)
ok(norm(pc_) == norm(ph), "callable SIC look-up")
# the field test is the screen's own
ft = feed.field_test("v_zla")
ok(ft(IN_SIC) is True and ft(OUT_SIC) is False and ft(None) is False and ft(3674) is True and ft(7372) is False, "field test")
ok(feed.field_test("v_nyg") is None and feed.field_test("nope") is None, "no field: undecided")
# a broken or incomplete hold file stops the feed
bf = os.path.join(tmp, "holds.json")
open(bf, "w").write(json.dumps({"rule": "x", "screen": "v_zla", "after": "2026-12-31"}))
for content in (json.dumps({"rule": "x", "screen": "v_zla", "after": "2026-12-31"}),
                json.dumps(dict(HOLD, released="no")), "{not json"):
    open(bf, "w").write(content)
    try:
        feed.load_holds(bf)
        ok(False, "a broken hold file must stop the feed")
    except (ValueError, KeyError):
        ok(True, "broken hold file")
print("the hold of A22 item 9: v_zla's later list returns, later returns of companies in its field or undecided, "
      "nothing else (%d held, %d undecided company): OK" % (sum(h["values"].values()), h["undecided_companies"]))

# ---------------------------------------------------------------------------------- 4. the command
oud = os.path.join(tmp, "out")
os.makedirs(oud)
_OUT, _PUB, _ps = run.OUT, feed.PUB_FILE, feed.panel_sic
run.OUT = os.path.join(tmp, "picks")
os.makedirs(run.OUT)
from qs.backtest_support import write_json    # noqa: E402
write_json(os.path.join(run.OUT, "record.json"), RECS)
feed.panel_sic = lambda outs: SIC
with redirect_stdout(io.StringIO()) as so:
    rc = feed.main(["--out", oud])
ok(rc != 0 and os.listdir(oud) == [] and "no picks" in so.getvalue(), "refuses without picks output")
for k, o in OUTS.items():
    write_json(os.path.join(run.OUT, "%s.json.gz" % k), o)
for flag in ("--plain", "--unsealed", "--no-seal"):
    with redirect_stdout(io.StringIO()) as so:
        rc = feed.main(["--out", oud, flag])
    ok(rc != 0 and os.listdir(oud) == [] and "refused" in so.getvalue(), "refuses unsealed " + flag)
feed.PUB_FILE = os.path.join(tmp, "missing.pem")
with redirect_stdout(io.StringIO()):
    rc = feed.main(["--out", oud])
ok(rc != 0 and os.listdir(oud) == [], "refuses without the standing key")
feed.PUB_FILE = _PUB
write_json(os.path.join(run.OUT, "filings.json.gz"), FIL)                  # the 13F block of this run
os.environ["SCREENS_FEED_KEY_B64"] = base64.b64encode(U2).decode()
with redirect_stdout(io.StringIO()) as so:
    rc = feed.main(["--out", oud])
del os.environ["SCREENS_FEED_KEY_B64"]
ok(rc == 0 and sorted(os.listdir(oud)) == sorted(["feed.bin", "feed_%s.bin" % K2, "status.md"]), sorted(os.listdir(oud)))
std = json.loads(open(os.path.join(oud, "feed.bin"), "rb").read())
ok(std["kid"] == feed.kid_of(open(_PUB, "rb").read()), "feed.bin sealed to the standing key")
got = feed.open_container(open(os.path.join(oud, "feed_%s.bin" % K2), "rb").read(), P2)
ok(got["screens"]["v_zla"]["live"]["replay"]["quarters"][2]["picks"] is None, "the hold is applied in the command")
ok(got["screens"]["v_zla"]["record"]["perf"][1]["ret"] == 0.06, "record summaries carried")
ok(got["filings"]["v_zla"]["B"][0]["ret"] is None and got["filings"]["v_zla"]["B"][1]["ret"] == 0.9, "13F block carried, held")
_want = norm(feed.clean(feed.build(copy.deepcopy(OUTS), copy.deepcopy(RECS), copy.deepcopy(FIL), HOLD, SIC)))   # history.json holds NaN
_g = norm(got)
ok(_g == _want, "command payload = build: " + str([(k, [kk for kk in _want["screens"][k] if _want["screens"][k][kk] != _g["screens"][k].get(kk)]) for k in _want["screens"] if _want["screens"][k] != _g["screens"][k]]))
st = open(os.path.join(oud, "status.md"), encoding="utf-8").read()
for bad_ in ("Invented", "INVA", "INVB", "0.031", "0.05", "0.1", "3.1%", "9001", "9002"):
    ok(bad_ not in st.replace(feed.VERSION, ""), "status holds no name, ticker or return: " + bad_)
ok("filings block: 2 screens" in st and "passers 1" in st and "replay quarters 4 (held 1)" in st and K2 in st and "payload bytes: raw" in st, st[:400])
ok("%s 5, " % OTHER in st and "v_zla 6" in st and "%d replay quarters held because their members cannot be read" % (len(run.SCREENS) - 1) in st, "status counts held values: " + [l for l in st.splitlines() if l.startswith("hold")][0])
# the holders block is passed on as it is; its counts of what was added in the quarter reach the status (feed-1.0.3)
_hb = {"investors": [{"period": "2026-09-30"}, {"period": None}], "companies": {"9001": [[0, 0.031, 31.0, 3.0, 0.01]]},
       "coverage": {"added": {"investors_with_prev": 1, "added": 2, "cut": 3, "unchanged": 4, "new": 5, "split": 6, "no_figure": 7}}}
_hs = "\n".join(feed.status_lines({"feed": {"version": feed.VERSION, "made": "x", "holds": []}, "screens": {}, "order": [], "filings": None,
                                    "holders": _hb}, {"raw": 1, "gzip": 1, "sealed": {}}, []))
ok("holders block: 2 investors (1 with a book), 1 companies" in _hs and "holders added in the quarter: investors with an earlier book 1; "
   "holdings added 2, cut 3, unchanged 4, new 5, marked as split 6, without a figure 7" in _hs and "9001" not in _hs and "0.031" not in _hs, _hs)
_hb["coverage"] = {}
ok("holders added" not in "\n".join(feed.status_lines({"feed": {"version": feed.VERSION, "made": "x", "holds": []}, "screens": {}, "order": [],
                                                       "filings": None, "holders": _hb}, {"raw": 1, "gzip": 1, "sealed": {}}, [])), "an older block: no line")
write_json(os.path.join(run.OUT, "marks.json.gz"), {OTHER: {"2026-12-31": {"9001": [0, [], 1], "9002": [0, [], 2]}}})
oud2 = os.path.join(tmp, "out2")
os.environ["SCREENS_FEED_KEY_B64"] = base64.b64encode(U2).decode()
with redirect_stdout(io.StringIO()):
    feed.main(["--out", oud2])
del os.environ["SCREENS_FEED_KEY_B64"]
os.remove(os.path.join(run.OUT, "marks.json.gz"))
g2 = feed.open_container(open(os.path.join(oud2, "feed_%s.bin" % K2), "rb").read(), P2)
ok(g2["screens"][OTHER]["live"]["replay"]["quarters"][2]["picks"] == 0.031, "the command reads the engine's marks (a mixed list stays)")
# the rehearsal path: summaries from a COPY of the ledger, the ledger untouched
led = os.path.join(tmp, "ledger")
os.makedirs(led)
os.environ["SCREENS_PASSWORD"] = "pw-feed"
r0 = run.record(copy.deepcopy(OUTS), "pw-feed", led)
before = open(os.path.join(led, "ledger.bin"), "rb").read()
o9 = copy.deepcopy(OUTS)
for o in o9.values():
    o["scan"] = "2027-02-26"
    o["asof"] = "2027-02-27"
for k, o in o9.items():
    write_json(os.path.join(run.OUT, "%s.json.gz" % k), o)
with redirect_stdout(io.StringIO()):
    rc = feed.main(["--out", oud, "--ledger", led])
ok(rc == 0 and open(os.path.join(led, "ledger.bin"), "rb").read() == before and os.listdir(led) == ["ledger.bin"], "ledger untouched")
led2 = os.path.join(tmp, "ledger_old")                  # sealed under an earlier password: opened with SCREENS_PASSWORD_OLD
os.makedirs(led2)
run.record(copy.deepcopy(OUTS), "pw-old", led2)
before2 = open(os.path.join(led2, "ledger.bin"), "rb").read()
os.environ["SCREENS_PASSWORD_OLD"] = "pw-old"
with redirect_stdout(io.StringIO()):
    rs = feed._recs_from_ledger(o9, led2)
ok(rs and rs["v_zla"]["snapshots"][0]["scan"] == "2027-01-29" and len(rs["v_zla"]["snapshots"]) == 2, rs and rs["v_zla"])
ok(open(os.path.join(led2, "ledger.bin"), "rb").read() == before2, "old-password ledger untouched")
del os.environ["SCREENS_PASSWORD_OLD"]
del os.environ["SCREENS_PASSWORD"]
run.OUT, feed.panel_sic = _OUT, _ps
print("command: sealed to the standing key and to SCREENS_FEED_KEY_B64, refuses unsealed or keyless, status counts "
      "only, ledger copy never written back: OK")

# ---------------------------------------------------------------------------------- 5. run.py: only the sub-command
src = open(os.path.join(ROOT, "screens", "run.py"), encoding="utf-8").read()
ok(run.VERSION == "screens-1.3.0" and 'if step == "feed"' in src, "run.py version and sub-command")
print("SCREENS FEED SMOKE OK (%d checks)" % N[0])


# ---------------------------------------------------------------------------------- 6. demo payload (optional)
def demo(dest):
    rng = random.Random(11)
    A = ["North", "Harbor", "Summit", "Cedar", "Atlas", "Pioneer", "Granite", "Lakeside", "Meridian", "Sterling", "Beacon",
         "Crest", "Evergreen", "Falcon", "Keystone", "Liberty", "Monarch", "Orchard", "Prairie", "Redwood"]
    B = ["Data", "Payments", "Software", "Ratings", "Logistics", "Brands", "Foods", "Tools", "Systems", "Networks",
         "Analytics", "Supply", "Controls", "Media", "Holdings", "Services", "Retail", "Devices", "Energy", "Bank"]
    sics = [7372] * 14 + [7389] * 6 + [7320, 5399, 2080, 3561, 5090, 4213, 3674, 5651, 1531, 7374, 6282, 3559] * 3 + \
        [3674] * 10 + [3570, 3661, 3825, 5065] * 3 + [2834] * 6 + [6022] * 5 + [6331] * 4 + [1311] * 4 + [4911] * 3 + \
        [3571] * 3 + [6798] * 3
    base_rows = []
    for i in range(1500):
        good = rng.random() < 0.2
        mc = 10 ** rng.uniform(9.6, 12.3)
        m = {"fy": 2025, "fy_end": "2025-12-31", "stale": False, "notes": [],
             "yrs": 19 if good else rng.choice([19, 18, 15, 12, 8, 4]), "loss": 0 if good or rng.random() < 0.6 else 2,
             "g_rev": rng.gauss(0.13 if good else 0.07, 0.05), "g_eps": rng.gauss(0.19 if good else 0.09, 0.08),
             "d_opm": rng.gauss(0.03, 0.04), "capex": abs(rng.gauss(0.02 if good else 0.05, 0.03)),
             "acq": abs(rng.gauss(0.15, 0.2)), "acq_prev": abs(rng.gauss(0.15, 0.2))}
        m["fcf"] = mc * rng.gauss(0.055 if good else 0.035, 0.025)
        rev = mc * rng.uniform(0.1, 0.8)
        op = rev * rng.gauss(0.18, 0.1)
        m.update(op_t=op, ni_t=op * 0.75, fcf_t=m["fcf"], rev_t=rev, equity=mc * rng.uniform(0.1, 0.7),
                 nd=mc * rng.gauss(0.1, 0.15), roc=rng.gauss(0.2, 0.15), fcfm=m["fcf"] / rev, gr3=rng.gauss(0.08, 0.08),
                 g02=rng.gauss(0.1, 0.1), dopm=rng.gauss(0.0, 0.04), s01=rng.choice([0, 0, 0, 1, 2, 4]),
                 s02=abs(rng.gauss(0.04, 0.03)), c01=abs(rng.gauss(0.05, 0.04)), c04q=rng.gauss(0.99, 0.05),
                 b01=rng.gauss(1.0, 1.5), sg=rng.gauss(0.08, 0.1), opm=op / rev)
        base_rows.append({"cik": str(100000 + i), "tk": "%s%s" % (rng.choice("ABCDEFGHJKLMNPRSTVW"), "".join(
            rng.choice("ABCDEFGHIKLMNOPRSTUVXY") for _ in range(rng.choice([2, 3])))),
            "nm": "%s %s %s" % (rng.choice(A), rng.choice(B), rng.choice(["Inc", "Corp", "Co", "Group"])),
            "sic": rng.choice(sics), "mc": mc, "px": round(rng.uniform(12, 600), 2), "dd": -abs(rng.gauss(0.12, 0.1)),
            "adv": 5e7, "m": m})
    scans = ["2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30", "2026-12-31"]
    outs, recs = {}, {}
    for mod in run.SCREENS:
        rows = [dict(r, m=dict(r["m"], notes=[])) for r in base_rows]
        ctx = {"y10": 0.0412}
        if mod is kan:
            med = kan.screen(rows, 0.0412)
        else:
            med = mod.screen(rows, ctx)
        ctx["med"] = med
        elig = [r for r in rows if not r["house"]]
        ps = [r for r in rows if r["pass"]]
        top = getattr(mod, "PORTFOLIO_N", None)
        qs = []
        for i, d in enumerate(scans):
            nxt = scans[i + 1] if i + 1 < len(scans) else None
            qs.append({"from": d, "to": nxt, "through": nxt or "2027-01-29", "complete": bool(nxt), "live": d >= "2026-12-24",
                       "n": min(len(ps), top or len(ps)), "n_elig": len(elig), "picks": round(rng.gauss(0.03, 0.06), 4),
                       "univ": round(rng.gauss(0.025, 0.05), 4), "spy": round(rng.gauss(0.028, 0.05), 4)})
        o = {"key": mod.KEY, "engine": mod.VERSION, "recipe": mod.RECIPE, "recipe_sha": mod.RECIPE_SHA, "scan": "2027-01-29",
             "price_day": "2027-01-29", "asof": "2027-01-30", "y10": 0.0412, "y10_day": "2027-01-29",
             "n_universe": len(rows), "n_eligible": len(elig), "n_pass": len(ps),
             "rule_pass": {k: sum(1 for r in elig if r["f"][k]) for k in mod.RULES},
             "medians": {k: (None if v is None else round(v, 4)) for k, v in med.items()}, "rules": list(mod.RULES),
             "first_formation": mod.FIRST_FORMATION, "top_n": mod.TOP_N, "top_note": mod.TOP_NOTE, "score": mod.SCORE,
             "orders": mod.ORDERS, "universe_note": mod.UNIVERSE_NOTE, "miss_keys": list(mod.MISS_KEYS),
             "diag": ctx.get("diag"), "held": top, "companies": [run.company_row(r, mod, ctx) for r in rows],
             "replay": {"quarters": qs, "lists": {}, "note": "invented numbers for the demo"}}
        outs[mod.KEY] = o
        rk = sorted((r for r in rows if r["rank"]), key=lambda r: r["rank"])
        recs[mod.KEY] = {"changes": {"since": "2027-01-15", "new": [r["tk"] for r in rk[:2]], "dropped": [rows[0]["tk"]]},
                         "snapshots": [{"scan": "2027-01-15", "n": len(ps) - 1}, {"scan": "2027-01-29", "n": len(ps)}],
                         "earlier": [], "formations": [{"scan": "2026-12-31", "sealed": "2027-01-05", "n": len(ps)}]}
    sic_of = {r["cik"]: r["sic"] for r in base_rows}
    # an invented 13F comparison for every screen (screens/filings.py screen_block on invented filings)
    from screens import filings as FL
    qsc = ["2026-03-31", "2026-06-30", "2026-09-30"]
    allsc = ["2026-03-31", "2026-04-15", "2026-05-15", "2026-06-30", "2026-07-15", "2026-08-14", "2026-09-30",
             "2026-10-15", "2026-11-13", "2026-11-30"]
    prets = {sc: {r["cik"]: [rng.gauss(0.01, 0.06)] for r in base_rows} for sc in allsc[:-1]}
    info = {r["cik"]: {"t": r["tk"], "n": r["nm"], "sector": run.base.sector_of(r["sic"])} for r in base_rows}
    fil = {}
    for mod in run.SCREENS:
        rows = [dict(r, m=dict(r["m"], notes=[])) for r in base_rows]
        (kan.screen(rows, 0.0412) if mod is kan else mod.screen(rows, {}))
        mk = {sc: {r["cik"]: [int(bool(r["house"])), [] if r["pass"] else list(r["fails"]), r["rank"]] for r in rows} for sc in qsc}
        pool = [r["cik"] for r in rows if r["pass"]][:8] + [r["cik"] for r in rng.sample(rows, 30)]
        bk, held = {}, list(pool[:12])
        for i, (per, fd) in enumerate([("2026-03-31", "2026-05-14"), ("2026-06-30", "2026-08-13"), ("2026-09-30", "2026-11-13")]):
            held = held[2:] + pool[12 + 4 * i:16 + 4 * i]
            bk[per] = {"filed": fd, "accn": "demo-%d" % i, "amended": 0,
                       "rows": [("C" + c, info[c]["n"].upper(), rng.uniform(2e7, 4e8), rng.uniform(1e5, 5e6)) for c in held]
                       + [("ZZDEMO%03d" % i, "INVENTED FUND ETF", 3e7, 1e5)]}
        cm = {"C" + c: c for c in pool}
        blk = FL.screen_block({"investor": "Invented investor of %s" % mod.KEY, "firm_wide": mod.KEY == "v_nyg"},
                              [{"name": "Invented Filer LLC", "sec_name": "INVENTED FILER LLC", "cik": "0", "status": "resolved",
                                "why": None, "periods": sorted(bk), "listed": 3, "read": 3}],
                              bk, cm, mk, outs[mod.KEY], allsc, lambda sc: prets.get(sc, {}), info, lambda cu: "")
        fil[mod.KEY] = blk
    p = feed.build(outs, recs, fil, None, sic_of)
    p["demo"] = "INVENTED companies and returns, unsealed, for building the artifact page only"
    os.makedirs(dest, exist_ok=True)
    with open(os.path.join(dest, "payload.json"), "w", encoding="utf-8") as f:
        json.dump(feed.clean(p), f, ensure_ascii=False, allow_nan=False)
    print("demo payload (invented, UNSEALED) -> %s/payload.json: %d screens, %d filings blocks, %d bytes" % (
        dest, len(outs), len(p["filings"] or {}), os.path.getsize(os.path.join(dest, "payload.json"))))


if "--demo" in sys.argv:
    demo(sys.argv[sys.argv.index("--demo") + 1])


# ---------------------------------------------------------------------------------- 7. planted faults (optional)
MUTANTS = [
    ('return hashlib.sha256(der).hexdigest()[:16]', 'return hashlib.sha256(der).hexdigest()[:15]'),          # kid length
    ('return hashlib.sha256(der).hexdigest()[:16]', 'return hashlib.sha1(der).hexdigest()[:16]'),            # kid hash
    ('body = AESGCM(key).encrypt(nonce, gz, kid.encode("ascii"))', 'body = AESGCM(key).encrypt(nonce, gz, None)'),   # no AAD
    ('    return raw, gzip.compress(raw, mtime=0)', '    return raw, raw'),                                  # no gzip
    ('    return [_seal_one(gz, p) for p in pub_pems]', '    return [_seal_one(gz, pub_pems[0]) for p in pub_pems]'),  # one key
    ('    if kid_of(key.public_key()) != c["kid"]:', '    if False:'),                                      # kid not checked
    ('                    if e is None or e > after:', '                    if e is not None and e > after:'),   # undated kept
    ('                    if e is None or e > after:', '                    if e is None or e >= after:'),   # the day itself held
    ('                if e is not None and e <= after:', '                if e is not None and e < after:'),   # the day held
    ('                if inside(d[COMPANY_KEY]) is not False:', '                if inside(d[COMPANY_KEY]) is True:'),   # undecided kept
    ('    if holds["released"]:', '    if not holds["released"]:'),                                        # switch inverted
    ('        d[k] = None', '        d[k] = d[k]'),                                                         # not nulled
    ('        d["held"] = True', '        pass'),                                                           # no mark
    ('    blocks = [((payload.get("screens") or {}).get(key), key)]', '    blocks = []'),                  # (a) skipped
    ('    for top in ("screens", "filings"):', '    for top in ("screens",):'),                             # filings skipped
    ('RET_KEYS = ("picks", "univ", "spy", "ret")', 'RET_KEYS = ("picks", "spy", "ret")'),                  # univ missed
    ('END_KEYS = ("through", "to", "end")', 'END_KEYS = ("from", "to", "end")'),                          # wrong end
    ('    if any(a in ("--plain", "--unsealed", "--no-seal") for a in args):', '    if False:'),            # unsealed allowed
    ('    if not os.path.exists(PUB_FILE):', '    if False:'),                                              # keyless allowed
    ('    payload = build(outs, recs, filings, marks=marks)', '    payload = build(outs, recs, filings, holds=dict(load_holds(), released=True), marks=marks)'),  # command skips hold
    ('    d["filings"] = filings', '    d["filings"] = None'),                                              # filings dropped
    ('        shutil.copy(src, os.path.join(tmp, "ledger.bin"))\n        return run.record(outs, pw, tmp,',
     '        shutil.copy(src, os.path.join(tmp, "ledger.bin"))\n        return run.record(outs, pw, ledger_dir,'),   # writes the ledger
    ('        pems.append(base64.b64decode(extra))', '        pass'),                                       # extra key ignored
    ('    if not isinstance(h["released"], bool):', '    if False:'),                                       # loose switch
    ('    out["undecided_companies"] = len(undecided)', '    out["undecided_companies"] = 0'),              # count lost
    ('    raw = json.dumps(clean(payload), ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")',
     '    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")'),           # NaN sealed
    ('        return x if math.isfinite(x) else None', '        return x'),                                # NaN kept
    ('    filings = read_json(fp) if os.path.exists(fp) else None', '    filings = None'),                  # 13F block dropped
    ('    if getattr(pub, "key_size", 0) < MIN_BITS:', '    if False:'),                                       # small keys sealed
    ('    if len(k) != 32:', '    if len(k) < 16:'),                                                         # AES-128 opened
    ('    if c.get("v") != 1 or c.get("alg") != ALG:', '    if c.get("v") != 1:'),                            # alg not checked
    ('        if all(inside(c) is not False for c in mem):', '        if all(inside(c) is True for c in mem):'),   # undecided members kept
    ('        if all(inside(c) is not False for c in mem):', '        if any(inside(c) is not False for c in mem):'),  # mixed list held
    ('            for k in LIST_KEYS:                     # the list\'s own return only (not the universe\'s, not SPY)',
     '            for k in RET_KEYS:'),                                                                       # universe held too
    ('                _walk(sb, lists(sk))', '                pass'),                                         # lists (c) skipped
    ('            mem = members_of(sk, q.get("from")) if members_of is not None else None', '            mem = None'),   # marks never used
    ('        return sorted(c for c, v in m.items() if not v[0] and not v[1] and v[2] and (not top or v[2] <= top))',
     '        return sorted(c for c, v in m.items() if not v[0] and not v[1] and v[2])'),                    # portfolio rule lost
    ('    outs, recs, filings = copy.deepcopy(outs), copy.deepcopy(recs), copy.deepcopy(filings)   # never change what it is given',
     '    pass'),                                                                                             # inputs changed
    ('    if isinstance(x, (list, tuple)):', '    if isinstance(x, list):'),                                  # NaN in tuples kept
    ('        scan = max(o["scan"] for o in (outs or {}).values() if o)', '        scan = min(o["scan"] for o in (outs or {}).values() if o)'),  # earliest panel
    ('    marks = read_json(mp) if os.path.exists(mp) else None', '    marks = None'),                       # marks not read
    ('        return int(str(sic).strip()) > 0', '        return sic is not None'),                           # "" read as a code
    ('        return int(str(sic).strip()) > 0', '        return int(str(sic).strip()) >= 0'),                # 0 read as a code
    ('        res = None if (test is None or not sic_known(sic)) else bool(test(sic))', '        res = None if test is None else bool(test(sic))'),
    ('            elif mem is None and _num(q.get("picks")):      # members cannot be read: cannot be decided = held',
     '            elif False:'),                                                                              # unread members kept
    ('                if e is None or e > after:\n                    hold(q, "picks", sk)', '                if True:\n                    hold(q, "picks", sk)'),   # date ignored
    ('                    no_mem += 1', '                    pass'),                                            # count lost
    ('    key, nonce = AESGCM.generate_key(bit_length=256), os.urandom(12)', '    key, nonce = AESGCM.generate_key(bit_length=256), bytes(12)'),   # constant nonce
    ('                         "investors_with_prev", "added", "cut", "unchanged", "new", "split", "no_figure")))',
     '                         "investors_with_prev", "cut", "added", "unchanged", "new", "split", "no_figure")))'),   # holders' counts swapped
    ('        if isinstance(ac, dict):', '        if True:'),                                                     # an older block
]


def mutants():
    srcf = os.path.join(ROOT, "screens", "feed.py")
    src0 = open(srcf, encoding="utf-8").read()
    caught = tried = 0
    md = tempfile.mkdtemp()
    p0 = os.path.join(md, "feed_unchanged.py")
    open(p0, "w", encoding="utf-8").write(src0)
    r0 = subprocess.run([sys.executable, os.path.abspath(__file__)], env=dict(os.environ, FEED_UNDER_TEST=p0),
                        capture_output=True, text=True, cwd=ROOT)
    if r0.returncode != 0:
        print("the UNCHANGED copy fails: the planted-fault run proves nothing\n" + r0.stdout[-300:] + r0.stderr[-300:])
        return False
    for i, (a, b) in enumerate(MUTANTS):
        if src0.count(a) != 1:
            print("  mutant %d: pattern not found exactly once: a FAILURE of the planted-fault run" % i)
            caught, tried = caught, tried + 1
            continue
        tried += 1
        p = os.path.join(md, "feed_m%d.py" % i)
        open(p, "w", encoding="utf-8").write(src0.replace(a, b))
        r = subprocess.run([sys.executable, os.path.abspath(__file__)], env=dict(os.environ, FEED_UNDER_TEST=p),
                           capture_output=True, text=True, cwd=ROOT)
        hit = r.returncode != 0
        caught += hit
        if not hit:
            print("  mutant %d NOT caught: %s" % (i, b.strip()[:70]))
    print("planted faults caught: %d of %d" % (caught, tried))
    return caught == tried


if "--mutants" in sys.argv and not os.environ.get("FEED_UNDER_TEST"):
    sys.exit(0 if mutants() else 1)

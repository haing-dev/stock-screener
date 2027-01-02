"""Smoke test for tools/unusual/sec_pack.py (no network): python3 tests/ut_sec_pack_smoke.py

Made-up form index files and insider zips are served by a local HTTP server (127.0.0.1) with planted failures
(refused master.gz, a retry that succeeds, quarters not served, a dropped connection, a zip without a file); the
program is run on them as on the runner. Checks: every kept and every dropped form type (near misses included),
duplicates, a company name holding '|', bad dates, a filing with two owners, the same owner twice, an owner on two
filings of one key, rows without a price, numbers and dates in several text forms, every reason a row is left out;
every array (type, order, values, sums), the split into files, load() and its hash check, status.md (no company
name, no SEC number, no person), and that a made-up SEC header and every word of it appear nowhere in any output or
printed line, also when every request fails. Every company, person and number below is invented.
"""
import copy
import gzip
import http.server
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile
import zlib

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
PROG = os.path.join(ROOT, "tools", "unusual", "sec_pack.py")
WF = os.path.join(ROOT, ".github", "workflows", "ut_sec.yml")
sys.path.insert(0, os.path.join(ROOT, "tools", "unusual"))
import sec_pack as SP  # noqa: E402

N = [0]
FAIL = []


def check(name, ok, detail=""):
    N[0] += 1
    if not ok:
        FAIL.append(name)
        print("FAIL %s %s" % (name, str(detail)[:300]))


FAKE_UA = "Zqxjtestor  Vwkplumbar\nzqxj.vwk@example.invalid\n"           # ends in a line end, as the real one
FAKE_JOINED = "Zqxjtestor Vwkplumbar zqxj.vwk@example.invalid"
FAKE_WORDS = sorted({w for w in re.split(r"[^A-Za-z0-9@._-]+", FAKE_UA) if len(w) >= 3} |
                    {w for w in re.split(r"[^A-Za-z0-9]+", FAKE_UA) if len(w) >= 3})
NAMES = ["Acmezorp", "Qwertyson", "Fizz", "bang Corp", "Blorptech", "Plinkett"]

# ------------------------------------------------------------------------------------------------ made-up SEC files
C1, C2, C3, C4, C5 = 7700001, 7700002, 7700003, 7700004, 7700005
I1, I2, I3, I4, I5, I6 = 8100001, 8100002, 8100003, 8100004, 8100005, 8200006
O1, O2, O3, O4, O5, O6 = 9200001, 9200002, 9200003, 9200004, 9200005, 9200006
NUMBERS = [C1, C2, C3, C4, C5, I1, I2, I3, I4, I5, I6, O1, O2, O3, O4, O5, O6]

# the ten merger forms of the registration (section 3), written out here, not taken from the module
REG_MFORMS = ["425", "SC TO-T", "SC TO-C", "SC 14D9", "SC14D9C", "PREM14A", "DEFM14A", "PREM14C", "DEFM14C", "SC 13E3"]
IDX_2005Q4 = ([(C1, "Acmezorp Inc", f, "2005-10-03") for f in REG_MFORMS] + [
    (C1, "Acmezorp Inc", "8-K", "2005-10-03"), (C1, "Acmezorp Inc", "8-K/A", "2005-10-03"),
    (C1, "Acmezorp Inc", "SC 13D", "2005-10-04"), (C1, "Acmezorp Inc", "SCHEDULE 13D", "2005-10-04"),
    (C1, "Acmezorp Inc", "SC 13D/A", "2005-10-05"), (C1, "Acmezorp Inc", "SCHEDULE 13D/A", "2005-10-06"),
    (C2, "Blorptech Ltd", " 8-K ", "20051007"),
    (C2, "Blorptech Ltd", "425", "2005-10-07"), (C2, "Blorptech Ltd", "425", "2005-10-07"),
    (C3, "Fizz|bang Corp", "SC TO-C", "2005-11-01"),
    (C2, "Blorptech Ltd", "8-K", "2005-13-40")] +
    [(C1, "Acmezorp Inc", f, "2005-10-08") for f in
     ("8-K12B", "425/A", "SC TO-T/A", "DEFA14A", "SC 13G", "SC13D", "SC 14D9/A", "8-K15D5", "4", "10-K", "SC 13D/A/A",
      "PREM14A/A", "sc 13d")])
IDX_2006Q1 = [(C1, "Acmezorp Inc", "425", "2006-01-09"), (C4, "Plinkett Co", "SC 13D", "2006-02-02"),
              (C4, "Plinkett Co", "4", "2006-02-02")]
IDX_2006Q2 = [(C2, "Blorptech Ltd", "DEFM14A", "2006-04-03")]
IDX_2006Q4 = [(C2, "Blorptech Ltd", "SC 14D9", "2006-10-02")]
IDX_2007Q1 = [(C5, "Plinkett Two", "8-K/A", "2007-01-02")]

EXP_FORMS = sorted([(C1, 20051003, 1, i) for i in range(1, 11)] + [
    (C1, 20051003, 2, 0), (C1, 20051004, 3, 0), (C1, 20051005, 4, 0), (C1, 20051006, 4, 0), (C1, 20060109, 1, 1),
    (C2, 20051007, 1, 1), (C2, 20051007, 2, 0), (C2, 20060403, 1, 7), (C2, 20061002, 1, 4),
    (C3, 20051101, 1, 3), (C4, 20060202, 3, 0), (C5, 20070102, 2, 0)])

S, O, T = SP.sub_row, SP.own_row, SP.tr_row
Z_2006Q1 = {
    "SUBMISSION.tsv": SP._tsv([SP.SUB_H,
                               S("A1", "15-FEB-2006", "4", I1, "Acmezorp Inc"), S("A2", "2006-03-01", "4/A", I1, "Acmezorp Inc"),
                               S("A3", "15-FEB-2006", "5", I2, "Blorptech Ltd"), S("A4", "bad-date", "4", I3, "Plinkett Co"),
                               S("A5", "20060320", "4", I4, "Fizz Co"), S("A7", "16-FEB-2006", "4", I5, "Fizz Co"),
                               S("A8", "15-FEB-2006 00:00:00", "4", I1, "Acmezorp Inc"),
                               S("A9", "15-FEB-2006", "4", "notnum", "Acmezorp Inc")]) + b"A10\tonly two cells\n",
    "REPORTINGOWNER.tsv": SP._tsv([SP.OWN_H,
                                   O("A1", O1, "Director", "Jane Qwertyson"), O("A1", O2, "Officer,TenPercentOwner", "Bob Plinkett"),
                                   O("A1", O1, "Director", "Jane Qwertyson"), O("A2", O1, "Officer", "Jane Qwertyson"),
                                   O("A2", O1, "Director", "Jane Qwertyson"),
                                   O("A3", O1, "Director"), O("A4", O1, "Director"), O("A5", O3, "Other"),
                                   O("A5", O4, "Chairman"), O("A5", "x12", "Director"), O("A8", O1, "Officer"),
                                   O("A9", O1, "Director"), O("A5", O5, "")]),
    "NONDERIV_TRANS.tsv": SP._tsv([SP.TR_H,
                                   T("A1", "10-FEB-2006", "P", "100", "10.0"), T("A1", "10-FEB-2006", "P", "50", "12"),
                                   T("A1", "2006-02-13", "S", "30", "20"), T("A1", "13-FEB-2006", "A", "5", "1"),
                                   T("A1", "02/13/2006", "P", "40", ""), T("A2", "28-FEB-2006", "S", "10", "5.5"),
                                   T("A3", "10-FEB-2006", "P", "1", "1"), T("A4", "10-FEB-2006", "P", "1", "1"),
                                   T("A5", "17-MAR-2006", "P", "1000", "abc"), T("A5", "31-FEB-2006", "P", "200", "1.5"),
                                   T("A5", "17-MAR-2006", "P", "300", "2"), T("A5", "17-MAR-2006", "P", "", "2"),
                                   T("A6", "10-FEB-2006", "P", "1", "1"), T("A7", "10-FEB-2006", "P", "1", "1"),
                                   T("A8", "10-FEB-2006", "P", "10", "10"), T("A9", "10-FEB-2006", "P", "1", "1"),
                                   T("A1", "10-FEB-1985", "P", "1", "1"), T("A1", "13-FEB-2006", "s", "1,000", "1.00"),
                                   T("A1", "10-FEB-2006", "P", "0", "5"), T("A5", "17-MAR-2006", "P", "10", "0"),
                                   T("A5", "17-MAR-2006", "P", "5", "0.00")]) +
                          ("\t".join(T("A1", "10-FEB-2006", "P", "7", "7") + ["one field too many"]) + "\n").encode(),
    "DERIV_TRANS.tsv": b"ACCESSION_NUMBER\tX\nA1\t1\n",
}
# O5 has an empty relationship; A5 also lists O5 -> it gets the kept row of A5 with officer 0, director 0
Z_2006Q2 = {k: v for k, v in Z_2006Q1.items() if k != "REPORTINGOWNER.tsv"}
Z_2007Q1 = {
    "SUBMISSION.tsv": b"\xef\xbb\xbf" + SP._tsv([SP.SUB_H, S("B1", "05-JAN-2007", "4", I6, "Plinkett Two"),
                                                  S("B2", "03-JAN-2007", "4", I6, "Plinkett Two")]),
    "REPORTINGOWNER.tsv": SP._tsv([SP.OWN_H, O("B1", O6, "Director", "Ann Plinkett"),
                                   O("B2", O6, "Director", "Ann Plinkett")]),
    "NONDERIV_TRANS.tsv": SP._tsv([SP.TR_H, T("B1", "03-JAN-2007", "P", "100", "1"),
                                   T("B2", "29-DEC-2006", "P", "10", "2")]),     # trade year 2006, filing year 2007
    "FORM345_readme.htm": b"<html>RPTOWNER_RELATIONSHIP <b>Director, Officer, TenPercentOwner, Other</b> "
                          b"FILING_DATE DD-MON-YYYY</html>",
}


def r6(iss, own, td, fd, code, am, usd, sh, rows, off, dire):
    return (iss, own, td, fd, code, am, usd, sh, rows, off, dire)


EXP_INS = [                                                     # in the contract's order
    r6(I1, O1, 20060210, 20060215, 1, 0, 1700.0, 160.0, 3, 1, 1),
    r6(I1, O1, 20060213, 20060215, 1, 0, 0.0, 40.0, 1, 0, 1),
    r6(I1, O1, 20060213, 20060215, 2, 0, 1600.0, 1030.0, 2, 0, 1),
    r6(I1, O2, 20060210, 20060215, 1, 0, 1600.0, 150.0, 2, 1, 0),
    r6(I1, O2, 20060213, 20060215, 1, 0, 0.0, 40.0, 1, 1, 0),
    r6(I1, O2, 20060213, 20060215, 2, 0, 1600.0, 1030.0, 2, 1, 0),
    r6(I1, O1, 20060228, 20060301, 2, 1, 55.0, 10.0, 1, 1, 1),
    r6(I4, O3, 20060317, 20060320, 1, 0, 600.0, 315.0, 3, 0, 0),     # two rows at a price of 0 kept
    r6(I4, O4, 20060317, 20060320, 1, 0, 600.0, 315.0, 3, 0, 0),
    r6(I4, O5, 20060317, 20060320, 1, 0, 600.0, 315.0, 3, 0, 0),
    r6(I6, O6, 20061229, 20070103, 1, 0, 20.0, 10.0, 1, 0, 1),
    r6(I6, O6, 20070103, 20070105, 1, 0, 100.0, 100.0, 1, 0, 1),
]
INS_COLS = ["issuer", "owner", "tday", "fday", "code", "amend", "usd", "shares", "rows", "officer", "director"]


def damaged_zip():
    """a zip whose NONDERIV_TRANS member has one changed byte (its CRC no longer matches)"""
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_STORED) as z:
        for nm, data in Z_2007Q1.items():
            z.writestr(nm, data)
    raw = b.getvalue()
    assert raw.count(b"29-DEC-2006") == 1
    return raw.replace(b"29-DEC-2006", b"28-DEC-2006")


DRIVER = """import os, sys
sys.path.insert(0, %r)
import sec_pack as SP
what = sys.argv[1]
def boom(*a, **k):
    raise RuntimeError("quoted: " + os.environ["SEC_USER_AGENT"])
if what == "say":
    SP.say("quoted: " + os.environ["SEC_USER_AGENT"])
    import re
    SP.say("parts: " + " ".join(re.split(r"[^A-Za-z0-9]+", os.environ["SEC_USER_AGENT"])))   # word by word
    sys.exit(0)
if what == "run":
    SP.get_index = boom
if what == "main":
    SP.main = boom
sys.exit(SP.entry(sys.argv[2:]))
"""


def gz_index(lines):
    return gzip.compress(SP.index_text(lines).encode())


IP = SP.INDEX_PATH
ZP = SP.INSIDER_PATH
ROUTES_MAIN = {
    IP % (2005, 4, "master.gz"): [("ok", gz_index(IDX_2005Q4))],
    IP % (2006, 1, "master.gz"): [(500, None)],                                 # refused three times -> master.idx
    IP % (2006, 1, "master.idx"): [("ok", SP.index_text(IDX_2006Q1).encode())],
    IP % (2006, 2, "master.gz"): [(500, None), ("ok", gz_index(IDX_2006Q2))],   # one retry succeeds
    IP % (2006, 4, "master.gz"): [("ok", SP.index_text(IDX_2006Q4).encode())],  # plain text under the .gz name
    IP % (2007, 1, "master.gz"): [("ok", gz_index(IDX_2007Q1))],
    ZP % (2006, 1): [("ok", SP.make_zip(Z_2006Q1))],
    ZP % (2006, 2): [("ok", SP.make_zip(Z_2006Q2))],                            # lacks REPORTINGOWNER
    ZP % (2006, 4): ["drop"],                                                    # connection dropped every time
    ZP % (2007, 1): [("ok", SP.make_zip(Z_2007Q1))],
}                                                                                # 2006Q3: nothing served (404)


class Server:
    def __init__(self, routes):
        self.routes, self.hits, self.uas = routes, {}, []
        outer = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                outer.uas.append(self.headers.get("User-Agent"))
                seq = outer.routes.get(self.path)
                k = outer.hits.get(self.path, 0)
                outer.hits[self.path] = k + 1
                if seq is None:
                    resp = (404, None)
                else:
                    resp = seq[min(k, len(seq) - 1)]
                if resp == "drop":
                    self.close_connection = True
                    self.connection.shutdown(2)
                    return
                code, body = (200, resp[1]) if resp[0] == "ok" else resp
                if body is None:                     # an error page that quotes the header back (must never leak)
                    body = ("error for header value %s" % self.headers.get("User-Agent")).encode()
                self.send_response(code)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.httpd.server_address[1]
        self.t = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.t.start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


def env(ua=True):
    e = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
    e["NO_PROXY"] = e["no_proxy"] = "127.0.0.1,localhost"
    e.pop("SEC_USER_AGENT", None)
    if ua:
        e["SEC_USER_AGENT"] = FAKE_UA
    return e


def run_prog(args, ua=True):
    r = subprocess.run([sys.executable, PROG] + args, capture_output=True, text=True, env=env(ua), timeout=600)
    return r.returncode, r.stdout, r.stderr


def load_file(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def outside_payload(text):
    a = text.index('PAYLOAD = """')
    b = text.index('"""', a + 13)
    return text[:a] + text[b + 3:]


def leak_check(label, texts):
    for name, t in texts:
        low = t.lower()
        check("%s: joined header absent from %s" % (label, name), FAKE_JOINED.lower() not in low)
        for w in FAKE_WORDS:
            check("%s: header word absent from %s" % (label, name), w.lower() not in low, w)


def outputs(out, stdout, stderr):
    texts = [("stdout", stdout), ("stderr", stderr)]
    st = os.path.join(out, "status.md")
    if os.path.exists(st):
        texts.append(("status.md", open(st, encoding="utf-8").read()))
    lib = os.path.join(out, "lib")
    for f in sorted(x for x in os.listdir(lib) if x.endswith(".py")) if os.path.isdir(lib) else []:
        texts.append((f, outside_payload(open(os.path.join(lib, f), encoding="ascii").read())))
    return texts


def main():
    tmp = tempfile.mkdtemp(prefix="ut_sec_smoke_")
    try:
        _main(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if FAIL:
        print("UT SEC PACK SMOKE FAILED (%d of %d checks)" % (len(FAIL), N[0]))
        sys.exit(1)
    print("UT SEC PACK SMOKE OK (%d checks)" % N[0])


def _main(tmp):
    # ------------------------------------------------------------------ units: dates, numbers, relationships
    for s, v in (("15-FEB-2006", 20060215), ("15-feb-2006", 20060215), ("5-FEB-06", 20060205), ("2006-02-15", 20060215),
                 ("2006/2/15", 20060215), ("02/15/2006", 20060215), ("20060215", 20060215),
                 ("2006-02-15 00:00:00", 20060215), ("2006-02-15T00:00:00", 20060215), ('"15-FEB-2006"', 20060215),
                 ("31-FEB-2006", None), ("15-FOO-2006", None), ("bad-date", None), ("", None), ("2006-13-01", None),
                 ("15/02/2006", None), ("2006021", None)):
        check("parse_day %r" % s, SP.parse_day(s) == v, SP.parse_day(s))
    for s, v in (("1,000", (1000.0, "ok")), ("", (None, "empty")), ("abc", (None, "bad")), ("-5", (None, "bad")),
                 ("nan", (None, "bad")), ("2.5", (2.5, "ok"))):
        check("parse_num %r" % s, SP.parse_num(s) == v, SP.parse_num(s))
    for s, roles, unk in (("Director", {"D"}, []), ("Officer,TenPercentOwner", {"O", "T"}, []),
                          ("Director, Officer", {"D", "O"}, []), ("isDirector;isOfficer", {"D", "O"}, []),
                          ("Other", {"X"}, []), ("", set(), []), ("Chairman", set(), ["chairman"]),
                          ("officer/Other", {"O", "X"}, [])):
        r = SP.parse_rel(s)
        check("parse_rel %r" % s, r[0] == roles and r[1] == unk, r)
    check("size limit is 40 MB", SP.MAX_FILE_BYTES == 40_000_000)

    # ------------------------------------------------------------------ the main run through a local server
    srv = Server(copy.deepcopy(ROUTES_MAIN))
    out = os.path.join(tmp, "out")
    try:
        rc, so, se = run_prog([out, "--first", "2005Q4", "--last", "2007Q1", "--base", "http://127.0.0.1:%d" % srv.port,
                               "--wait", "0.01", "--min-interval", "0"])
    finally:
        srv.close()
    check("main run with gaps: exit 3", rc == 3, (rc, se[-300:]))
    check("header sent as one joined line", srv.uas and all(u == FAKE_JOINED for u in srv.uas), set(srv.uas))
    check("retry: master.gz of 2006Q1 tried three times", srv.hits.get(IP % (2006, 1, "master.gz")) == 3)
    check("retry: master.gz of 2006Q2 tried twice", srv.hits.get(IP % (2006, 2, "master.gz")) == 2)
    check("404: no retry", srv.hits.get(ZP % (2006, 3)) == 1 and srv.hits.get(IP % (2006, 3, "master.idx")) == 1)
    check("dropped connection tried three times", srv.hits.get(ZP % (2006, 4)) == 3)
    lib = os.path.join(out, "lib")
    files = sorted(os.listdir(lib))
    check("files written", files == ["ut_in_forms.py", "ut_in_insider_1.py"], files)

    fm = load_file(os.path.join(lib, "ut_in_forms.py"), "ut_in_forms_t")
    f = fm.load()
    check("forms: columns", sorted(f) == ["cik", "day", "form", "kind"], sorted(f))
    for k, t in SP.FORM_COLS:
        check("forms: dtype %s" % k, f[k].dtype == np.dtype(t), f[k].dtype)
    got = list(zip(*(f[k].tolist() for k, _ in SP.FORM_COLS)))
    check("forms: rows and order", got == EXP_FORMS, (got, EXP_FORMS))
    check("forms: ROWS", fm.ROWS == len(EXP_FORMS))
    check("forms: MFORMS constant", fm.MFORMS == REG_MFORMS and SP.MFORMS == REG_MFORMS, fm.MFORMS)
    check("forms: SPAN", tuple(fm.SPAN) == ("2005Q4", "2007Q1"), fm.SPAN)
    check("forms: VERSION", fm.VERSION == SP.VERSION)
    check("forms: no amendment of a merger form", not any(t[2] == 1 and t[3] == 0 for t in got))

    im = load_file(os.path.join(lib, "ut_in_insider_1.py"), "ut_in_insider_t")
    d = im.load()
    check("insider: columns", sorted(d) == sorted(INS_COLS), sorted(d))
    for k, t in SP.INS_KEYS + SP.INS_VALS:
        check("insider: dtype %s" % k, d[k].dtype == np.dtype(t), d[k].dtype)
    got = [tuple(d[k][i].item() for k in INS_COLS) for i in range(len(d["issuer"]))]
    check("insider: row count", len(got) == len(EXP_INS), (len(got), got))
    for g, e in zip(got, EXP_INS):
        ok = g[:6] == e[:6] and abs(g[6] - e[6]) < 1e-3 and abs(g[7] - e[7]) < 1e-3 and g[8:] == e[8:]
        check("insider: row %s" % (e[:6],), ok, (g, e))
    keys = [tuple(d[k][i].item() for k in SP.INS_SORT) for i in range(len(d["issuer"]))]
    check("insider: sorted by (issuer, fday, owner, tday, code)", keys == sorted(keys))
    check("insider: sums of usd", abs(float(d["usd"].astype(np.float64).sum()) - sum(e[6] for e in EXP_INS)) < 1e-2)
    check("insider: sums of rows", int(d["rows"].sum()) == sum(e[8] for e in EXP_INS))
    check("insider: SPAN", tuple(im.SPAN) == ("2006Q1", "2007Q1"), im.SPAN)

    # npz: numbers only, no pickled object
    for path in (os.path.join(lib, x) for x in files):
        txt = open(path, encoding="ascii").read()
        raw = zlib.decompress(__import__("base64").b64decode(txt[txt.index('PAYLOAD = """') + 13:txt.rindex('"""')]))
        with np.load(io.BytesIO(raw), allow_pickle=False) as z:
            check("numbers only in %s" % os.path.basename(path),
                  all(z[k].dtype.kind in "uif" for k in z.files))
        head = outside_payload(txt)
        imports = re.findall(r"^(?:import|from)\s+(\S+)", head, re.M)
        check("imports of %s" % os.path.basename(path), set(imports) <= {"base64", "hashlib", "io", "zlib", "numpy"},
              imports)
        check("under the size limit: %s" % os.path.basename(path), os.path.getsize(path) < SP.MAX_FILE_BYTES)

    # load(): a flipped byte and a swapped payload are refused
    src = open(os.path.join(lib, "ut_in_insider_1.py"), encoding="ascii").read()
    a = src.index('PAYLOAD = """') + 13 + 50
    for pos in (a, a + 7, src.rindex('"""') - 5):
        ch = src[pos]
        bad = src[:pos] + ("B" if ch != "B" else "C") + src[pos + 1:]
        p = os.path.join(tmp, "flip_%d.py" % pos)
        open(p, "w").write(bad)
        try:
            load_file(p, "flip_%d" % pos).load()
            refused = False
        except ValueError:
            refused = True
        check("flipped byte refused at %d" % pos, refused)
    other = {k: v.copy() for k, v in d.items()}
    other["usd"][0] += 1
    txt2, _, _ = SP.file_text("x", ("a", "b"), other, "m")
    pay2 = txt2[txt2.index('PAYLOAD = """'):txt2.rindex('"""')]
    swapped = src[:src.index('PAYLOAD = """')] + pay2 + src[src.rindex('"""'):]
    p = os.path.join(tmp, "swap.py")
    open(p, "w").write(swapped)
    try:
        load_file(p, "swap_t").load()
        refused = False
    except ValueError as e:
        refused = "SHA256" in str(e)
    check("payload with the wrong SHA256 refused", refused)

    # status.md: counts as planted, no name, no SEC number, no person
    st = open(os.path.join(out, "status.md"), encoding="utf-8").read()
    check("status: state done with gaps", "state: done with 4 missing quarters (form index 1, insider data sets 3)"
          in st, st[:300])
    check("stdout: state line", "state: done with 4 missing quarters" in so)
    check("forms: MISSING", fm.MISSING == ["2006Q3"], fm.MISSING)
    check("insider: MISSING", im.MISSING == ["2006Q2", "2006Q3", "2006Q4"], im.MISSING)
    idx_lines = sum(1 for c, _, _, _ in IDX_2005Q4)
    check("status: 2005Q4 index counts", "| 2005Q4 | master.gz | %d | 13 | 3 | 2 | 2 | 1 |" % idx_lines in st,
          [x for x in st.splitlines() if x.startswith("| 2005Q4")])
    check("status: 2006Q1 from master.idx", "| 2006Q1 | master.idx | 3 | 1 | 0 | 1 | 0 | 0 |" in st)
    check("status: 2006Q2 after a retry", "| 2006Q2 | master.gz | 1 | 1 | 0 | 0 | 0 | 0 |" in st)
    check("status: 2006Q3 missing", "| 2006Q3 | missing |" in st)
    check("status: missing quarters", "quarters without a form index: 2006Q3" in st and
          "quarters without a usable insider data set: 2006Q2, 2006Q3, 2006Q4" in st)
    line = [x for x in st.splitlines() if x.startswith("| 2006Q1 | 21 |")]
    check("status: 2006Q1 insider read 21 kept 10", len(line) == 1 and line[0].startswith("| 2006Q1 | 21 | 10 |"),
          [x for x in st.splitlines() if x.startswith("| 2006Q1")])
    for reason in ("code not P or S: 1", "not Form 4 or 4/A: 1", "bad filing date: 1", "price unreadable: 1",
                   "bad trade date: 1", "shares missing: 1", "no submission row: 1", "no owner row: 1", "bad issuer: 1",
                   "trade date out of range: 1", "kept without a price (adds 0 dollars): 1",
                   "malformed lines (SUBMISSION): 1", "malformed lines (NONDERIV_TRANS): 1", "shares zero: 1"):
        check("status: reason %s" % reason, bool(line) and reason in line[0], line)
    check("status: incomplete zip", "incomplete: no REPORTINGOWNER file: 1" in st)
    check("status: failures by kind", "HTTPStatus 500: 4" in st and "HTTPStatus 404: 3" in st and
          "ConnectionError -: 3" in st, [x for x in st.splitlines() if "failed tries" in x])
    check("status: unknown relationship word counted", "relationship: unknown word (length 8): 1" in st)
    check("status: relationship forms", "relationship form: D: " in st and "relationship form: O+T: 1" in st and
          "relationship form: -: 2" in st)
    check("status: unreadable owner number", "owner rows: unreadable owner number: 1" in st)
    check("status: only owner rows of Form 4 / 4/A admitted", "owner rows of form 4 read: 12" in st,
          [x for x in st.splitlines() if "owner rows of" in x])
    check("status: 2007Q1 read despite a byte-order mark", "| 2007Q1 | 2 | 2 |" in st,
          [x for x in st.splitlines() if x.startswith("| 2007Q1")])
    check("status: date forms shown as shapes", "date forms seen: 99-AAA-9999:" in st)
    check("status: readme facts", "FORM345_readme.htm: RPTOWNER_RELATIONSHIP described yes; near it: Director yes, "
          "Officer yes, TenPercentOwner yes, Other yes; date patterns named: DD-MON-YYYY" in st,
          [x for x in st.splitlines() if "readme" in x])
    check("status: no readme text copied", "<b>" not in st and "Director, Officer" not in st)
    check("status: files table", "| ut_in_forms.py | %d |" % len(EXP_FORMS) in st and
          "| ut_in_insider_1.py | %d |" % len(EXP_INS) in st)
    for n in NUMBERS:
        check("status: SEC number %d absent" % n, str(n) not in st)
    for nm in NAMES:
        for name, t in outputs(out, so, se):
            check("name %r absent from %s" % (nm, name), nm.lower() not in t.lower())
    leak_check("main run", outputs(out, so, se))

    # ------------------------------------------------------------------ split into several files (local mirror)
    mir = os.path.join(tmp, "mirror")
    for path, seq in ROUTES_MAIN.items():
        if path.startswith("/files/") and seq[0] != "drop" and seq[0][0] == "ok":
            p = os.path.join(mir, path.strip("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(seq[0][1])
    one = os.path.join(tmp, "one")
    rc, so, se = run_prog([one, "--first", "2006Q1", "--last", "2007Q1", "--mirror", mir])
    size1 = os.path.getsize(os.path.join(one, "lib", "ut_in_insider_1.py"))
    fsize = os.path.getsize(os.path.join(one, "lib", "ut_in_forms.py"))
    check("mirror run with gaps: exit 3", rc == 3, se[-200:])
    check("forms file small enough for the split test", fsize < size1 - 1, (fsize, size1))
    two = os.path.join(tmp, "two")
    rc, so, se = run_prog([two, "--first", "2006Q1", "--last", "2007Q1", "--mirror", mir, "--max-bytes", str(size1 - 1)])
    files = sorted(os.listdir(os.path.join(two, "lib")))
    check("split: exit 3 (gaps)", rc == 3, se[-200:])
    check("split: two insider files", files == ["ut_in_forms.py", "ut_in_insider_1.py", "ut_in_insider_2.py"], files)
    parts = []
    for i, fn in enumerate(files[1:], 1):
        p = os.path.join(two, "lib", fn)
        check("split: %s under the limit" % fn, os.path.getsize(p) < size1 - 1)
        m = load_file(p, "split_%d" % i)
        parts.append(m.load())
        yrs = set((m.load()["fday"] // 10000).tolist())
        check("split: %s holds one filing year" % fn, len(yrs) == 1, yrs)
        check("split: %s SPAN and MISSING" % fn, (tuple(m.SPAN), m.MISSING) ==
              ((("2006Q1", "2006Q4"), ["2006Q2", "2006Q3", "2006Q4"]), (("2007Q1", "2007Q1"), []))[i - 1],
              (m.SPAN, m.MISSING))
    check("split: a trade of 2006 filed in 2007 is in the 2007 file",
          20061229 in parts[1]["tday"].tolist() and 20061229 not in parts[0]["tday"].tolist())
    whole = load_file(os.path.join(one, "lib", "ut_in_insider_1.py"), "whole_t").load()
    joined = {k: np.concatenate([p[k] for p in parts]) for k in whole}
    check("split: the parts together equal the whole", all(np.array_equal(joined[k], whole[k]) for k in whole))
    st2 = open(os.path.join(two, "status.md"), encoding="utf-8").read()
    check("split: status lists both files", "ut_in_insider_2.py" in st2)
    rc, so, se = run_prog([os.path.join(tmp, "tiny"), "--first", "2006Q1", "--last", "2006Q1", "--mirror", mir,
                           "--max-bytes", "500"])
    st3 = open(os.path.join(tmp, "tiny", "status.md"), encoding="utf-8").read()
    check("a file over the limit stops the run with a status", rc == 2 and "stopped at stage" in st3 and
          "OverflowError" in st3, (rc, st3[:300]))

    # ------------------------------------------------------------------ every request fails; garbage zip
    routes = {IP % (2006, 1, "master.gz"): [(500, None)], IP % (2006, 1, "master.idx"): [(403, None)],
              IP % (2006, 2, "master.gz"): [("ok", b"<html><body>Access page, not an index</body></html>")],
              ZP % (2006, 1): [("ok", b"PK\x03\x04 this is not a zip")], ZP % (2006, 2): ["drop"],
              ZP % (2006, 3): [("ok", damaged_zip())]}
    srv = Server(routes)
    bad = os.path.join(tmp, "bad")
    try:
        rc, so, se = run_prog([bad, "--first", "2006Q1", "--last", "2006Q3", "--base", "http://127.0.0.1:%d" % srv.port,
                               "--wait", "0.01", "--min-interval", "0"])
    finally:
        srv.close()
    st = open(os.path.join(bad, "status.md"), encoding="utf-8").read()
    check("failing run: finishes with a status", rc == 3 and
          "state: done with 6 missing quarters (form index 3, insider data sets 3)" in st, (rc, se[-200:], st[:200]))
    check("failing run: an HTML answer is no index", "| 2006Q2 | master.gz without index lines | 0 |" in st,
          [x for x in st.splitlines() if x.startswith("| 2006Q2")])
    check("failing run: damaged zip member makes the quarter missing", "quarter unreadable: BadZipFile: 1" in st,
          [x for x in st.splitlines() if x.startswith("| 2006Q3")])
    check("failing run: quarters listed", "quarters without a form index: 2006Q1, 2006Q2, 2006Q3" in st and
          "quarters without a usable insider data set: 2006Q1, 2006Q2, 2006Q3" in st)
    check("failing run: garbage zip counted", "zip unreadable: BadZipFile: 1" in st)
    check("failing run: 403 retried", "HTTPStatus 403: 3" in st)
    check("failing run: empty forms file, no insider file",
          sorted(os.listdir(os.path.join(bad, "lib"))) == ["ut_in_forms.py"])
    check("failing run: empty forms file loads", load_file(os.path.join(bad, "lib", "ut_in_forms.py"), "ef").load()
          ["cik"].shape == (0,))
    leak_check("failing run", outputs(bad, so, se))

    # a server that cannot be reached at all
    rc, so, se = run_prog([os.path.join(tmp, "down"), "--first", "2006Q1", "--last", "2006Q1", "--base",
                           "http://127.0.0.1:9", "--wait", "0.01", "--min-interval", "0"])
    st = open(os.path.join(tmp, "down", "status.md"), encoding="utf-8").read()
    check("unreachable: status written", "ConnectionError -: 9" in st, [x for x in st.splitlines() if "failed" in x])
    leak_check("unreachable", outputs(os.path.join(tmp, "down"), so, se))

    # no header in the environment: nothing is fetched, a status says so
    rc, so, se = run_prog([os.path.join(tmp, "noua"), "--first", "2006Q1", "--last", "2006Q1", "--base",
                           "http://127.0.0.1:9"], ua=False)
    st = open(os.path.join(tmp, "noua", "status.md"), encoding="utf-8").read()
    check("no header: exit 4 and a status", rc == 4 and "no SEC user agent" in st and "requests sent: 0" in st)

    # masking of the program itself (a line that quotes the header)
    SP.PRIVATE[:] = sorted(FAKE_WORDS, key=len, reverse=True)
    m = SP.mask("InvalidHeader: header value %r; from %s" % (FAKE_UA, FAKE_JOINED))
    check("mask: nothing of the header left", not any(w.lower() in m.lower() for w in FAKE_WORDS), m)

    # ------------------------------------------------------------------ a complete run: exit 0, nothing missing
    full = os.path.join(tmp, "full_mirror")
    shutil.copytree(mir, full)
    p = os.path.join(full, (IP % (2007, 1, "master.gz")).strip("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(gz_index(IDX_2007Q1))
    rc, so, se = run_prog([os.path.join(tmp, "full"), "--first", "2007Q1", "--last", "2007Q1", "--mirror", full])
    st = open(os.path.join(tmp, "full", "status.md"), encoding="utf-8").read()
    check("complete run: exit 0 and state done", rc == 0 and "| state: done\n" in st, (rc, st[:200]))
    for fn in ("ut_in_forms.py", "ut_in_insider_1.py"):
        m = load_file(os.path.join(tmp, "full", "lib", fn), "full_" + fn[:-3])
        check("complete run: %s MISSING empty" % fn, m.MISSING == [] and tuple(m.SPAN) == ("2007Q1", "2007Q1"))

    # ------------------------------------------------------------------ load(): ROWS and no pickle
    p = os.path.join(tmp, "rows.py")
    open(p, "w").write(src.replace("ROWS = %d\n" % len(EXP_INS), "ROWS = %d\n" % (len(EXP_INS) + 1), 1))
    try:
        load_file(p, "rows_t").load()
        refused = False
    except ValueError as e:
        refused = "ROWS" in str(e)
    check("load: a wrong ROWS constant is refused", refused and ("ROWS = %d\n" % len(EXP_INS)) in src)
    check("load: allow_pickle=False in the template", "numpy.load(io.BytesIO(raw), allow_pickle=False)" in SP.FILE_TEMPLATE
          and "allow_pickle=False" in src and "allow_pickle=True" not in src)

    # ------------------------------------------------------------------ time of day after every month name
    for i, mon in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1):
        for tail in (" 00:00:00", "T00:00:00", " 13:45"):
            check("parse_day 15-%s-2006%s" % (mon, tail), SP.parse_day("15-%s-2006%s" % (mon, tail)) == 20060015 + i * 100)
    check("parse_day: a T without a time stays unread", SP.parse_day("15-OCT-2006T") is None)

    # ------------------------------------------------------------------ mask: short words in dotted / hyphenated tokens
    ua2 = "J.Lee-Ng Test Desk jl@example.org\n"
    words2 = ["J.Lee-Ng", "Lee", "Test", "Desk", "jl@example.org", "example", "org"]
    drv = os.path.join(tmp, "driver.py")
    open(drv, "w").write(DRIVER % os.path.join(ROOT, "tools", "unusual"))
    srv = Server({})
    try:
        for what, extra in (("say", []), ("run", []), ("main", []), ("net", [])):
            out2 = os.path.join(tmp, "mask_" + what)
            e = env(False)
            e["SEC_USER_AGENT"] = ua2
            args = [out2, "--first", "2006Q1", "--last", "2006Q1", "--base", "http://127.0.0.1:%d" % srv.port,
                    "--wait", "0.01", "--min-interval", "0"]
            r = subprocess.run([sys.executable, drv, what] + args, capture_output=True, text=True, env=e, timeout=120)
            texts = [("stdout", r.stdout), ("stderr", r.stderr)]
            if os.path.exists(os.path.join(out2, "status.md")):
                texts.append(("status.md", open(os.path.join(out2, "status.md"), encoding="utf-8").read()))
            for name, t in texts:
                for w in words2:
                    check("mask (%s): %r absent from %s" % (what, w, name), w.lower() not in t.lower(), t[-200:])
            if what == "say":
                check("mask (say): a line was printed", "quoted:" in r.stdout and "[masked]" in r.stdout, r.stdout)
            if what == "run":
                st = texts[-1][1] if texts[-1][0] == "status.md" else ""
                check("unexpected error in _run: stage line names the kind only",
                      r.returncode == 2 and "stopped at stage 'form index' (RuntimeError)" in st, (r.returncode, st[:200]))
            if what == "main":
                check("unexpected error in main: stop line names the kind only",
                      r.returncode == 2 and r.stdout.strip() == "sec_pack stopped: RuntimeError", r.stdout)
    finally:
        srv.close()

    # ------------------------------------------------------------------ selftest and the workflow
    rc, so, se = run_prog(["--selftest"], ua=False)
    check("selftest", rc == 0 and "SEC PACK SELFTEST OK" in so, (so + se)[-300:])
    wf = open(WF, encoding="utf-8").read()
    try:
        import yaml
        y = yaml.safe_load(wf)
        on = y.get(True, y.get("on"))
        check("workflow: dispatch only", list(on) == ["workflow_dispatch"], list(on))
        check("workflow: inputs", sorted(on["workflow_dispatch"]["inputs"]) == ["first", "last"] and
              on["workflow_dispatch"]["inputs"]["first"]["default"] == "2005Q1" and
              on["workflow_dispatch"]["inputs"]["last"]["default"] == "2025Q4")
        check("workflow: permissions", y["permissions"] == {"contents": "write"})
        check("workflow: timeout 180", y["jobs"]["run"]["timeout-minutes"] == 180)
    except ImportError:
        pass
    check("workflow: program output to a file", "> sec.log 2> sec.err" in wf)
    check("workflow: the one secret", re.findall(r"secrets\.(\w+)", wf) == ["SEC_USER_AGENT"])
    check("workflow: branch ut-sec-data force-pushed", "git push -q -f \"$REPO_URL\" ut-sec-data" in wf)
    check("workflow: no schedule, no push trigger", "schedule:" not in wf and "\n  push:" not in wf)
    runs = "\n".join(l for l in wf.splitlines() if not l.strip().startswith("#"))
    uses = [m.start() for m in re.finditer(r"sec\.(?:err|log)", runs)]
    base = runs.find("> sec.log 2> sec.err")
    allowed = [base + 2, base + 13, runs.find("$(wc -l < sec.err)") + 10]
    check("workflow: sec.log / sec.err only written, and sec.err only counted", sorted(uses) == sorted(allowed) and
          -1 not in (runs.find("> sec.log 2> sec.err"), runs.find("$(wc -l < sec.err)")), (uses, allowed))
    check("workflow: the quarter guard", 'case "$FIRST_Q$LAST_Q" in *[!0-9Q]*) echo "quarters must look like 2005Q1"; '
          'exit 1;; esac' in wf)
    check("workflow: status from sec_out/status.md", "if [ -s sec_out/status.md ]; then cat sec_out/status.md" in wf
          and "mv sec_out/out.md sec_out/status.md" in wf and wf.count("cat ") == 1)
    check("workflow: the job fails after publishing when the program did not end with 0",
          'echo "$rc" > sec_rc.txt' in wf and 'read -r rc < ../sec_rc.txt' in wf
          and wf.rstrip().endswith('exit 1; fi') and wf.find("git push -q -f") < wf.find("read -r rc < ../sec_rc.txt"))
    import inspect
    src = open(os.path.join(ROOT, "tools", "unusual", "sec_pack.py"), encoding="utf-8").read()
    gaps = [float(x) for x in re.findall(r"min_interval=([0-9.]+)", src)] + \
           [float(x) for x in re.findall(r'"--min-interval", type=float, default=([0-9.]+)', src)]
    check("polite client: every default gap between requests is 0.11 s or more (the SEC allows 10 a second)",
          len(gaps) == 2 and min(gaps) >= 0.11 and inspect.signature(SP.Fetcher.__init__).parameters["min_interval"].default >= 0.11, gaps)
    for txt, want in (("OfficerOther", {"O", "X"}), ("DirectorOther", {"D", "X"}), ("TenPercentOwnerOther", {"T", "X"}),
                      ("Director,OfficerOther", {"D", "O", "X"}), ("DirectorOfficerTenPercentOwner", {"D", "O", "T"})):
        roles, unknown, _ = SP.parse_rel(txt)
        check("relationship words joined without a separator: %s" % txt, roles == want and not unknown, (roles, unknown))
    roles, unknown, _ = SP.parse_rel("Officers")
    check("relationship: a word that is not one of the four stays unknown", roles == set() and unknown == ["officers"],
          (roles, unknown))
    roles, unknown, _ = SP.parse_rel("Otherwise")
    check("relationship: a word that only starts like one of the four stays unknown", roles == set() and len(unknown) == 1,
          (roles, unknown))
    check("workflow: commit as Claude with [skip actions]", 'git -c user.name=Claude -c user.email=noreply@anthropic.com '
          'commit -q -m "[skip actions] ' in wf and "desk-bot" not in wf)


if __name__ == "__main__":
    main()

"""Smoke test for tools/bbgq/seal_coverage.py (coverage rule, seal entry 2026-12-22 item 8; ruling M7).

  V1 the script's list readers give the same flags as the readers (bbgdata.read_untouched, lsegdata._untouched) on
     every code of LOCK_LSEG_v5.json and every ticker of the Bloomberg list, old and new lists
  V2 mock request files (an LSEG template with the four functions, a Bloomberg template with tickers and BDH formulas, a
     csv list): with the NEW lists every code of the 45 markets is covered -> exit 0; with the OLD lists exactly the
     Korea futures, London cocoa, RUB and EM-yield codes are NOT covered -> exit 2; codes of other markets are not
     printed (SM1 Index, QC1 Index, CLc1, EUR=, BMUS10Y, US10YT=RR, SPX Index); an unlisted Bloomberg ticker of the 45
     markets and an EM local swap code are NOT covered even with the new lists; no number of a cell is printed
  V3 the real request templates in docs/data_requests (L8, L10, Bloomberg files 3 and 5): with the OLD lists NOT covered
     = exactly the 17 newly listed codes; with the NEW lists all covered
  V4 an unreadable file -> exit 1, one UNREADABLE line
  V6 (1.2.0, check MUST 1) fail closed without a list of forms: the checker's 12 codes, unrecognised plain codes with a
     token, the OIS form, OUTSIDE O9 for codes without a token (printed by name, numbers never), a tampered reviewed
     file refused, every template code printed; the templates: only P2's MALC1 / MNIC1 / MZNC1 NOT covered
  V5 (1.1.0, check M2) local-rate forms of the 19 bond markets are recognised and NOT covered, bare or with a yellow
     key, in any case: Bloomberg swaps / OIS (PZSWO5, KWSWO5, IRSWNI5, CCSWNI5, HFSW5 Curncy), money market (WIBR3M,
     TRLIB3M, SHIF3M Index, KWCDC Curncy), Datastream ECTRY3M / ECPLN3M, Workspace KRWCD3M= / JIBAR3M=; lower-case
     tickers recognised but NOT covered (bbgdata flags the exact string); unknown swap prefixes, unknown EC codes and
     ISO-plus-rate-word codes 'unsure' (NOT covered); developed forms (USSW10, BPSWS2, BBSW3M, ECUSD3M, ECJAP3M) and
     book FX (KRW=, KRW3M=, BRL1MNDF=) not printed; a file with any of them -> exit 2

python3 tests/seal_coverage_smoke.py     prints "SEAL COVERAGE SMOKE OK"
"""
import hashlib
import csv
import json
import os
import shutil
import sys
import tempfile

import openpyxl

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BBGQ = os.path.join(REPO, "tools", "bbgq")
LSEGD = os.path.join(REPO, "tools", "lseg")
sys.path[:0] = [BBGQ, os.path.join(BBGQ, "lib"), LSEGD]
import bbgdata  # noqa: E402
import lsegdata  # noqa: E402
import seal_coverage as SC  # noqa: E402

OLD_B = os.path.join(REPO, "tests", "data", "untouched_markets_lockv2.csv")
OLD_L = os.path.join(REPO, "tests", "data", "lseg_untouched_lockv5.csv")
NEW_B, NEW_L = SC.DEFAULT_BBG, SC.DEFAULT_LSEG
FAILS = []


def check(name, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else "  (%s)" % str(detail)[:900]))
    if not cond:
        FAILS.append(name)


def codes(lines, word):
    return sorted(l.split(" | ")[2] for l in lines if l.startswith("CODE |") and l.endswith(" | " + word))


def lseg_book(path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Futures"
    f = [('=RDP.HistoricalPricing("KTBc1","CLOSE","START:01-Jan-1990 INTERVAL:P1M SOURCE:RFV",,"RH:Timestamp")'),
         'formula: RDP.HistoricalPricing("<10TBc1>","CLOSE","START:01-Jan-1990 INTERVAL:P1M SOURCE:RFV")',
         '=RHistory("RUB=","BID.Timestamp;BID.Close","START:01-Jan-1990 INTERVAL:1MO",,"CH:Fd")',
         '=RHistory("TRY3M=","BID.Timestamp;BID.Close","START:01-Jan-1990 INTERVAL:1MO",,"CH:Fd")',
         '=RDP.Data("KR10YT=RR,US10YT=RR,PEN=","TR.BIDYIELD.date;TR.BIDYIELD","SDate=1990-01-01 Frq=M")',
         '=DSGRID("BMKO10Y,BMUS10Y,LCCc1","RY","1989-12-31","-0D","M","x","")',
         '=RDP.HistoricalPricing("CLc1","CLOSE","START:01-Jan-1990 INTERVAL:P1M")',
         '=RHistory("EUR=","BID.Timestamp;BID.Close","START:01-Jan-1990 INTERVAL:1MO")',
         '=RHistory("KRWIRS5Y=","BID.Timestamp;BID.Close","START:01-Jan-1990 INTERVAL:1MO")']
    for i, t in enumerate(f):
        ws.cell(2, 1 + 6 * i, "L99-%03d" % (i + 1))
        ws.cell(3, 1 + 6 * i, "label %d" % i)
        ws.cell(4, 1 + 6 * i, t)
        ws.cell(7, 1 + 6 * i, 1234.5678)                       # a number in the file: never printed
        ws.cell(8, 1 + 6 * i, "98.7654")
    wb.save(path)


def bbg_book(path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "3 RatesFutExtra"
    for i, (lab, tk) in enumerate([("Korea 3y 1st ?", "KE1 Comdty"), ("London cocoa ? 5", "QC5 Comdty"),
                                   ("Cocoa 1st", "CC1 Comdty"), ("USDTRY", "USDTRY Curncy"),
                                   ("USDTRY 1y fwd (not listed)", "USDTRY12M Curncy"), ("OMXS30 ?", "QC1 Index"),
                                   ("SMI fut", "SM1 Index"), ("S&P", "SPX Index"), ("Korea 10y yield", "GVSK10YR Index")]):
        ws.cell(2, 1 + 3 * i, lab)
        ws.cell(3, 1 + 3 * i, tk)
        ws.cell(4, 1 + 3 * i, "date")
        ws.cell(5, 1 + 3 * i, 4321.1234)
    ws.cell(10, 1, '=BDH("KAA1 Comdty","PX_LAST","19900101","")')
    wb.save(path)


def main():
    tmp = tempfile.mkdtemp(prefix="seal_cov_")
    try:
        print("V1 list readers = the readers")
        lv5 = json.load(open(os.path.join(REPO, "docs", "research", "lseg", "LOCK_LSEG_v5.json")))
        ids = [k.split("|", 1)[1].split("#")[0].split(":", 1)[1].rsplit("|", 1)[0] for k in lv5["series"]]
        ids += ["KTBc1", "RUB=", "KR10YT=RR", "BMKO10Y", "<LCCc1>", "PEN="]
        ok = True
        for lp in (OLD_L, NEW_L):
            d = os.path.join(tmp, "cfg_%d" % len(lp))
            os.makedirs(d)
            for f in os.listdir(LSEGD):
                if f.endswith(".csv"):
                    shutil.copy(os.path.join(LSEGD, f), d)
            shutil.copy(lp, os.path.join(d, "lseg_untouched.csv"))
            cfg, _ = lsegdata.load_config(d)
            pats = SC.read_lseg_list(lp)
            ok = ok and all(bool(lsegdata._untouched(cfg, c)) == bool(SC.lseg_flag(pats, c)) for c in ids)
        for bp in (OLD_B, NEW_B):
            ok = ok and SC.read_bbg_list(bp) == bbgdata.read_untouched(bp)[0]
        check("V1 same flags as lsegdata on %d LSEG codes and same Bloomberg list as bbgdata (old and new lists)" %
              len(ids), ok, "")

        print("V2 mock request files")
        lb, bb, cs = (os.path.join(tmp, n) for n in ("L99_request.xlsx", "R99_request.xlsx", "codes.csv"))
        lseg_book(lb)
        bbg_book(bb)
        open(cs, "w").write("code,note\nRUB1M=,x\nBMSA10Y,y\nHP:KTBc2|CLOSE,z\n7.25,number\n")
        L, code = SC.coverage([lb, bb, cs], NEW_B, NEW_L)
        txt = "\n".join(L)
        nc = codes(L, "NOT covered")
        check("V2 new lists: every listed code covered; NOT covered = only the unlisted USDTRY12M Curncy and the KRW "
              "swap code; exit 2", code == 2 and nc == ["KRWIRS5Y=", "USDTRY12M Curncy"], (code, nc))
        cov = codes(L, "covered")
        want = ["10TBC1", "BMKO10Y", "BMSA10Y", "CC1 Comdty", "GVSK10YR Index", "KAA1 Comdty", "KE1 Comdty", "KR10YT=RR",
                "KTBC1", "KTBC2", "LCCC1", "PEN=", "QC5 Comdty", "RUB1M=", "RUB=", "TRY3M=", "USDTRY Curncy"]
        check("V2 new lists: covered = Korea futures (both stores), London cocoa, RUB, EM yields, PEN=, LCCc1 ...",
              cov == want, cov)
        outs = {l.split(" | ")[2] for l in L if l.startswith("OUTSIDE |")}
        check("V2 other markets printed by name as OUTSIDE, never as CODE (SM1 Index, QC1 Index, CLc1, EUR=, BMUS10Y, "
              "US10YT=RR, SPX Index)", all(x in outs for x in ("SM1 Index", "QC1 Index", "CLC1", "EUR=", "BMUS10Y",
                                                             "US10YT=RR", "SPX Index")) and
              not any(l.startswith("CODE |") and x in l for l in L for x in ("SM1 Index", "QC1 Index", "CLC1",
                                                                            "| EUR= |", "BMUS10Y", "SPX Index")),
              sorted(outs))
        check("V2 no number of a cell printed", not any(x in txt for x in ("1234.5678", "98.7654", "4321.1234",
                                                                         "7.25")), "")
        L2, code2 = SC.coverage([lb, bb, cs], OLD_B, OLD_L)
        nc2 = codes(L2, "NOT covered")
        check("V2 old lists: NOT covered adds exactly the Korea futures, London cocoa QC5, KAA1 / KE1, RUB, KR10YT=RR, "
              "BMKO10Y, BMSA10Y; exit 2", code2 == 2 and nc2 == sorted(
                  ["10TBC1", "BMKO10Y", "BMSA10Y", "KAA1 Comdty", "KE1 Comdty", "KR10YT=RR", "KRWIRS5Y=", "KTBC1",
                   "KTBC2", "QC5 Comdty", "RUB1M=", "RUB=", "USDTRY12M Curncy"]), nc2)
        L3, code3 = SC.coverage([lb], NEW_B, NEW_L)
        check("V2 a file whose codes are all covered except the swap -> exit 2; without it exit 0",
              code3 == 2, code3)
        lb2 = os.path.join(tmp, "L98_ok.xlsx")
        wb = openpyxl.load_workbook(lb)
        wb.active.cell(4, 1 + 6 * 8, "label only")
        wb.save(lb2)
        L4, code4 = SC.coverage([lb2], NEW_B, NEW_L)
        check("V2 all covered -> exit 0, VERDICT may be given out", code4 == 0 and L4[-1].startswith(
            "VERDICT | may be given out"), L4[-3:])

        print("V3 real request templates")
        real = [os.path.join(REPO, "docs", "data_requests", *p) for p in (
            ("lseg_pull_2026-11-12", "L8_fixes_and_alternatives.xlsx"),
            ("lseg_pull_2026-11-12", "L10_rate_strips_swaps_guesses.xlsx"),
            ("bloomberg_v5", "3_Bloomberg_rates_credit_fx_monthly.xlsx"),
            ("bloomberg_v5", "5_Bloomberg_commodities_ext_monthly.xlsx"))]
        Lo, co = SC.coverage(real, OLD_B, OLD_L)
        Ln, cn = SC.coverage(real, NEW_B, NEW_L)
        want17 = sorted(["KTBC1", "LKTBC1", "10TBC1", "KE1 Comdty", "KAA1 Comdty"] +
                        ["QC%d Comdty" % n for n in range(1, 13)])
        check("V3 old lists: NOT covered = exactly the 17 newly listed codes (KTBc1, LKTBc1, 10TBc1, KE1, KAA1, "
              "QC1-QC12)", co == 2 and codes(Lo, "NOT covered") == want17, codes(Lo, "NOT covered"))
        check("V3 new lists: all covered, exit 0", cn == 0 and not codes(Ln, "NOT covered"), codes(Ln, "NOT covered"))

        print("V4 unreadable input")
        bad = os.path.join(tmp, "broken.xlsx")
        open(bad, "wb").write(b"not a workbook 12.5")
        Lb, cb = SC.coverage([bad], NEW_B, NEW_L)
        check("V4 unreadable -> exit 1, UNREADABLE line, nothing of the file printed",
              cb == 1 and any("UNREADABLE | BadZipFile" in l for l in Lb) and "12.5" not in "\n".join(Lb), Lb)

        print("V5 local-rate forms (1.1.0, check M2)")
        m2 = os.path.join(tmp, "m2_codes.csv")
        em = ["PZSWO5", "KWSWO5", "IRSWNI5", "CCSWNI5", "HFSW5 Curncy", "WIBR3M", "TRLIB3M", "SHIF3M Index",
              "KWCDC Curncy", "ECTRY3M", "ECPLN3M", "KRWCD3M=", "JIBAR3M=", "pzswo5", "wibr3m Index",
              "PZSW5 BGN Curncy", "kwcdc"]
        lower = ["ke1 comdty", "gvsk10yr index", "qc3 Comdty"]
        unsure = ["XQSW5 Curncy", "ECXYZ3M", "TWDBOR3M"]
        dev = ["USSW10 Curncy", "BPSWS2 Curncy", "BBSW3M Index", "ECUSD3M", "ECJAP3M", "KRW=", "KRW3M=", "BRL1MNDF=",
               "CDSW2 CMPN Curncy", "ADSWAP5 Curncy"]
        open(m2, "w").write("code\n" + "\n".join(em + lower + unsure + dev) + "\n")
        L5, c5 = SC.coverage([m2], NEW_B, NEW_L)
        nc5 = codes(L5, "NOT covered")
        normd = lambda x: x if x.endswith(("Curncy", "Index", "Comdty", "comdty", "index")) else SC.norm_code(x)
        want_nc = sorted({normd(x) for x in em + lower + unsure})
        check("V5 every local-rate form, lower-case ticker and unsure code is NOT covered; exit 2",
              c5 == 2 and sorted(set(nc5)) == want_nc, (c5, sorted(set(want_nc) ^ set(nc5))))
        t5 = "\n".join(L5)
        out5 = {l.split(" | ")[2] for l in L5 if l.startswith("OUTSIDE |")}
        check("V5 developed swaps / BBSW / developed EC codes and book FX codes: OUTSIDE by name, never CODE",
              all(normd(x) in out5 for x in dev) and not any(l.startswith("CODE |") and (" | %s | " % normd(x)) in l
                                                              for l in L5 for x in dev),
              [x for x in dev if normd(x) not in out5])
        mk = {l.split(" | ")[2]: l.split(" | ")[3] for l in L5 if l.startswith("CODE |")}
        check("V5 markets: PZSWO5 Poland, KWCDC Curncy Korea, ECTRY3M Turkey, JIBAR3M= South Africa, ke1 comdty Korea; "
              "XQSW5 / ECXYZ3M / TWDBOR3M unsure",
              mk.get("PZSWO5") == "Poland" and mk.get("KWCDC Curncy") == "Korea" and mk.get("ECTRY3M") == "Turkey" and
              mk.get("JIBAR3M=") == "South Africa" and mk.get("ke1 comdty") == "Korea" and
              all(mk.get(normd(x)) == SC.UNSURE for x in unsure), mk)
        check("V5 'ke1 comdty' is on the list in its exact form only: KE1 Comdty covered, ke1 comdty NOT covered",
              "KE1 Comdty" in SC.read_bbg_list(NEW_B) and "ke1 comdty" in nc5, "")
        L6, c6 = SC.coverage([m2], OLD_B, OLD_L)
        check("V5 with the old lists the same codes are NOT covered (no list holds a local rate)",
              sorted(set(codes(L6, "NOT covered"))) == want_nc and c6 == 2, sorted(set(codes(L6, "NOT covered"))))
        all_req = sorted(os.path.join(dp, f) for dp, _, fs in os.walk(os.path.join(REPO, "docs", "data_requests"))
                         for f in fs if f.endswith(".xlsx"))
        La, ca = SC.coverage(all_req, NEW_B, NEW_L)
        rec = sum(int(l.split("or related ")[1].split(" ")[0]) for l in La if l.startswith("COUNT |"))
        doubt = ["CHLR12M Index", "CHRR7D Index", "MXONBR Index"]
        check("V5/V6 all %d request templates (1.3.0): NOT covered = exactly the three doubtful policy-rate names "
              "(unsure, for the referee) and MALC1 / MNIC1 / MZNC1 (P2 probe); 840 recognised" % len(all_req),
              ca == 2 and rec == 840 and codes(La, "NOT covered") == sorted(doubt + ["MALC1", "MNIC1", "MZNC1"]) and
              sorted(l.split(" | ")[2] for l in La if l.startswith("CODE |") and "unsure" in l) == doubt,
              (ca, rec, codes(La, "NOT covered")))
        bad_t = ("P2_probe_futures_indexes_econ.xlsx", "2_Bloomberg_econ_policy_monthly.xlsx")
        others = [p for p in all_req if not p.endswith(bad_t)]
        Lo2, co2 = SC.coverage(others, NEW_B, NEW_L)
        check("V6 the other %d templates: exit 0, may be given out" % len(others),
              co2 == 0 and Lo2[-1].startswith("VERDICT | may be given out"), codes(Lo2, "NOT covered"))
        nprint = sum(1 for l in La if l.startswith(("CODE |", "HELD |", "OUTSIDE |")))
        ncount = sum(int(l.split("| codes ")[1].split(" ")[0]) for l in La if l.startswith("COUNT |"))
        check("V6 every code of every template printed by name (%d lines = %d codes)" % (nprint, ncount),
              nprint == ncount, (nprint, ncount))

        print("V6 fail closed without a list of forms (1.2.0, check MUST 1; 1.3.0 strict allow-list, RM1 / RS1)")
        m6 = os.path.join(tmp, "m6_codes.csv")
        checker = ["KWFR1C Curncy", "SAFR1C Curncy", "SAFR3C Curncy", "KRBO3M Index", "PREDI360 Index", "OD1 Comdty",
                   "ODF7 Comdty", "KWBS5 Curncy", "KOCD91D", "SAJIBAR3", "POWIB3M", "TKIBK3M"]
        rm1 = ["TFT1 Comdty", "TFC1 Comdty", "TFc1", "DI1F27", "CDI=", "TUIBOR3M Index", "MAKLIB3M Index", "DTFA Index"]
        plain_tok = ["THBX9Q", "PLZZ7"]                 # unrecognised plain codes with a token of the 45 -> unsure
        ois = ["TYSO1 Curncy"]                          # S2 C3: OIS form <prefix>SO<n> of the 19
        never_seen = ["ABCDE7", "FOOBAR1 Index"]        # invented, no token: 1.3.0 -> unsure (O9 clears nothing)
        open(m6, "w").write("code\n" + "\n".join(checker + rm1 + plain_tok + ois + never_seen) +
                            "\n12.75\n\"=DSGRID(\"\"906196\"\",\"\"X\"\")\"\n")
        L6, c6 = SC.coverage([m6], NEW_B, NEW_L)
        nc6 = set(codes(L6, "NOT covered"))
        for x in checker + rm1:
            check("V6 %s code %s -> NOT covered" % ("RM1" if x in rm1 else "checker's", x), normd(x) in nc6,
                  [l for l in L6 if normd(x) in l])
        check("V6 unrecognised plain codes with a token (THBX9Q, PLZZ7) -> CODE unsure, NOT covered",
              all(normd(x) in nc6 for x in plain_tok) and
              all(any(l.startswith("CODE |") and normd(x) in l and "unsure" in l for l in L6) for x in plain_tok), L6)
        check("V6 S2 C3: TYSO1 Curncy (OIS of the 19) -> Turkey, NOT covered",
              any(l == "CODE | BBG | TYSO1 Curncy | Turkey | NOT covered" for l in L6), "")
        check("V6 1.3.0: invented never-seen codes (ABCDE7, FOOBAR1 Index) -> unsure, NOT covered",
              all(any(l.startswith("CODE |") and normd(x) in l and "unsure" in l and l.endswith("NOT covered")
                      for l in L6) for x in never_seen), [l for l in L6 if "ABCDE7" in l or "FOOBAR1" in l])
        check("V6 RS1: a numeric Datastream code in a formula -> unsure, NOT covered, printed as [number]; a number "
              "in a cell is no code", any(l.startswith("CODE | LSEG | [number] | unsure") for l in L6) and
              "906196" not in "\n".join(L6) and "12.75" not in "\n".join(L6), [l for l in L6 if "number" in l])
        check("V6 a file with NOT covered codes -> exit 2", c6 == 2, c6)
        m7 = os.path.join(tmp, "m7_codes.csv")
        ok7 = ["KE1 Comdty", "CLc1", "EUR=", "USSO1 Curncy", "KOSPI Index", "SPX Index"]
        open(m7, "w").write("code\n" + "\n".join(ok7) + "\n")
        L7, c7 = SC.coverage([m7], NEW_B, NEW_L)
        check("V6 a file of covered + pinned-outside + definite-rule codes only -> exit 0, may be given out",
              c7 == 0 and L7[-1].startswith("VERDICT | may be given out"), L7)
        m8 = os.path.join(tmp, "m8_codes.csv")
        open(m8, "w").write("code\n" + "\n".join(ok7 + ["FOOBAR1 Index"]) + "\n")
        L8, c8 = SC.coverage([m8], NEW_B, NEW_L)
        check("V6 the same file plus one never-seen code -> the verdict is blocked (exit 2)", c8 == 2, L8[-1])
        bad_csv = os.path.join(tmp, "outside_tampered.csv")
        shutil.copy(SC.OUTSIDE_FILE, bad_csv)
        open(bad_csv, "a").write("BBG,THBX9Q,planted\n")
        orig_file = SC.OUTSIDE_FILE
        SC.OUTSIDE_FILE = bad_csv
        try:
            Lt, ct = SC.coverage([m7], NEW_B, NEW_L, bad_csv)
        finally:
            SC.OUTSIDE_FILE = orig_file
        check("V6 a reviewed-names file that is not the pinned one -> refusal, exit 1", ct == 1 and
              "not the pinned reviewed list" in Lt[-1], Lt)
        rv = SC.read_outside()
        rows_rv = list(csv.DictReader(open(SC.OUTSIDE_FILE, newline="", encoding="utf-8")))
        check("V6 reviewed file: 1,287 rows, no duplicate, each with a reason; pinned sha256 410cde05... matches",
              len(rows_rv) == len(rv) == 1287 and all(rv.values()) and SC.OUTSIDE_FILE_SHA ==
              "410cde05dbc178f7166a7bb1da7f68c34d9051047609a1305b4325bf55e0a1d4" and
              hashlib.sha256(open(SC.OUTSIDE_FILE, "rb").read()).hexdigest() == SC.OUTSIDE_FILE_SHA, len(rows_rv))
        check("V6 the reviewed file names none of the checker's / RM1 codes, no MAL / MZN / MNI code and not the three "
              "doubtful policy-rate names", not any(k[1] in checker + rm1 + doubt or k[1] in ("MALC1", "MZNC1", "MNIC1")
                                                    for k in rv), "")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("SEAL COVERAGE SMOKE OK" if not FAILS else "SEAL COVERAGE SMOKE FAILED: " + ", ".join(FAILS))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())

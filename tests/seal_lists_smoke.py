"""Smoke test of the set-aside lists after the seal entry 2026-12-22 (gm/CHANGES.md first entry, items 2, 4 and 10;
referee's ruling docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md sections 2, 4 and M2). Names and hashes only; no data.

  L1 frozen copies tests/data/*_lockv2/_lockv5.csv = the lists of lock v2 / v5 (sha256 95bce64e..., 17ec5fb3...)
  L2 the repo lists = the frozen lists + exactly the lines of the ruling's section 4 (parts A and B), read from the ruling
     itself, appended in order; registered new sha256 = the pins of tools/bbgq/jobs/seal_rebuild_v1.py; 374 rows / 283
     tickers and 360 / 269 before; both readers load the new lists
  L3 every added Bloomberg ticker and every new LSEG code form is flagged by the readers' own rules (bbgdata
     read_untouched, lsegdata load_config / _untouched); PEN=, HP:LCCc1 and the old rows stay flagged; every reason of an
     added row ends "(related instrument)" or names the market
  L4 STOP rule (entry item 10): no new line flags a series the engine, a registered spec, the LSEG config lists, the
     weekly or monitor stores read: applied to the 4,608 stored ids of LOCK_LSEG_v5.json (only KTBc1 and 10TBc1 are
     newly flagged), to every code token of tools/lseg/*.csv and *.py, the weekly / monitor builders and jobs,
     tools/bbgq/lib/*.py, gm/*.py, docs/research/specs/*.md, and to a fixed list of codes that must stay visible
  L5 every place in the repo that pins the old list hashes (tools/bbgq/jobs/gm_b1_v1.py, gm_b2_v1.py, gm_postb2_v1.py,
     the LOCK files) is unchanged (registered PC jobs byte-identical: sha256 pinned here)

python3 tests/seal_lists_smoke.py     prints "SEAL LISTS SMOKE OK"
"""
import csv
import glob
import hashlib
import io
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BBGQ = os.path.join(REPO, "tools", "bbgq")
LSEGD = os.path.join(REPO, "tools", "lseg")
sys.path[:0] = [os.path.join(BBGQ, "lib"), LSEGD]
import bbgdata  # noqa: E402
import lsegdata  # noqa: E402

OLD = {"untouched_markets.csv": ("tests/data/untouched_markets_lockv2.csv",
                                 "95bce64e4313716abc0297796272db77b4a5ed505c0f90a0f2e553ae92395454"),
       "lseg_untouched.csv": ("tests/data/lseg_untouched_lockv5.csv",
                              "17ec5fb38c2cc3b3f337adac2478d04c100fb949bcbcfe159fd53f26ef705185")}
NEW = {"untouched_markets.csv": ("tools/bbgq/untouched_markets.csv",
                                 "c2b9d0a08a6a13511b68371c8629c3ccb9f6d812b0fb07624754da94d1886cdb"),
       "lseg_untouched.csv": ("tools/lseg/lseg_untouched.csv",
                              "57c828a621b65e558a3fbb126f34405f348ae93db1706b73c1ee24b8ed1e039b")}
ADDED_BBG = ["KE1 Comdty", "KAA1 Comdty"] + ["QC%d Comdty" % n for n in range(1, 13)]
FLAG_LSEG = ["KTBc1", "10TBc1", "LKTBc1", "<KTBc1>", "KTBc2", "10TBc3", "RUB=", "RUB1M=", "RUB3M=", "RUB12M=",
             "RUB1MNDF=", "RUB1MO=", "KR10YT=RR", "ZA10YT=RR", "CN10YT=RR", "IN5YT=RR", "TR2YT=RR", "RU10YT=RR",
             "BR10YTIL=RR", "MX30YT=RR", "BMKO10Y", "BMCH10Y", "BMTA10Y", "BMSA10Y", "BMTK10Y", "BMRS10Y", "BMPO05Y",
             "BMHN03Y", "BMCB10Y",
             "PEN=", "TRY3M=", "LCCc1", "CCc1", "LAHCASH", "GSCCTOT"]          # last row: held back before already
VISIBLE = ["EUR=", "JPY=", "GBP=", "KRW=", "BRL=", "MXN=", "ZAR=", "US10YT=RR", "DE10YT=RR", "JP10YT=RR",
           "CA10YT=RR", "AU10YT=RR", "US2YT=RR", "GB10YT=RR", "BMUS10Y", "BMJP10Y", "BMUK10Y", "BMBD10Y", "BMCN10Y",
           "BMCN02Y", "BMAU10Y", "BMSW10Y", "BMNW03Y", "BMFR10Y", "BMIT10Y", "BMES10Y", "BMNZ10Y", "BMSD10Y",
           "TYc1", "FGBLc1", "JGBc1", "CLc1", "LCOc1", "GCc1", "HGc1", "EDc1", "FEIc1", "SRAc1", "CONFc1", "BAXc1",
           "USDAM3L10Y=", "EURAB6E10Y=", "USD2YOIS=", "GBP2YOIS=", "JPY2YOIS=", "USCPIZ10Y=", ".SPX", ".KS200",
           "KOCONPRCF", "CHCONPRCF", "TOTMKKO", "TOTMKTA", "USSP500", "EUREON1Y=", "KTB", "RUBBER"]
VISIBLE_BBG = ["QC1 Index", "SM1 Index", "KM1 Index", "IK1 Comdty", "W 1 Comdty", "TY1 Comdty", "KOSPI Index",
               "USDKRW Curncy", "USDBRL Curncy", "CL1 Comdty", "QS1 Index"]
FAILS = []


def check(name, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else "  (%s)" % str(detail)[:700]))
    if not cond:
        FAILS.append(name)


def sha(rel):
    return hashlib.sha256(open(os.path.join(REPO, rel), "rb").read()).hexdigest()


def ruling_lines():
    """The code-block lines of section 4 of the ruling: (bbg part A, bbg part B, lseg)."""
    txt = open(os.path.join(REPO, "docs", "research", "b3", "REFEREE_SEAL_KOREA_RUB_EM.md"), encoding="utf-8").read()
    sec = txt.split("## 4. Exact lines to add", 1)[1].split("## 5.", 1)[0]
    blocks = re.findall(r"```\n(.*?)```", sec, re.S)
    return blocks[0], blocks[1], blocks[2]


def main():
    print("L1 frozen copies")
    for k, (rel, h) in OLD.items():
        check("L1 %s = the %s list (sha256 %s...)" % (rel, "lock v2" if "markets" in k else "lock v5", h[:8]),
              sha(rel) == h, sha(rel))
    lv2 = json.load(open(os.path.join(REPO, "docs", "research", "bbg", "LOCK_v2.json")))
    lv5 = json.load(open(os.path.join(REPO, "docs", "research", "lseg", "LOCK_LSEG_v5.json")))
    check("L1 the lock files name the frozen hashes", lv2["config"]["untouched_markets.csv"] == OLD[
        "untouched_markets.csv"][1] and lv5["config"]["lseg_untouched.csv"] == OLD["lseg_untouched.csv"][1], "")

    print("L2 new lists = frozen + the ruling's lines")
    a, b, l = ruling_lines()
    new_b = open(os.path.join(REPO, NEW["untouched_markets.csv"][0]), "rb").read()
    new_l = open(os.path.join(REPO, NEW["lseg_untouched.csv"][0]), "rb").read()
    old_b = open(os.path.join(REPO, OLD["untouched_markets.csv"][0]), "rb").read()
    old_l = open(os.path.join(REPO, OLD["lseg_untouched.csv"][0]), "rb").read()
    check("L2 Bloomberg list = frozen list + part A + part B of the ruling, in order (user's 'ok' to part B)",
          new_b == old_b + (a + b).encode("utf-8"), "")
    check("L2 LSEG list = frozen list + the four lines of the ruling", new_l == old_l + l.encode("utf-8"), "")
    for k, (rel, h) in NEW.items():
        check("L2 %s sha256 = registered new %s..." % (rel, h[:8]), sha(rel) == h, sha(rel))
    src = open(os.path.join(BBGQ, "jobs", "seal_rebuild_v1.py"), encoding="utf-8").read()
    check("L2 the rebuild job pins the same old / new list hashes", all(h in src for _, h in list(OLD.values()) +
                                                                       list(NEW.values())), "")
    rows_n = list(csv.DictReader(io.StringIO(new_b.decode())))
    rows_o = list(csv.DictReader(io.StringIO(old_b.decode())))
    check("L2 Bloomberg list 360 rows / 269 tickers -> 374 / 283",
          (len(rows_o), len({r["ticker"].strip() for r in rows_o}), len(rows_n),
           len({r["ticker"].strip() for r in rows_n})) == (360, 269, 374, 283),
          (len(rows_o), len(rows_n)))
    unt, _ = bbgdata.read_untouched(os.path.join(REPO, NEW["untouched_markets.csv"][0]))
    cfg, paths = lsegdata.load_config(LSEGD)
    check("L2 readers load the new lists (283 tickers; 8 LSEG patterns = 4 old + 4 new)", len(unt) == 283 and len(cfg["untouched"]) == 8
          and paths["lseg_untouched.csv"] == os.path.join(LSEGD, "lseg_untouched.csv"), (len(unt), len(cfg["untouched"])))

    print("L3 flags")
    check("L3 every added Bloomberg ticker is on the list with a '(related instrument)' reason naming Korea or cocoa",
          all(t in unt and unt[t].endswith("(related instrument)") and ("(Korea)" in unt[t] or "cocoa)" in unt[t])
              for t in ADDED_BBG), {t: unt.get(t) for t in ADDED_BBG})
    check("L3 Bloomberg tickers that must stay visible are not on the list (QC1 Index = OMXS30, SM1 Index = SMI, ...)",
          not any(t in unt for t in VISIBLE_BBG), [t for t in VISIBLE_BBG if t in unt])
    miss = [c for c in FLAG_LSEG if not lsegdata._untouched(cfg, c)]
    check("L3 LSEG: Korea futures, RUB, Workspace EM yields, Datastream EM benchmarks flagged; PEN=, LCCc1 and older "
          "rows still flagged", not miss, miss)
    cfg_old = {"untouched": [(re.compile(r["pattern"].strip()), r["reason"].strip()) for r in csv.DictReader(
        io.StringIO(old_l.decode())) if not r["pattern"].startswith("#")]}
    check("L3 PEN=, LCCc1, TRY3M= were already flagged by the old list (behaviour unchanged)",
          all(lsegdata._untouched(cfg_old, c) for c in ("PEN=", "LCCc1", "TRY3M=", "CCc1")), "")
    check("L3 the Korea futures, RUB and EM-yield codes were NOT flagged by the old list (the gap)",
          not any(lsegdata._untouched(cfg_old, c) for c in ("KTBc1", "10TBc1", "LKTBc1", "RUB=", "KR10YT=RR",
                                                             "BMKO10Y")), "")

    print("L4 STOP rule: nothing the engine, a spec, a config or a store reads is newly flagged")
    vis = [c for c in VISIBLE if lsegdata._untouched(cfg, c)]
    check("L4 fixed list of codes that must stay visible: none flagged", not vis, vis)
    newly = []
    for k in lv5["series"]:
        sid = k.split("|", 1)[1].split("#")[0]
        code = sid.split(":", 1)[1].rsplit("|", 1)[0]
        if lsegdata._untouched(cfg, code) and not lsegdata._untouched(cfg_old, code):
            newly.append(code)
    old_n = sum(1 for k in lv5["series"] if lsegdata._untouched(cfg_old, k.split("|", 1)[1].split("#")[0]
                                                                .split(":", 1)[1].rsplit("|", 1)[0]))
    check("L4 LOCK_LSEG_v5.json 4,608 stored ids: old list flags 269 (= the lock's untouched_series), new list adds "
          "exactly KTBc1 and 10TBc1 (269 -> 271)", len(lv5["series"]) == 4608 and old_n == 269 and
          sorted(newly) == ["10TBc1", "KTBc1"] and lv5["counts"]["untouched_series"] == 269, (old_n, newly))
    srcs = (glob.glob(os.path.join(LSEGD, "*.csv")) + glob.glob(os.path.join(LSEGD, "*.py")) +
            glob.glob(os.path.join(LSEGD, "jobs", "*.py")) + glob.glob(os.path.join(BBGQ, "lib", "*.py")) +
            glob.glob(os.path.join(REPO, "gm", "*.py")) + glob.glob(os.path.join(REPO, "docs", "research", "specs",
                                                                                 "*.md")) +
            [os.path.join(REPO, "docs", "data_requests", "build_lseg_monitor.py"),
             os.path.join(BBGQ, "jobs", "mon_lseg_v1.py"), os.path.join(BBGQ, "live_sources.csv")])
    srcs = [s for s in srcs if os.path.exists(s) and not s.endswith("lseg_untouched.csv")]
    tok = re.compile(r"[<A-Za-z0-9.=_^>\-]+")
    hits = {}
    for s in srcs:
        for t in tok.findall(open(s, encoding="utf-8", errors="replace").read()):
            for part in re.split(r"[:|#]", t):
                c = part.strip()
                if c and lsegdata._untouched(cfg, c) and not lsegdata._untouched(cfg_old, c):
                    hits.setdefault(c, set()).add(os.path.relpath(s, REPO))
    check("L4 no code token of the engine, the specs, the LSEG config lists, the weekly / monitor builders and jobs is "
          "newly flagged (%d files)" % len(srcs), not hits, hits)
    bbg_hits = [(t, os.path.relpath(s, REPO)) for s in srcs + glob.glob(os.path.join(BBGQ, "jobs", "gm_*.py"))
                for t in ADDED_BBG if re.search(r"(?<![A-Z0-9])%s" % re.escape(t), open(s, errors="replace").read())]
    check("L4 no added Bloomberg ticker is read by gm/, the lib modules, live_sources.csv, the specs or a gm_* job",
          not bbg_hits, bbg_hits)

    print("L5 pins of the old lists")
    for rel in ("tools/bbgq/jobs/gm_b1_v1.py", "tools/bbgq/jobs/gm_b2_v1.py", "tools/bbgq/jobs/gm_postb2_v1.py"):
        check("L5 %s still pins the OLD LSEG list" % rel, OLD["lseg_untouched.csv"][1] in open(
            os.path.join(REPO, rel)).read(), "")
    check("L5 b3_datacheck_v2.py unchanged (sha256 a8474fdb...607228 as queued)",
          sha("tools/bbgq/jobs/b3_datacheck_v2.py").startswith("a8474fdb") and
          sha("tools/bbgq/jobs/b3_datacheck_v2.py").endswith("607228"), sha("tools/bbgq/jobs/b3_datacheck_v2.py"))
    check("L5 readers unchanged (bbgdata-1.2.0 0b26bb21..., lsegdata-1.0.0 0d1b500d...)",
          sha("tools/bbgq/lib/bbgdata.py").startswith("0b26bb21") and sha("tools/lseg/lsegdata.py").startswith("0d1b500d"),
          "")
    print("SEAL LISTS SMOKE OK" if not FAILS else "SEAL LISTS SMOKE FAILED: " + ", ".join(FAILS))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())

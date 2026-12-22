# Referee ruling: set-aside lists, Korea bond futures, rouble and EM-yield codes (and one more gap: London cocoa)

Referee: Opus. I did not propose this change, did not build or check the B3 stage-1 job, and do not build the change.
Date 2026-12-22. Objects: `docs/research/b3/PROPOSAL_SEAL_KOREA_RUB_EM.md` (lead), `docs/research/b3/SEAL_GAP_KOREA_2026-12-21.md`
(builder's facts), `docs/research/b3/CHECK_B3_DATACHECK_V1.md` (S5 and the RECHECK of v2), `STAGE1_DATA_CHECK.md`, both lists,
both readers, `LOCK_v2.json`, `LOCK_LSEG_v5.json`, `META_lseg_v5_2026-11-27.csv`, the 2026-11-27 LSEG data entry,
TESTING_PROTOCOL 7.14, the robustness draft B3, the request builders under `docs/data_requests/` and the job reports in
`tools/bbgq/results/`.

What I did: I read names, codes, dates, counts and status words in the repo only. I computed no value, return or statistic
of any series. Two checks used code only, never data:
- I applied the current LSEG patterns to the 4,608 stored series ids of `LOCK_LSEG_v5.json`. I got 269 flagged, which
  equals the lock's `untouched_series` 269, so my reading of how the patterns are applied is right. I then applied the
  new patterns to the same ids and to every code in the LSEG config lists, the weekly and monitor builders, `gm/*.py` and
  `docs/research/specs/*.md`.
- I ran the smoke tests on a scratch copy of the repo with the lists changed (mock data only). The result is in fact F8.

## Verdict: APPROVED WITH CORRECTIONS

The gap is real, and closing it is right. The proposal's Korea and rouble lines are correct. Its EM-yield line is right
but too narrow. The proposal misses one gap of exactly the same kind: London cocoa on Bloomberg.

The procedure needs four things the proposal does not have:
- the new locks are built BESIDE the old ones, not over them;
- the tests that pin the old list hashes are kept working;
- the rebuild gates are spelled out;
- a separate yes from the user for London cocoa.

## 1. Facts verified

| # | claim (proposal / facts note) | verified? | evidence |
|---|---|---|---|
| F1 | The 45 markets = `tools/bbgq/untouched_markets.csv`, 360 rows, 269 tickers, sha256 `95bce64e...92395454` (= the `CONFIG untouched_markets.csv` line of the v2 build) | yes | file; `bbg_visit_merge_v1.txt` 239, 254 |
| F2 | `tools/lseg/lseg_untouched.csv` sha256 `17ec5fb3...ef705185` = LOCK_LSEG_v5 `config` | yes | file; `LOCK_LSEG_v5.json` |
| F3 | `KE1 Comdty`, `KAA1 Comdty` are in Bloomberg lock v2, status ok, NOT flagged (bbgdata flags by exact ticker string in every file and sheet; neither ticker is in the list) | yes | `bbgdata.py` 616; `bbg_visit_merge_v1.txt` 2656-2657 (R10 / R8) |
| F4 | `HP:KTBc1|CLOSE` (M, 1999-09-30..2010-12-31, 136 / 190) and `HP:10TBc1|CLOSE` (M, 2008-02-29..2010-12-31, 16 / 190) are stored in LSEG lock v5, NOT flagged; `HP:LKTBc1` is an `empty` catalog row (not stored) | yes | `META_lseg_v5` 3319, 3617; `LOCK_LSEG_v5.json`; `lseg_build_v5.txt` 706 |
| F5 | No RUB code and no EM 10-year yield code was ever requested on LSEG; no failed catalog row matches either | yes | builders `build_lseg_pull*.py`, `build_lseg_monitor.py`; the 496 `FAILED` lines of `lseg_build_v5.txt` (only LKTBc1 matches any new pattern) |
| F6 | Value-derived counts printed for Korea: KE1 `[JUMP(1)]`, KAA1 `[SHORT,STALE(2),NONPOS(12)]`, design years only; the LSEG `GAP` line for 10TBc1 counts missing months from observation dates, not values | yes | `bbg_visit_merge_v1.txt` 525; `lseg_check_v3.py` 148-160; `lseg_check_v1..v3.txt` 157 |
| F7 | No engine path, registered spec or LSEG config reads KE1, KAA1, KTBc1, 10TBc1 | yes | search of `gm/`, `tools/bbgq/lib`, `tools/bbgq/live_sources.csv`, `tools/lseg/*.csv`, `docs/research/specs`, `tools/bbgq/jobs/gm_*.py`: no hit |
| F8 | (new) Changing the lists in the repo breaks tests that pin the old hashes | yes, measured | Scratch copy with the LSEG list changed: 13 checks FAIL in `b1_curve_smoke`, `b2_batch_smoke`, `postb2_smoke`. Those finished jobs pin `lseg_untouched.csv` = `17ec5fb3...` (`gm_b1_v1.py` 62, `gm_b2_v1.py` 63, `gm_postb2_v1.py` 65), and the tests copy `tools/lseg/*.csv` into the job's lib. With only the Bloomberg list changed, `a1_panel`, `a2_batch`, `core_v1`, `diag_a2`, `diag_preb`, `b1`, `b2` and `postb2` smoke tests pass, but `b3_datacheck_smoke` fails S5a (it expects "held-back flag no") and would fail S5c (it expects "NOT covered") |
| F9 | (new) An in-place rebuild would break registered gates | yes | The freeze record (`FREEZE_2026-11-28.json`) pins `bloomberg_lock_v2` and `a1_panel_id`. `a1_panel.panel_id()` hashes the lock id into the panel id. `gm_site_export_v3.py` 263 and 299 and `holdout.py` 146 stop when the store's lock id or the rebuilt A1 panel id differs from the freeze record. `b1_curve`, `b2_batch`, `diag_preb` and `repairs2` pin `LOCK_LSEG_v5` |

The proposal's question "check the EXTRA and seal_warning logic against both catalogs":
- The v2 job's EXTRA line lists flagged rows outside the registered tickers, and codes matched by its own
  `lseg_market_of()`.
- Neither looks for unflagged rows of OTHER instruments, apart from the five fixed Korea keys and the RUB / EM-yield
  shapes.
- So the job could not have found London cocoa. Section 2 below is the complete search.

## 2. Completeness: every instrument of the 45 markets in either store, and where the line is

Line drawn: a series is "another instrument of one of the 45 markets" when it is a price, rate or quote of a tradable
instrument whose underlying is that market. That means:
- for a commodity: the same commodity, any exchange, contract, index or currency;
- for a currency: the same currency against any currency, at any tenor, including NDFs, forwards, implied vols and risk
  reversals;
- for a bond market: the same government's local-currency rates, at any tenor, including bond futures and local swap
  rates.

Four kinds of series are NOT instruments of one of the 45 markets, and are not flagged:
1. country statistics: CPI, PMI, GDP, IP, unemployment, policy rates, reserves. STAGE1 s2 registers these as support
   inputs, which are not set aside.
2. equity indexes and equity-index futures of the same countries. That is another asset class; equities were never set
   aside, and several are book markets.
3. hard-currency sovereign credit (USD CDS, EM USD aggregate, CDX EM). That is another market, not the local-currency
   bond.
4. multi-market composites.

Flagging any of these would redefine the 11-November set-aside list, not close a hole in it. Composites made mostly of
set-aside markets get a note (S2), not a flag.

### 2a. Unflagged series that ARE instruments of the 45 markets (must be flagged)

| code | store | lock / status | flagged now | read by engine / spec / config / weekly / past job | action |
|---|---|---|---|---|---|
| `KE1 Comdty` PX_LAST (Korea 3y bond future) | Bloomberg file 3 RatesFutExtra, source R10 | lock v2, ok, 1999-09..2010-12, 136 design months | no | no (F7); data-check jobs only (inventory, check, visit check) | add (Korea) |
| `KAA1 Comdty` PX_LAST (Korea 10y bond future) | Bloomberg file 3 RatesFutExtra, source R8 | lock v2, ok, 2008-02..2010-12, 35 | no | no | add (Korea) |
| `HP:KTBc1|CLOSE` M | LSEG L8-138 | lock v5, ok, 136 / 190 | no | no | pattern (Korea) |
| `HP:10TBc1|CLOSE` M | LSEG L10-135 | lock v5, ok, 16 / 190 | no | no | pattern (Korea) |
| `HP:LKTBc1|CLOSE` M | LSEG L8-139 | catalog row, `empty`, not stored | no | no | pattern (Korea; flags the empty row too) |
| `QC1 Comdty` PX_LAST, OPEN_INT, PX_VOLUME, FUT_AGGTE_OPEN_INT, FUT_AGGTE_VOL (London cocoa, 1st) | Bloomberg file 5 ComFront, source R11 | lock v2, ok, 1989-01 (aggregates 1995-01)..2010-12 | no | no (no hit for `QC`, `London cocoa` in gm/, lib, specs, jobs) | add (cocoa), on the user's yes (section 5) |
| `QC2`-`QC11 Comdty` PX_LAST (London cocoa 2-11) | Bloomberg file 5 ComCurve (QC2, 5, 7 from R11; QC3, 4, 6, 8-11 first pull) | lock v2, ok, 1989..2010 (QC11 from 2005-03) | no | no | add (cocoa), on the user's yes |
| `QC12 Comdty` PX_LAST | Bloomberg file 5 ComCurve | catalog row, `empty` | no | no | add (cocoa), on the user's yes |

Why London cocoa is inside the line:
- The registered market is "cocoa", and London cocoa is a futures contract on the same commodity.
- The LSEG list already holds London cocoa back: the pattern holds `LCC`, and `HP:LCCc1` is flagged in lock v5.
- gm/CHANGES.md (pre-B diagnostics, correction 2) refused to compute the C5-D2 line because "cocoa (HP:LCCc1, HP:CCc1)
  ... are held-back (untouched) instruments" (`diag_preb.py` 71).
- So the project already treats London cocoa as part of the cocoa set-aside. Only the Bloomberg copy slipped, because
  the Bloomberg list was written per market ticker (`CC`) and file 5's extra roots were requested later as guesses
  ("London cocoa ?").
- `QC1 Index` (DailyFutures) is the OMXS30 equity future, a different ticker string. It is not flagged and must not be.

Everything else checked for the 45 markets is already flagged or outside the line:

| family checked | Bloomberg | LSEG |
|---|---|---|
| 11 commodities: front, curve, daily, ER indexes | all `CC LH FC KW SM BO LA LX LN LL QS` generics in Curves / ComFront / ComCurve / DailyFutures, `SPGS..P` and `BCOM..` single-commodity ER indexes of the 11, LME `LMAHDY`, `LMAHDS03`, `LMNIDS03`, `LMZSDS03` flagged | `HP:` CC LH FC KW SM BO LGO c-codes, LME `DS:L(AH|ZZ|NI|ED)(CASH|3MTH)`, `GS(CC|LH|FC|KW|GO|IA|IK|IZ|IL)(TOT|EXR)` flagged; London cocoa `LCCc` flagged |
| commodity look-alikes, not one of the 11 | `SM1 Index` = SMI equity future; `IK1 Comdty` = BTP future; `KE1` = Korea bond future, not Kansas wheat; Chicago wheat `W`, soybeans `S`, live cattle `LC`, copper `HG` / `LMCADY` / `LMCADS03`, palm oil `KO`, rapeseed `IJ`, milling wheat `CA`, robusta `DF`: other commodities | Chicago wheat, soybeans, live cattle contracts (`DS:<W..>`, `<S..>`, `<LC..>`), copper, `GSCN` corn, `GSWH` wheat, `GSSO` soybeans: other commodities |
| LME stocks (`NLSAA Index` aluminium stocks) | not flagged: an inventory statistic, not a price (kind 1 of the line). Kept out | - |
| 15 currencies: spot, daily spot, forwards / NDFs, vols / RR / BF | `USD<ccy>`, CNH, NDF tickers `CCN CHN CLN IHN IRN MRN NTN PPN THB TRY PLN HUF CZK RUB` 1M/3M/12M, CNH / INR / TRY vol surfaces flagged | the 14 non-RUB currencies (incl. CNH) flagged by the currency pattern; RUB never pulled |
| currencies outside the 15 | KRW, BRL, MXN, ZAR, ILS, SGD, HKD (book or other markets) | the same; ILS, SGD, HKD held back on LSEG by the wider "not traded" line (pre-existing, outside this change) |
| 19 bond markets: yields | `YieldsExtra` 2y / 3y / 10y and `DailyRates` 10y of the 19 flagged (MASB = Singapore, HKGG = Hong Kong, GISR = Israel: not among the 19) | none pulled (RD / HP yield RICs exist only for AU BE CA CH(Swiss) DE DK ES FR GB IT JP NL NO NZ SE US; Datastream `BM..` benchmarks only for developed markets) |
| 19 bond markets: futures, swaps, 3m rates | only KE1 / KAA1 (2a); no EM swap, no EM `SpotRates3m` | only KTBc1 / 10TBc1 / LKTBc1 (2a); no EM swap, no EM `EC<ccy>3M` |
| kind 1: statistics and policy rates | EconIntl CPI / PMI / IP of CN KR TW IN ID TR PL RU BR MX; PolicyMoney Selic, RBI, BoK, LPR, TUBR1W, BI, NBP: not flagged (STAGE1 support inputs) | `DS:<cc>CONPRCF`, `GDP...D`, `IPTOT`, `OL..Q`, `UN%TOTQ` for KO CH IN BR MX; `.CESIEM`, `.CESICNY`: not flagged |
| kind 2: equities | EquityIndexes (MEXBOL, IPSA, COLCAP, SPBLPGPT, IMOEX, TOP40, HSCEI, TWSE, FBMKLCI, SET, PCOMP, MXEF ...), DailyFutures (KM1, TW1, FT1, IS1, IH1, XU1, BZ1, MES1 Index): not flagged | `RD:.KS..`, `.KQ..`, `.TWII`, `.SETI`, `.KLSE`, `.JKSE`, `.NSEI`, `.BSESN`, `.SSEC`, `.CSI300`, `.BVSP`, `.MXX`, `.WIG20`, `.XU100`, `.BUX`; `DS:TOTMK<cc>`: not flagged |
| kind 3: hard-currency credit | sovereign CDS of China, Brazil, Mexico, Turkey, South Africa, Indonesia, Korea; `CDX EM`; `EMUSOAS`, `EMUSTRUU`: not flagged | none |
| kind 4: composites holding set-aside markets | `FXCTEM8 Index` (EM carry index; monthly copy, daily ok 1999-03..), `FXJPEMCS Index` (EM currency index; daily from 2010-07), `JGENVUUG Index` (GBI-EM local bonds; copy, unusable), `JPMVXYEM Index` (EM FX vol; copy), `BCOMINTR` (industrial metals), `BCOMLITR` (livestock): not flagged; S2 | `DS:GSIN(TOT|EXR)` (industrial metals), `DS:GSLV(TOT|EXR)` (livestock): not flagged; S2 |
| third LSEG store (monitor, `mon_lseg`) | - | no code of the 45 markets (`build_lseg_monitor.py`: SPX, ED, SRA, US CPI, sector option fields) |

Patterns checked against what must stay visible. I applied each final LSEG pattern of section 4 to:
- the 4,608 stored ids of lock v5: hits only `HP:KTBc1`, `HP:10TBc1`;
- the 496 failed catalog rows (`lseg_build_v5.txt`): hit only `HP:LKTBc1`;
- every code token in `lseg_engine_map.csv` (116 engine series), `lseg_spec_needs.csv`, `lseg_roots.csv`,
  `lseg_live_sources.csv`, `lseg_exclusions.csv`, `build_lseg_weekly.py`, `mon_lseg.py`, `build_lseg_monitor.py`,
  `gm/*.py` and every `docs/research/specs/*.md`: no hit.

The Bloomberg rows of section 4 name 14 tickers. None of them is read by `gm/`, `tools/bbgq/lib/*` (A1 admitted only
corn, gold returns and WTI c2), `live_sources.csv` or any spec. No pattern and no row flags a series the engine, a
registered spec or the weekly store reads.

## 3. What was already exposed, and what B3 must carry

Dates and counts are metadata and were always allowed. The concern is counts computed from values, which the check jobs
printed because these rows were not flagged (`bbg_check_v2.py` and `lseg_check` skip flagged rows: "UNT = untouched,
structure only").

| series | printed from values (design years only) | where |
|---|---|---|
| KE1 Comdty | `JUMP(1)` | `bbg_visit_merge_v1.txt` 525 |
| KAA1 Comdty | `SHORT, STALE(2), NONPOS(12)` (SHORT is a count, not from values) | same line |
| QC1 Comdty OPEN_INT, PX_VOLUME | `STALE(1)` each (open interest and volume, not price) | `bbg_visit_merge_v1.txt` 689-690 |
| QC8, QC9, QC10, QC11 Comdty PX_LAST | `STALE(2)`, `STALE(3)`, `STALE(3)`, `SHORT,STALE(1)` | `bbg_check_v1.txt` and `bbg_check_v2.txt` 499-500 (first pull); `bbg_visit_merge_v1.txt` 744 |
| KTBc1, 10TBc1 | nothing from values. The `GAP` line (10TBc1) counts missing months from the dates. A missing stale / jump line is weakly value-derived | `lseg_check_v1..v3.txt` 157 |
| the other QC rows, KE1 / KAA1 otherwise | "no other flag" (weakly value-derived, as the checker noted for Korea) | same reports |

The facts note's table is correct for Korea, and I confirm it. It lacks the London cocoa rows above.

Nothing printed is a price, return, level, correlation or result. Counts of flat stretches, of one large move, and of
non-positive prices before 2011 say nothing about whether trend, carry, value or economic trend would have earned in
Korean bonds or cocoa.

B3 does not need to exclude anything. Neither Korea futures nor London cocoa is a B3 candidate: B3 trades the registered
instruments (`GVSK..`, `CC`), and this ruling keeps it that way (M4). B3's stage-3 registration must carry one note per
market, Korea and cocoa:

"Related instruments (Korea bond futures KE1 / KAA1 / KTBc1 / 10TBc1; London cocoa QC1-QC12) were visible in the locks
until <date of v3 / v6>. Only dates, counts and the value-derived check counts listed in
docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md section 3 were ever printed. No return of these markets was computed."

B3's report prints that note beside Korea's and cocoa's lines.

## 4. Exact lines to add

`tools/bbgq/untouched_markets.csv` (columns `file,sheet,ticker,label,reason`). Append to the end of the file, keeping its
final newline. The labels are the request templates' row-2 labels (`bloomberg_v5_tickers.csv`). The first parenthesis
names the market, so the stage-1 job maps each row to Korea or cocoa. "(related instrument)" marks the row as not a B3
candidate (M4).

Part A (covered by the user's yes of 2026-12-22):

```
3,RatesFutExtra,KE1 Comdty,Korea 3y 1st ?,emerging-market government bond yield not traded by the book (Korea): bond futures (related instrument)
3,RatesFutExtra,KAA1 Comdty,Korea 10y 1st ?,emerging-market government bond yield not traded by the book (Korea): bond futures (related instrument)
```

Part B (London cocoa; only after the user's own yes to the question in section 5):

```
5,ComFront,QC1 Comdty,London cocoa ? 1st,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC2 Comdty,London cocoa ? 2,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC3 Comdty,London cocoa ? 3,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC4 Comdty,London cocoa ? 4,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC5 Comdty,London cocoa ? 5,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC6 Comdty,London cocoa ? 6,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC7 Comdty,London cocoa ? 7,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC8 Comdty,London cocoa ? 8,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC9 Comdty,London cocoa ? 9,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC10 Comdty,London cocoa ? 10,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC11 Comdty,London cocoa ? 11,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
5,ComCurve,QC12 Comdty,London cocoa ? 12,alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related instrument)
```

`tools/lseg/lseg_untouched.csv` (columns `pattern,reason`; a pattern matches the upper-case code without `< >` and
spaces). Append after the last line:

```
^(KTB|10TB|LKTB)C\d+$,emerging-market government bond not traded by the book (Korea): bond futures (related instrument)
^RUB[0-9A-Z]*=$,emerging-market currency not traded by the book (RUB): spot / forward / NDF / implied vol
^(KR|CN|IN|ID|TH|MY|TW|PH|BR|MX|CO|CL|PE|ZA|PL|HU|CZ|TR|RU)\d+Y[A-Z]*=RR$,emerging-market government bond yield not traded by the book: Workspace yield codes of the 19 set-aside bond markets
^BM(KO|CH|IN|ID|TH|MY|TA|PH|BR|MX|CB|CL|PE|SA|PO|HN|CZ|TK|RS)\d+Y$,emerging-market government bond yield not traded by the book: Datastream benchmark codes of the 19 set-aside bond markets
```

Changes against the proposal:
- The RIC line takes `Y[A-Z]*` instead of `YT`, so index-linked and other yield forms of the same markets are covered.
- The Datastream benchmark line is new. The project's long yield history came from `BM<cc>..Y`, so a replacement pull is
  likely to use that form.
- In the Datastream line, Datastream's own country codes are used: Korea KO, China CH, Taiwan TA, South Africa SA.
  These four already appear in the repo's Datastream codes (`KOCONPRCF`, `CHCONPRCF`, `TOTMKTA`, `TOTMKSA`). The other
  codes are Datastream's usual ones, and the coverage rule (M7) checks any real request file against them.
- None of the four LSEG lines matches a code that must stay visible (section 2).

With part B, the Bloomberg list becomes 374 rows and 283 tickers; without it, 362 rows and 271 tickers. The 45 markets
are unchanged.

## 5. The user's word (7.14 item 6 (b))

Her exact words on 2026-12-22 were "sure, please pull what's needed,". They answered the lead's question: "Want me to
put the Korean bond futures and the rouble and emerging-market yield codes to a referee for adding to the set-aside
lists, which changes the locked data lists?"

Ruling. This is the yes that 7.14 item 6 needs for the change it names, on four grounds:
- the question named the series: Korean bond futures, rouble codes and EM yield codes;
- the question said in plain words that the change alters the locked data lists;
- the question made the change subject to a referee;
- "sure" answers it without condition.

The yes covers part A, the four LSEG lines, both rebuilds and the stage-1 job v3. The wider EM-yield line and the
Datastream line are still "emerging-market yield codes".

It does NOT cover:
- London cocoa (part B). She was not asked about it. "Please pull what's needed" is not consent to a change she was not
  told about.
- any pull or probe of a held-back code before the rebuild passes (M7).
- B3 stage 2 or stage 3 (STAGE1: not approved).

Before part B, the lead asks her once, in these words or plainer: "The check also found London cocoa futures (Bloomberg
QC1-QC12) in the Bloomberg data without the held-back mark. Cocoa is one of the 45 set-aside markets, and London cocoa
is already held back in the LSEG data. Shall I add them to the Bloomberg set-aside list in the same rebuild?"

Her exact answer is recorded in the first RESULT paragraph. If she says no, part B is dropped and section 3's cocoa note
still goes into B3's registration.

The referee rules on what the procedure needs. Approval is the user's.

## 6. Change procedure (proposal questions 2-3)

May both lists change now? Yes, once the entry is committed, in one commit together with the tests (M2). No result
exists that the change could favour:
- B3 has not run;
- no registered job reads a newly flagged series (F7, section 2);
- every registered figure would be the same on the new locks, apart from the lock ids.

How the locks are rebuilt (M1):
- Build beside the old stores, never over them. Bloomberg lock v3 and LSEG lock v6 are built into a NEW work folder,
  `local\work2` (`work2\bbg`, `work2\lseg`), from the same workbook folders as v2 and v5, with the reader code unchanged
  (`bbgdata-1.2.0` `0b26bb21...`, `lsegdata-1.0.0` `0d1b500d...`).
- The new lists sit in `local\work2\config\`. The four other LSEG config lists are copied there byte-identical. The job
  passes them explicitly (`bbgdata.build(untouched_csv=...)`, `lsegdata.build(cfg_dir=...)`).
- `local\work\bbg` (v2), `local\work\lseg` (v5) and the copies of both lists in `local\lib` stay exactly as they are. They
  become reproduction-only: only a registered job with pinned code may read them, and such a job reads no newly flagged
  series.
- Why not in place: an in-place rebuild changes the store's lock id. Every later freeze check (site export, holdout code)
  would then stop, and so would every rebuild of the A1 panel, whose id hashes the lock id (F9). The finished B1, B2 and
  post-B2 jobs also pin the old LSEG list hash (F8).
- The cost of building beside: the old stores still show the related instruments to anyone who opens them with new code.
  M1 forbids that.

What the rebuild report must print to prove that ONLY the config hash and the flags changed (M3). It prints names,
codes, hashes and counts only; it runs no check code and opens no table.

Gates for Bloomberg v3 against v2:
- G1. Reader file sha256 = the v2 manifest's `code_sha256`.
- G2. The workbook keys, `sha256` and `size` of all 12 workbooks (1-7, R8-R12) are equal to the v2 manifest. `mtime` is
  printed as information.
- G3. `seal_date` is equal.
- G4. `config.live_sources.csv` is equal. `config.untouched_markets.csv` equals the sha256 of the registered new list
  (printed old and new).
- G5. The 5 table `content_sha256` values are equal.
- G6. The catalog has 4,210 rows in the same order and keys.
- G7. In every row, every column other than `untouched` and `untouched_reason` is byte-equal. The rows whose `untouched`
  went 0 to 1 are exactly the rows of the added tickers: 18 rows with part B (KE1, KAA1, QC1 x5, QC2-QC12), 2 without.
  No row goes 1 to 0. The changed rows are printed as `file|sheet|ticker|field|status`.
- G8. `counts` are equal except `untouched_series` (152 plus the changed stored rows: 169 with part B, 154 without),
  `untouched_tickers` and `untouched_listed` (283 / 283 or 271 / 271).
- G9. `warnings` are equal.
- G10. The substitution proof: `lock_id_of()` of the new manifest, with `config.untouched_markets.csv` and
  `catalog.sha256` set back to the v2 values, equals `d85a46cb...ea41fc9`.

Gates for LSEG v6 against v5:
- The same G1-G10, with these differences:
  - 35 workbooks, from the two folders printed by `lseg_build_v5.txt` 7-8;
  - four configs equal and `lseg_untouched.csv` new;
  - the four tables `design/long.pkl`, `sealed/long.pkl`, `calendar.pkl`, `calendar_raw.pkl` equal;
  - catalog 5,104 rows;
  - exactly 3 rows changed: `HP:KTBc1|CLOSE` M, `HP:10TBc1|CLOSE` M, `HP:LKTBc1|CLOSE` M (empty);
  - `untouched_series` 269 to 271;
  - G10 gives `90322681...b4c074c`.
- G11. `lock.json` `series` (4,608 entries) and `tables` are identical to `LOCK_LSEG_v5.json`.

For both: `sealed_access.log` is unchanged, and no `Panel` is created.

Registered ids that quote the old locks, and what happens to each:

| id | where | after this entry |
|---|---|---|
| `bloomberg_lock_v2`, `lseg_lock_v5`, `a1_panel_id` `e7f98d44...` | `FREEZE_2026-11-28.json`; site-export and holdout gates | unchanged and still true. They describe the frozen run, which read no flagged-later series. The v2 / v5 stores stay for reproduction (M1) |
| LSEG history registration (gm/CHANGES.md 2026-11-27, lock v5) | data entry | v5 stays the lock of record for the jobs run on it (lseg checks, B1, pre-B, B2, post-B2, repairs2). For any job written after v6 passes, the registered LSEG history lock is v6: the same data with more held back. `LIVE_START` is unaffected (not set); when LSEG live is registered, it is built on `work2` |
| `LOCK_V2` / `LSEG_LOCK` constants | `tools/bbgq/lib/{a1_panel,a2_batch,b1_curve,b2_batch,core_v1,diag_a2,diag_preb,repairs2}.py`; trial logs `gm/trials.csv`, `tests/data/trials_*_shipped.csv` | unchanged (records of finished runs) |
| A1 panel id | built from lock v2 | stays on v2. A job that needs the A1 panel uses the v2 store. Rebuilding the panel on v3 would give a new id and needs its own entry |
| `REG_BBG_LOCK`, `REG_LSEG_LOCK` of `b3_datacheck_v2.py` | B3 stage 1 | v2 runs as checked, on v2 / v5, and its report stays valid for what it counts. It is the "old" report that 7.14 (6)(b) asks to see printed beside the new. Version 3 pins v3 / v6 (M4) |
| tests that pin the old list hashes or expect "flag no" | `b1_curve_smoke`, `b2_batch_smoke`, `postb2_smoke` (copy `tools/lseg/*.csv`), `b3_datacheck_smoke` (reads both repo lists) | they read frozen copies of the old lists from `tests/data` (M2) |

Must anything that ran on v2 / v5 be re-run? No:
- The change alters only which series a default `Panel` hides.
- No registered job read KE1, KAA1, QC*, KTBc1 or 10TBc1 (F7 and section 2).
- Every registered result would come out identical on v3 / v6, apart from printed lock ids.
- The value-derived check counts of section 3 were printed by data-check jobs, not by results, and re-running those jobs
  would only hide the counts that already exist.

May the locks be rebuilt while stage-1 v2 is queued? Yes. The rebuild writes only to `work2`, and v2 reads only `work`
and `lib`. The only order that matters: v3 of the job runs after v2 has run, so the old and new reports exist side by
side.

## 7. Count (7.14 item 6 (d))

Not counted. The change alters which series are hidden. It does not change a rule, measure, pass mark, verdict,
recorded number or registered result, and it follows no result on these markets (B3 never ran). The only value-derived
output involved is the data-check counts of section 3, which can favour no outcome.

The running count stays as it stands: 13 at this ruling. If the separate UK-rate entry adds one, that stands on its own.
`gm_site/web/record.html` is not changed by this entry.

## 8. Corrections

MUST
- M1. Build v3 / v6 into `local\work2` beside v2 / v5, as in section 6. After v3 / v6 pass:
  - every job written later that reads Bloomberg or LSEG history pins v3 / v6 and reads `work2`;
  - only registered jobs with pinned code may read `local\work` (v2 / v5);
  - the `local\lib` list copies stay at the old hashes.
- M2. In ONE commit with the list change:
  - frozen copies of the old lists go into `tests/data/untouched_markets_lockv2.csv` (sha256 `95bce64e...`) and
    `tests/data/lseg_untouched_lockv5.csv` (`17ec5fb3...`);
  - `b1_curve_smoke`, `b2_batch_smoke` and `postb2_smoke` copy the frozen LSEG list into the job's lib;
  - the v2 cases of `b3_datacheck_smoke` read both frozen lists;
  - new cases test the new lists (Korea and London cocoa rows "flag yes"; the six probes "covered";
    `^BM..`, `PEN=`, `HP:LCCc1` behave as stated);
  - `python3 tests/run_tests.py` prints ALL TESTS PASSED on that tree.
- M3. One rebuild job (stdlib plus the two unchanged readers), version-numbered:
  - it prints exactly the gates of section 6 and nothing from catalog rows beyond the keys and status words of changed
    rows;
  - it reads the old manifests, catalogs and `lock.json` from `local\work` read-only;
  - it opens no table, runs no bbg_check or lseg_check code, and never prints a `Panel` or `top_error` / `error` /
    `header`;
  - it refuses to start unless both reader files and both new list files have the registered sha256;
  - a smoke test on mock stores (the `b3_datacheck_smoke` fixture style) plants: one table cell changed, one workbook
    changed, one non-flag catalog column changed, one extra row flagged, and one flag removed; each must give FAIL;
  - independent code check before it is queued; read back the file on the PC and compare its sha256 before queuing.
- M4. Stage-1 job v3 (`b3_datacheck_v3.py`):
  - `REG_*_LOCK` = v3 / v6, work = `work2`, lists from `work2\config`;
  - rows whose reason ends "(related instrument)" get kind `related` (information, never a candidate or a gating input,
    not in the 120-month rule);
  - `lseg_market_of()` maps `KTB / 10TB / LKTB` codes to Korea and `LCC` to cocoa, both as related;
  - the seal_warning lines then read "flag yes" and "covered";
  - its report prints its candidate rows per market and kind beside v2's (equal, apart from the lock lines);
  - smoke test plus a short independent recheck of the v2 to v3 difference; it runs after v2 has run.
- M5. Part B only after the user's yes (section 5). Her words go in the first RESULT paragraph. If she says no: part B is
  dropped, G7 / G8 use the "without" counts, and section 3's cocoa note still goes to B3.
- M6. B3's stage-3 registration carries the note of section 3 for Korea and cocoa. B3's report prints it beside those two
  markets.
- M7. Coverage rule (replaces proposal item 5, wider):
  - before any LSEG or Bloomberg request file is given to the user, a script applies both registered lists to every code
    or ticker in it and prints each code that belongs to one of the 45 markets or their related instruments as
    covered / NOT covered (names only);
  - a file with any NOT covered code is not given out until a registered list change covers it;
  - no such pull or probe happens before v3 / v6 pass.

SHOULD
- S1. Print in the rebuild report the old and new lock ids side by side. Write `docs/research/bbg/LOCK_v3.json` and
  `docs/research/lseg/LOCK_LSEG_v6.json` (metadata only, same form as v2 / v5) and update CLAUDE.md's lock lines.
- S2. B3's registration lists the visible composites that hold set-aside markets:
  - Bloomberg `FXCTEM8` (EM carry index), `FXJPEMCS`, `JGENVUUG` (copy), `JPMVXYEM` (copy), `BCOMINTR`, `BCOMLITR`;
  - LSEG `GSIN(TOT|EXR)`, `GSLV(TOT|EXR)`.

  It also states that no job has read them and that none is read before B3's run. In particular, `FXCTEM8` is an EM
  carry strategy index: a later wish to hold it back is a new entry, not part of this one.
- S3. The rebuild job prints `mtime` changes of workbooks on Google Drive as information. If the user opened and re-saved
  an LSEG workbook (she has no LSEG access now), G2 fails, and that is the intended outcome.

## 9. Order of work and every outcome

Order:
1. This ruling.
2. The entry, pasted unchanged as the first entry of gm/CHANGES.md and committed. The clock of 7.14 (6)(b) starts here.
3. The lead asks the user the part B question.
4. Builder (neither proposer nor referee): list change (part A, plus part B if she said yes) and tests (M2), the rebuild
   job (M3), the coverage script (M7).
5. Independent code check, APPROVED.
6. PC: the rebuild job, read back, queued, run once.
7. The lead reads the report against G1-G11.
8. LOCK_v3 / LOCK_LSEG_v6 written; CLAUDE.md updated.
9. Stage-1 job v3 (M4), checked.
10. v3 queued after v2's report exists.

| outcome | consequence |
|---|---|
| The user says no to part B, or does not answer | Part B is not built (no waiting beyond her answer to the one question; a later yes means a second rebuild and its own RESULT). G7 / G8 use the "without" counts |
| The builder finds, before the build, that a pattern or row would flag a series the engine, a spec, a config or the weekly store reads | stop before any PC run; referee addendum; lists not committed |
| G7 shows a changed row outside the expected set (a needed or unexpected series flagged), or a flag removed | v3 / v6 NOT registered; `work2` left as built but read by nothing; referee addendum with the codes; the lists stay as committed until the addendum rules |
| The rebuild differs in more than the flags (G1-G6, G8-G11: a workbook, a table, a catalog column, a count or a warning) | that lock NOT registered; the report names the differing items (keys, names, hashes; no value); the old lock stays the lock of record; B3 stage 3 cannot start on that source; a new entry decides (e.g. restore the workbook from the PC copy). Until then every B3 job refuses the codes of section 2a by an explicit list in its own code |
| One store passes and the other fails | the passing lock is registered alone; the other follows the row above |
| PC offline, or the bridge down | nothing is run. Nothing else waits on it except B3 stage 1 v3 and the later stages, and no pull of a held-back code (M7). No deadline: B3 stage 2 and stage 3 are not approved anyway |
| Stage-1 v2 has not run when v3 / v6 pass | v2 runs first as registered, then v3 |
| v3's candidate table differs from v2's in anything but lock lines and related rows | v3 is not accepted; recheck |

## 10. Plain words for the user

When we set aside the 45 markets in November, we hid their main price series so nobody could test ideas on them early.
A check found that a few "cousins" of those markets slipped through:
- Korean bond futures, in both data stores;
- London cocoa futures, in the Bloomberg store only (the LSEG store already hides them);
- some rouble and emerging-market bond-yield codes, which have never been downloaded but would arrive unhidden.

Nobody has looked at their prices or returns. The only things ever printed were when they start and stop, how many
months they have, and a few counts of odd moves and flat stretches. That says nothing about whether a strategy would
have made money.

Your "sure" is enough to hide the Korean futures, the rouble codes and the yield codes. London cocoa was not in the
question you answered, so you will be asked once about it.

The fix rebuilds both data stores next to the old ones, so that every past result keeps its exact fingerprint. The
rebuild must prove that the only thing that changed is the hidden list. No result changes and nothing is re-run, so
this does not count as a rule change made after seeing a result.

## 11. Entry text for gm/CHANGES.md (paste unchanged as the first entry)

```
## data: seal gap closed: Korea bond futures, London cocoa, rouble and EM-yield codes added to the set-aside lists; Bloomberg lock v3 and LSEG lock v6 built beside v2 / v5 (proposed 2026-12-22 by the session lead, docs/research/b3/PROPOSAL_SEAL_KOREA_RUB_EM.md; reviewed and corrected by the referee, docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md; registered BEFORE any list, lock or job changes; NOT IN FORCE until the gates of item 6 pass)
Why. The independent check of the B3 stage-1 job (docs/research/b3/CHECK_B3_DATACHECK_V1.md, S5 and its recheck) found
Korea's government bond futures in both locks without the held-back flag (Bloomberg KE1 Comdty, KAA1 Comdty in lock v2;
LSEG HP:KTBc1, HP:10TBc1 in lock v5; HP:LKTBc1 an empty row), and no LSEG pattern for rouble or emerging-market yield
codes. The referee's completeness search found one more instrument of the 45 markets unflagged: London cocoa on
Bloomberg (QC1-QC12 Comdty, file 5; the LSEG list already holds London cocoa back, and the pre-B entry refused C5-D2's
London cocoa line as held back). Korea government bonds and cocoa are among the 45 set-aside markets
(tools/bbgq/untouched_markets.csv). No engine path, registered spec, LSEG config list or weekly / monitor store reads any
of these series. Printed so far: dates, counts and, from the data checks of unflagged rows, value-derived counts over
design years only (KE1 JUMP(1); KAA1 STALE(2), NONPOS(12); QC8-QC11 STALE(1-3); QC1 open interest and volume STALE(1)),
no price, return or result. This entry changes which series are hidden; no rule, measure, pass mark, verdict, recorded
number or registered result changes.
1. The user's word: on 2026-12-22, asked "Want me to put the Korean bond futures and the rouble and emerging-market yield
   codes to a referee for adding to the set-aside lists, which changes the locked data lists?", she answered "sure,
   please pull what's needed,". Ruled sufficient (7.14 item 6 (b)) for part A and the four LSEG lines of item 2 and for
   both rebuilds; NOT for London cocoa (part B), not for any pull or probe of a held-back code before item 6 passes, not
   for B3 stages 2-3. Part B is built only after her own yes to one question (referee's ruling section 5); her exact
   words go into the first RESULT paragraph; if she says no, part B is dropped.
2. Lists (exact lines: referee's ruling section 4). tools/bbgq/untouched_markets.csv: part A = KE1 Comdty and KAA1 Comdty
   (reason "... (Korea): bond futures (related instrument)"); part B = QC1-QC12 Comdty (reason "... (gm ALT_COMMOD
   cocoa): London cocoa futures contract (related instrument)"). 360 rows / 269 tickers -> 374 / 283 (362 / 271 without
   part B). tools/lseg/lseg_untouched.csv, four lines: ^(KTB|10TB|LKTB)C\d+$ (Korea, related instrument); ^RUB[0-9A-Z]*=$;
   ^(KR|CN|IN|ID|TH|MY|TW|PH|BR|MX|CO|CL|PE|ZA|PL|HU|CZ|TR|RU)\d+Y[A-Z]*=RR$;
   ^BM(KO|CH|IN|ID|TH|MY|TA|PH|BR|MX|CB|CL|PE|SA|PO|HN|CZ|TK|RS)\d+Y$. The 45 markets are unchanged; a "(related
   instrument)" row is never a B3 candidate. Outside the line, not flagged: country statistics and policy rates (STAGE1
   support inputs), equities, hard-currency sovereign credit, multi-market composites (listed in B3's registration,
   ruling S2).
3. Where: Bloomberg lock v3 and LSEG lock v6 are built into a new folder local\work2 (work2\bbg, work2\lseg) from the
   same workbook folders as v2 / v5, reader code unchanged (bbgdata-1.2.0 sha256 0b26bb21...e6351; lsegdata-1.0.0
   0d1b500d...16198de), lists in work2\config (the four other LSEG lists copied byte-identical), passed explicitly.
   local\work\bbg (v2), local\work\lseg (v5) and the list copies in local\lib stay unchanged and become reproduction-only:
   read only by registered jobs with pinned code (the freeze record, the A1 panel id e7f98d44..., B1, pre-B, B2,
   post-B2, repairs2, site export and B3 stage-1 v2 stay valid as recorded). Every job written after item 6 passes that
   reads Bloomberg or LSEG history pins v3 / v6 and reads work2; LSEG live, when registered, is built on work2.
4. Tests, in the same commit as item 2: frozen copies of the old lists in tests/data/untouched_markets_lockv2.csv
   (sha256 95bce64e...92395454) and tests/data/lseg_untouched_lockv5.csv (17ec5fb3...ef705185); b1_curve_smoke,
   b2_batch_smoke, postb2_smoke and the v2 cases of b3_datacheck_smoke read them; new cases test the new lists;
   tests/run_tests.py ALL TESTS PASSED on that tree.
5. Rebuild job (one PC job, stdlib + the two unchanged readers; independent code check before queuing; read back and
   sha256-compared before queuing): refuses to start unless both readers and both new lists have the registered
   sha256; reads the old manifests, catalogs and lock.json from local\work read-only; opens no table, runs no check
   code, creates no Panel, prints no catalog text beyond keys and status words of changed rows.
6. Gates, each printed PASS / FAIL, per store (Bloomberg v3 vs v2; LSEG v6 vs v5): G1 reader sha256 = old
   code_sha256; G2 every workbook key, sha256 and size equal (12 / 35; mtime printed as information); G3 seal date; G4
   other config hashes equal, the list hash = the registered new list (old and new printed); G5 every table
   content_sha256 equal (5 / 4); G6 catalog rows and keys equal (4,210 / 5,104); G7 every column except untouched and
   untouched_reason byte-equal, rows going 0 -> 1 exactly the rows of the added tickers / codes (Bloomberg 18 with part B:
   KE1, KAA1, QC1 x5, QC2-QC12; 2 without; LSEG 3: HP:KTBc1, HP:10TBc1, HP:LKTBc1), none going 1 -> 0, changed rows
   printed file|sheet|ticker|field|status / file|fn|code|field|per|status; G8 counts equal except untouched_series
   (Bloomberg 152 -> 169 / 154; LSEG 269 -> 271), untouched_tickers and untouched_listed (Bloomberg 283 / 271); G9
   warnings equal; G10 lock_id_of(new manifest with the list hash and catalog sha256 set back to the old values) = the
   old lock id (d85a46cb...ea41fc9 / 90322681...b4c074c); G11 (LSEG) lock.json series (4,608) and tables identical to
   LOCK_LSEG_v5.json; sealed_access.log unchanged. In force for a store when all its gates pass.
7. B3 stage 1: b3_datacheck_v2 runs as checked (v2 / v5) and is the old report; b3_datacheck_v3 pins v3 / v6, reads
   work2, classifies "(related instrument)" rows as kind related (information only), maps KTB / 10TB / LKTB to Korea and
   LCC to cocoa, prints its candidate rows per market and kind beside v2's; smoke test and short independent recheck;
   runs after v2. B3's stage-3 registration carries, for Korea and cocoa, the note of the ruling's section 3 and the
   composites list (S2); B3 trades only the registered instruments.
8. Coverage rule: before any LSEG or Bloomberg request file is given to the user, a script applies both registered
   lists to every code in it and prints each code of the 45 markets or their related instruments as covered / NOT
   covered (names only); a file with a NOT covered code is not given out until a registered list change covers it; no
   such pull or probe before item 6 passes.
9. Order: (1) this entry; (2) the part B question to the user; (3) builder (neither proposer nor referee): lists and
   tests (items 2, 4), rebuild job (5), coverage script (8); (4) independent code check; (5) PC run, once; (6) gates
   read; LOCK_v3.json and LOCK_LSEG_v6.json (metadata) to docs/research/bbg and docs/research/lseg, CLAUDE.md updated;
   (7) b3_datacheck_v3 built, checked, queued after v2.
10. Outcomes: part B declined or unanswered -> not built, "without" counts; a pattern or row found before the run to
   flag a series the engine, a spec, a config or the weekly store reads -> stop, referee addendum; G7 outside the
   expected set -> that lock not registered, addendum; any other gate FAIL -> that lock not registered, differing items
   named (keys, names, hashes), the old lock stays the lock of record, B3 stage 3 cannot start on that source, every B3
   job refuses the codes of item 2 by its own list until a new entry decides; one store passes -> registered alone; PC
   offline -> nothing runs, nothing else waits (no deadline); v3's candidate table differs from v2's beyond lock and
   related lines -> not accepted, recheck. Nothing that ran on v2 / v5 is re-run: no registered job read a newly hidden
   series, so every registered result is unchanged.
11. Running count of rule changes made after a result (7.14 item 6 (d)): not counted (no rule, measure, pass mark,
   verdict or recorded number changes; no result on these markets exists); 13 at this entry, unchanged.
12. Each later RESULT paragraph appended below this entry prints:
   (a) the user's answer to the part B question, word for word, with its date;
   (b) build: commit, list sha256 old -> new, rows / tickers, test files and the run_tests line;
   (c) code check: file, commit, verdict, MUST / SHOULD and their closure, planted faults caught;
   (d) PC run: job name, sha256, run time; per store G1-G11 PASS / FAIL with the printed counts and the changed rows (keys
       and status words only); old and new lock ids; the running count 13; a short summary in plain words;
   (e) the lock files written and the CLAUDE.md lines changed;
   (f) b3_datacheck_v3: sha256, check verdict, run time, report sha256, its seal_warning lines (flag yes / covered) and
       the candidate-row comparison with v2.
```

# Live purchase feed: as built (feed-1.1.0, 2026-12-24; changes up to feed-1.3.1 in the numbered items at the end)

## 0. Version 1.1.0 (after the independent check CHECK_FEED and spec section 10 = amendment 1)
What changed from feed-1.0.0 (each item is the lead's ruling in spec section 10; the brief's letters in brackets):
- (A, 10.1) History fixed by q: earlier passes and the home sector over the HISTORY_Q = 24 quarter-ends before q
  (`earlier_passes`); READ_Q = 32 quarter-ends read before Q, and Q; events and pickers only for q from Q - 8 to Q
  (EVENT_Q). A manager's picker status at q is the same at every scan (probe P3 is a hand case).
- (B, 10.2) Unit flag: reference = median dollar size (all share rows) of the 5 nearest earlier books inside the 24
  quarter-ends before q (at least 3); with fewer, the 5 nearest books on either side (at least 3), else no flag
  (`unit_ref`, `flagged`). Hand cases: P4, a wrong first book, 299x / 300x up and down, two wrong in a row (median),
  fewer than 3 books, later quarters never change the flag when q has 3 earlier books, books beyond 24 quarter-ends.
- (C, 10.3) Company cache: only a match is final (`Cache` keeps every line; effective entry = first final, else the
  newest; `due()` = no answer, or a non-final one RETRY_DAYS = 30 old). Profiles final once k10 and a sector. A CUSIP
  that is not 9 letters or digits, and one OpenFIGI refused three times (refusals written as `err` lines), is
  cached unknown for good. An appended line always starts on a new line.
- (D, 10.4) 10-K search reads the recent list and every older page until a 10-K form is found.
- (E, 10.5) EDGAR candidates: CAND_MIN = 6 passing quarter-ends in the data sets; more than 200 days after the newest
  data set = incomplete (run.EDGAR_MAX_DAYS).
- (F, 10.7) EDGAR reader: the table is the XML holding infoTable elements (or an informationTable root); "not
  readable" only when the folder index was read and holds no other XML, or the table has no row while
  tableEntryTotal > 0; every other failure (folder index not JSON, a file unreachable, a cover page that does not
  parse) is left for the next run. An empty report (tableEntryTotal 0) is an empty book. Status: "left out as not
  readable".
- (G, 10.8) Errors print `ERROR <class> in step <step>` only; the scan must be a month-end not after today; workflow:
  secrets only on the feed step, the push URL only on the status step, the feed's error stream to a runner file
  (only its line count is published), no `|| true` on the push, the cache only through `wc` / `du` totals; the
  status prints CUSIPs per OpenFIGI security type.
- (H, 10.6) The code-level choices of 1.0.0 are now rules and stay as built.
- Tests: 5,223 checks, about 8 seconds. Mutants: desks/feed.py 69 of 69, desks/sec13f.py 18 of 18, desks/ids.py 16
  of 16, desks/run.py 15 of 15; a mutant counts only when a check fails (an AssertionError), never a crash.
  The checker's 33 copies that passed the 1.0.0 test: 32 now fail by a case; I05 ("a company with no profile
  counts as a 10-K filer") does not apply: without a profile there is no SIC code, so `classify` leaves the
  company out whatever k10 says (the copy is equivalent; checked by running it). Copies whose rule changed are
  replaced by the new rule's copies: F04-F06 (unit flag), S08 (no table file), R01/R02 (candidate bound 6), R04
  (error text), I03 (three refusals), I06 (every page).
- The planted defects of the checker's copy (M1 NEW1 for non-pickers, M2 candidate bound, M3 cache file names in
  the status) were not in this code; each now has a case: `hc_nonpicker`, the candidate cases in `e2e_main`
  (exactly 6 read, 5 not), and `wf_check` with four planted workflow faults.
- Limits (10.9): company matching is today's for every past scan; a retired CUSIP whose ticker now belongs to
  another company is matched to it (counted in the status, not corrected); the workflow cache is not a durable
  store (OPEN-L). Also: the unit flag of the oldest quarter-ends read can use fewer earlier books than a scan that
  reads further back, so a pass near the window's start can in rare cases differ between scans.

Sections 1-7 below describe 1.0.0 where not superseded by section 0.


Built by the builder seat (Opus) from PURCHASE_FEED_SPEC_v1.md (sections 1-7) and SYSTEM_REGISTRATION_v1.md
(sections 4, 4a, 5) only. Not yet independently checked (spec section 8, step 2). Not run on real data: the sandbox
cannot reach the SEC or OpenFIGI; the first real run is the rehearsal workflow on a GitHub runner.

## 1. What was built
| File | What it does |
|---|---|
| `desks/feed.py` | The registered rules (spec 3 and 4) as pure functions: `Filing.make`, `share_row`, `loose_keep`, `is_original`, `select`, `unit`, `flagged`, `classify`, `manager_books`, `holds`, `runs`, `compute`, `signals`, `counts`, `pass_counts`. No network, no file reading. Constants at the top with the spec's names; `VERSION = "feed-1.0.0"`. Imports only `qs.holders._norm_name` (the pipeline's name cleaning) and `screens.ver.broad_sector`, unchanged. |
| `desks/sec13f.py` | Reads a 13F data set ZIP by streaming (`qs.holders._table`): SUBMISSION + COVERPAGE -> every 13F submission as metadata; INFOTABLE pass 1 counts distinct CUSIPs among share rows per original, stopping a filing's set at 401 (memory bounded by about 400 x filers), and sums share-row VALUE; pass 2 keeps the share rows of kept originals only. EDGAR: quarterly `full-index/.../form.idx`, then per 13F-HR of a candidate manager its folder `index.json`, `primary_doc.xml` (period, report type) and the information-table XML. Both give the same store layout and the same `feed.Filing`. Data-set list and windows from `triage/owners.py` (`LIST_13F`, `ZIP13F`, `span_13f`). |
| `desks/ids.py` | CUSIP -> (ticker, security type, name) by OpenFIGI; ticker -> CIK by the SEC ticker file; CIK -> (SIC, 10-K filed) by the SEC profile (recent forms, then up to three older pages). Append-only JSON-lines caches with the day of each entry; the first entry for a key is final (a matched CUSIP keeps its company). Network failures and refused jobs are never written (tried next run). Budgeted by a deadline. |
| `desks/run.py` | `python -m desks.run feed --scan YYYY-MM-DD` (default the last month-end) and `python -m desks.run status`. Order: data sets -> lookups -> EDGAR for candidate managers (>= 8 passing quarter-ends in the data sets) -> lookups of the new CUSIPs -> `feed.compute`. Any missing piece (data set not read, data sets that do not reach back to the oldest quarter-end, a break between data-set windows, a CUSIP or profile not looked up, an EDGAR filing not read, form index unreachable) -> no signal written, status lists what is missing. Outputs under `cache/desks/feed/out`: `pickers.json.gz`, `events.json.gz`, `signals_<scan>.json.gz`, `manifest_<scan>.json` (feed.py sha256, file hashes), `status.json.gz` (counts only). Errors in the public log are cleaned (`clean_error`). |
| `tests/desk_feed_smoke.py` | Spec section 7 in full (section 4 below), 5,223 checks in 1.1.0 (1,314 in 1.0.0), about 2 seconds. Full suite (tests/run_tests.py) on this tree: the desk feed block passes; the only failure is the known gm_sources_smoke T6. In `tests/run_tests.py` (one block after eq_wf). |
| `.github/workflows/desk_feed_dry.yml` | By hand only; input `scan` (empty = last month-end). Restores the Triage work cache read-only (same path list and restore key as screens_dry.yml), restores/saves its own cache `cache/desks` (key `desk-feed-v1-<run id>`, restore key `desk-feed-v1-`; saved with `if: always()`), runs the feed with a 240-minute budget inside a 300-minute job, writes `python -m desks.run status` + the last 40 log lines to branch `desk-feed-dry` (one force-pushed commit). Secrets SEC_USER_AGENT, OPENFIGI_API_KEY from the environment only. |

## 2. Data kept (workflow cache, never committed)
- `store/<data set>.json.gz`: subs `[accn, filer CIK, period, filed, form, report type, distinct CUSIPs (401 = more
  than 400), share-row VALUE total, kept]` for every 13F submission of the window; rows `[CUSIP, issuer name, VALUE
  as filed]` of the kept originals only.
- `edgar/<accn>.json.gz`: the same for one EDGAR filing (or `unreadable`).
- `ids/figi.jsonl`, `ids/profiles.jsonl`: the append-only caches.
- `out/`: picker table, events, signals per scan, manifest, status.

## 3. Expected run time and size on the runner (estimates, not measured)
- History of 24 quarter-ends before the scan's newest quarter-end -> about 26 data sets (quarterly windows before
  2024, three-month windows after). Download about 50-120 MB each; reading about 1-3 minutes each (two streamed
  passes over about 3 million rows). Cold start about 60-90 minutes for the data sets.
- OpenFIGI: CUSIPs of kept filings over six years, perhaps 40,000-70,000. With a key about 25,000 a minute (a few
  minutes); without a key about 250 a minute, i.e. several runs of 240 minutes (resumable). SEC profiles: a few
  thousand companies at 8 requests a second, about 10-20 minutes.
- EDGAR tail: one or two form indexes (30-50 MB each) and 3 requests per candidate filing (about 1,000-2,000
  filings in a filing season): 10-15 minutes.
- Cache size: store about 5-10 MB compressed per data set, 150-300 MB in all; id caches 10-30 MB.
- Memory: all kept filings of the window are held as `Filing` objects (interned CUSIP and name strings), roughly
  1-2 GB for about 150,000 filings x about 100 rows; books, held-before sets and home sectors are built one manager
  at a time. A warm run (everything cached) should take 5-15 minutes.

## 4. Which test pins which rule (hand cases in tests/desk_feed_smoke.py)
| Rule | Test | Mutants it catches |
|---|---|---|
| 5 and 150 stocks, $100 million, inclusive | `hc_picker_bounds` | 5 / 150 / $100m exclusive |
| filing for q-1 needed, whatever it held; amendment / notice is not a filing | `hc_prev_filed` | no filing before q needed, amendment used, notice used |
| 8 earlier passes not consecutive; q never counted; 24 quarter-ends read | `hc_earlier` | q among the earlier, 7 earlier, 25 quarter-ends, unit date ignored |
| 1% inclusive for NEW1 and exits | `hc_weights` | 1% exclusive (two), held-before read at q, held-at-q read at q-1 |
| 50% inclusive, ties alphabetical, P1 counts | `hc_spec` | 50% exclusive, ties to the last sector, home look-ahead |
| unit date on both sides, by filing date; factor-300 flag up and down, 299 not | `hc_unit` | unit by period, unit flag at 301, unit flag ignored |
| first original by filing date (ties by accession); amendment never used | `hc_first_filing` | last filing by date |
| options and principal amounts ignored; share classes added up; fund, depositary receipt, no 10-K, no sector left out | `hc_rows` | put/call counted, principal counted, ADR counted, no 10-K needed, share classes not added up |
| held before by (a) same company, (b) CUSIP-6, (c) cleaned name; the same three for exits | `hc_held` | held-before test (a), (b), (c) dropped |
| exit needs a picker at q; earlier book may fail the test | `hc_exit_picker` | exits without the picker condition |
| P1 / X1 / P1_24 by the home sector | `hc_p1` | P1 without the home-sector condition |
| home sector from earlier passes only | `hc_home_lookahead` | home sector reads quarters after q |
| timing q+2 .. q+13 and q+25; late filing; nothing before q+2 | `hc_timing` | one scan early, one scan long, 24 -> 25 months, late filing starts at q+2 |
| as-of: later filings change nothing; a filing after the scan is not used | `hc_asof` | filing after the scan used |
| loose cut at 400 (options do not count), grey zone | `hc_loose` | loose cut at 399 |
| managers by filer CIK, never by name | `hc_by_cik` | - |
Mutants: 38 of 38 caught (every mutant must raise an AssertionError in one of the hand cases). Sections 3 and 4 of
the test check the two sources (same filing as data-set ZIP and EDGAR XML -> same rows and book; store keeps
amendments and notices as metadata only, drops options / principal rows, applies the loose cut), and an end-to-end
run with a fake SEC / OpenFIGI (zero budget -> incomplete, no signal; resumed run complete; signals, manifest with
the feed.py sha256; status and log free of every invented company name, manager name, CIK and CUSIP; "under 10";
refused lookups -> incomplete; cached lookups not repeated; error text cleaned).

## 5. Readings and departures (each also under section 6 where it is a choice)
1. Unit flag: "neighbouring quarters" read as the manager's selected filings for q-1 and q+1 that are inside the
   window and filed by the scan; a book is flagged when it is 300x or more above (or below) EVERY neighbour present;
   with only one neighbour present (first or newest quarter of a history) that one decides; with none, no flag. The
   book's size for the flag is the dollar value of ALL share rows (matched or not), since a unit error scales every
   row. A flagged book is left out as a book (no pass, no events at that q, not the earlier book of an exit) but still
   counts as a filing for "filed for the quarter-end before" and its rows still count for "held before".
2. History window: Q = the latest calendar quarter-end on or before the scan; quarters Q-24 .. Q are read (25
   quarter-ends: Q and the 24 before it). The count of earlier passes is taken inside that window, so it depends on
   the scan date (not on later data).
3. A picker whose filing for q-1 exists but was not kept by the loose cut (more than 400 CUSIPs): its NEW1 purchases
   and exits at q are not computed (the held-before tests need the earlier rows); counted as "events not tested" in
   the status.
4. Ties of the first filing on the same filing date: the smaller accession number.
5. `runs()` keeps `max(q + 2, month of filing)` as the spec writes it; with the as-of filter (filed on or before the
   scan) and month-end scans the second term can never decide, so the late start is in practice the as-of filter.
6. Distinct-CUSIP count in the store stops at 401: the status's grey zone only needs counts up to 400.
7. OpenFIGI security type is read from the field `securityType` of the first Equity result with a ticker (request
   with exchCode US). A CUSIP OpenFIGI returns a warning for is cached as unknown (not a stock); one it returns an
   error for is not cached.
8. Ticker -> CIK: punctuation removed on both sides (OpenFIGI writes `BRK/B`, the SEC `BRK-B`). A ticker not in the
   SEC file that day leaves the CUSIP without a company, and that entry is final (append-only, first entry decides).
9. "Has filed a 10-K": any form whose name starts with `10-K` (10-K, 10-K405, 10-KT, 10-KSB, and their amendments)
   in the profile's recent filings or its first three older pages.
10. Pickers by home sector are printed for the newest quarter-end with pickers.
11. Desk companies: `screens.run.base_rows` (price $5+, $2m+ a day, market value known) of the panel file of the
    scan's month (or the latest before it), SIC in rule ZLA of tools/equity/verified/sectors.py.

## 6. Needs the lead's ruling
1. Unit flag with one neighbour (5.1): a wrong book at the end of a history flags its correct neighbour too; the
   newest quarter can only be compared with q-1. Also whether the flag should use all share rows (built) or matched
   stocks only, and whether a flagged q-1 book may still serve as the earlier book of exits (built: no).
2. History window (5.2): "the 24 quarter-ends before the scan's newest quarter-end" read as Q-24 .. Q with Q the
   calendar quarter-end on or before the scan. Because earlier passes are counted inside a window that moves with
   the scan, a running event can lose its picker status at a later scan (only for a picker with 8 passes spread over
   more than 16 earlier quarters). Alternative: count earlier passes over the 24 quarter-ends before q itself.
3. Picker whose q-1 filing failed the loose cut (5.3): built as "not tested". Alternatives: keep the rows of every
   filing of a candidate manager, or treat every row as not held (would create purchases).
4. Same-day duplicate originals (5.4): built by accession number.
5. `securityType` vs `securityType2` (5.7): ADRs carry securityType "ADR" and REITs usually "REIT"; some common
   shares of foreign issuers or MLPs carry other types and are left out. Confirm the field.
6. Profiles older than three extra pages are not read (5.9): a company with a very long filing list and no recent
   10-K would be left out.
7. The as-of rule covers filings only; the company matching (OpenFIGI, ticker file, profiles) is today's, used for
   past scans as well (spec section 9 states the ticker-reuse limit; the profile and security type are also today's).
8. A filing for a period inside the window that arrives in a later data set after its first-original rival has been
   read is handled (selection by filing date over all sources); but an EDGAR filing whose primary_doc gives a period
   that is not a calendar quarter-end is dropped by `select` (not counted separately).
9. "Specialists and their share" printed as specialists per quarter and their share of that quarter's pickers.

## 7. Not tested here
- Nothing touched the network: real SEC data-set ZIPs (column names and date formats were taken from the existing
  readers in qs/holders.py and triage/owners.py), the EDGAR folder layout (`index.json`, `primary_doc.xml`, the name
  of the information-table file), the form index layout, OpenFIGI's live answers and rate limits, and the SEC's
  submissions JSON are tested on fakes only.
- Run time, memory and cache size on the runner (section 3 are estimates).
- The workflow itself (YAML parses; the steps follow screens_dry.yml).
- The Triage panel file format on the runner (the end-to-end test uses a loader with invented companies).

## Found at the rehearsals on real data (2026-12-24; fixes by the lead, plumbing only, desks/feed.py untouched)
1. Run 51546556117 (budget 20 minutes): every SEC request failed (list pages and data sets "not available", 7
   minutes of retries). Cause: the SEC_USER_AGENT secret holds a line break; `.strip()` does not remove one inside
   the value, and the HTTP library refuses such a header. Fix: `clean_ua()` in desks/run.py (one line, as
   macro/monitor/fetch.py and congress/run.py already do), with a check in the smoke test. Not re-read by the
   checker.
2. Run 51548079649 (budget 20 minutes): 34 data sets read in under 15 minutes (294,288 filings; 4,100 to 6,700 kept
   books a window), 43,159 identifiers of kept filings, OpenFIGI answered at key speed. It stopped with 6,263
   identifiers and 2,510 company profiles still to read. Run 51551555541 read the profiles and stopped at the same
   6,263: the look-up breaks at the first request OpenFIGI refuses as a whole, and the identifiers left start with a
   letter (CINS numbers). Spec section 12; fixed in feed-1.2.0 by the builder.
3. feed-1.2.0 (builder, spec sections 12 and 11.5):
   - 12.1 `ids.id_type`: an identifier of 9 letters or digits that starts with a letter goes as `ID_CINS`, one that
     starts with a digit as `ID_CUSIP` (both with exchCode US); nothing after the look-up changed.
   - 12.2 `ids.openfigi_post` tells three outcomes apart: answered (a list); the request refused as such (HTTP 400 or
     413: `BAD`); a stop that ends the run's look-ups, with one reason word of `ids.STOPS` (rate-limit after the
     retries, key for 401/403, server for 5xx after retries, network, other). `resolve_figi` splits a `BAD` request
     in two down to single identifiers; a single identifier refused counts one refusal. [Superseded: the bookkeeping
     of refusals (once a day, three = unknown for good, written after a stop) changed in items 4 and 6 and was
     replaced in item 8: a refusal is never final.] A stop's word goes into the status line "look-ups stopped:
     <word>"; the budget ending the look-ups is the word "budget".
   - 12.3 status, counts only: identifiers starting with a digit / a letter, each with matched to a stock, known but
     not a stock, unknown, not looked up yet, refused so far (`ids.prefix_counts`; "not looked up" is added so the
     columns add up).
   - 11.5 `sec13f.edgar_filing` returns a reason word for every failure it can tell apart (index unreachable, index
     not readable, no cover page, cover page unreachable / not readable, table unreachable / not readable);
     `update_edgar` keeps `edgar/_fails.json.gz` {accession: [reason, runs]}; the same reason at FAIL_RUNS = 3 runs
     stores the filing as not readable (with its filing date and the reason); another reason starts the count
     again. Outage rule (mine, see below): in a run where at least 4 reads were tried and most failed as
     "unreachable", unreachable failures of that run are not counted. "Not readable" records carry the filing date;
     the status prints the count of this scan's EDGAR days beside the count of every stored record.
   - Tests for the checker's re-read: S06 (report type dropped at three places: the cover-page reader, the filing,
     the stored record; a notice read from EDGAR is never used), N04c (pickers only from Q-8), N13 (not-readable
     count by scan, end to end). Fake OpenFIGI answering `BAD` for any request with a letter-first identifier sent
     as ID_CUSIP (or a digit-first one as ID_CINS) and for any request holding a poisoned identifier: a unit case
     (idType per identifier, split to the single identifier, one refusal a run, unknown at the third run, stops
     with their words, prefix counts) and an end-to-end case (run 1 incomplete with only that identifier left,
     complete at run 3). `openfigi_post` checked on a fake HTTP layer for every status code.
   - Checks 6,874. Mutants: desks/feed.py 70 of 70, sec13f.py 25 of 25, ids.py 26 of 26, run.py 19 of 19 (a copy
     counts only when a check fails; a crash is printed and not counted).
   - desks/feed.py: only VERSION changed (N04c needed a test, not a code change). Its sha256 therefore changed:
     a4c1cbfb02ac5577327a85ea20a76647b3bd20023b3b281c710c72975dc8d85e.
   - The builder asked for the lead's ruling: (a) the outage rule is not in the spec; without it an SEC outage over
     three runs would store every EDGAR filing of the scan as not readable; (b) "the same way" read as the same
     reason word, whatever the day; a filing that fails twice in one day counts two runs.
4. Lead's ruling and change (spec 12.5, 12.6; on top of the builder's commit, read by the checker afterwards):
   (a) the outage rule stays; (b) the same reason word stays, but a failure counts once a day:
   `sec13f.update_edgar` takes the day of the run, `_fails.json.gz` holds [reason, count, day], and a failure with
   the same reason on the day already counted is left as it is. A refused identifier already counts once a day
   (`Cache.refused_on`). Tests: runs repeated on one day count once; the outage case now runs on four different
   days; two new planted-fault copies (S15b, S15c). Checks 6,977; mutants feed 70 of 70, sec13f 27 of 27, ids 26
   of 26, run 19 of 19.
5. Correction of item 2 (lead, 2026-12-24, rehearsals 51555080524 and 51555815828 on the side branch
   agents/feed-1.2.0, with the lead's counts-only diagnostics `ids.check_digit_ok`, `ids.check_counts`,
   `ids.refusal_words`): item 2 read the stop wrongly. No request was refused as a whole; the 6,263 identifiers
   were refused one by one and all of them, and only they, have a wrong check digit. Letter-first identifiers
   asked as CUSIPs: 5,970 answered "unknown", none of 6,633 matched. Spec 12.7-12.9; built by the builder in the
   next round (check-digit rule, guard at 25 refusals, cache restart with the type recorded).

6. Builder, spec 12.7-12.9 (2026-12-24; VERSION stays feed-1.2.0; desks/feed.py unchanged, sha256 as in item 3):
   - 12.7 `ids.is_identifier` = 9 letters or digits AND a right check digit (`check_digit_ok`, the lead's). Anything
     else is written final unknown at once (field "bad": "form" or "check digit"), never sent, never refused, and is
     not "still to look up". The three-refusals rule stays for identifiers with a right check digit.
   - 12.8 `REFUSE_STOP = 25`: `resolve_figi` collects refusals during the run and writes them at its end (also after
     another stop or the budget) only if there are at most 25; at the 26th the look-ups stop with "refused" and none
     is written. `stop["refused"]` = refused in the run; run.py sums it over both look-up rounds and the status
     prints "identifiers refused by OpenFIGI in this run: N (more than 25: none counted)".
   - 12.9 every answer records "it" (the type asked under). `Cache` takes an `answer` rule (`figi_answer` by default
     for the OpenFIGI cache): a letter-first identifier's non-final entry not asked as ID_CINS is no answer, so
     `due()` is true at once; `due()` is the one test used by the look-up, "still to look up" and the status counts.
     Workflow cache key desk-feed-v2- (key, restore key, save key); the workflow test pins it.
   - Test world: every invented identifier that reaches a look-up now carries a right check digit (`ck`, `V`; the test's
     own copy of the rule); the "U" generators became ck("U%07d") so the ninth character is no longer a counter; `W`
     makes a wrong one. New cases: ic_check, ic_guard (25 counted; 26 stop and count none, three days in a row
     never final), ic_it (old letter-first entry asked again as ID_CINS, digit-first not), end to end: a wrong check
     digit in the data set is never sent and is unknown at the first run, the refused-in-run count summed.
   - Lead's code kept as written (diagnostics, S15b/S15c, one count a day); nothing changed in it.
   - Checks 8,416. Mutants: desks/feed.py 70 of 70, sec13f.py 27 of 27, ids.py 37 of 37, run.py 22 of 22.
7. Lead, 2026-12-24, after rehearsals 51557387069 (fresh cache, 29.0 minutes) and 51562603640: asked as CINS
   numbers, 380 letter-first identifiers are matched to a stock (0 before); the guard stopped the look-ups at 26
   refusals, all "Invalid idValue format", all starting with I or O. Spec 12.10: `ids.NOT_CINS = "IOZ"` in
   `ids.is_identifier` (reason "first letter" in the entry), a count in the status, one test case and two
   planted-fault copies (I29, I30). Also counts-only diagnostics for a run's refusals (`stop["words"]`,
   `stop["first"]`) and `ids.letter_counts` (letter-first identifiers with a right check digit by first letter).
   Checks 8,620; mutants feed 70 of 70, sec13f 27 of 27, ids 39 of 39, run 22 of 22. Read by the checker in its
   third pass.

8. feed-1.3.0 (builder, spec section 13 = Amendment 4, after the checker's third pass; desks/diag.py untouched, its
   hook in run.py kept):
   - 13.1-13.3 A refusal is never final. REFUSALS and `Cache.refused_on` are gone. "final" is written only for a
     match (company) or a form reason (not 9 letters or digits, wrong check digit, first letter I/O/Z). A recorded
     refusal is a non-final entry {"ref": true, "w": phrase, "it": type}: unknown at this scan, due after
     RETRY_DAYS, replaced by a later answer. `Cache.refusals` counts "ref" lines (and old "err" lines).
   - 13.2 / M1 One refusal list per run: `ids.LookupRun` (run.py creates one and passes it to both look-up passes);
     a pass never re-sends what an earlier pass refused; more than REFUSE_STOP (25) in the run stop the look-ups with
     "refused". `ids.finish_run` is called once at the end of the run: nothing is recorded after a stop or the budget,
     with more than 25, or unless the CONTROL request (037833100 as ID_CUSIP, G1151C101 as ID_CINS, exchCode US, sent
     after the last refusal) is answered with a security for both; otherwise the run is incomplete ("refusals not
     recorded (<word>): N") and the identifiers stay due. A call of `resolve_figi` without a run is a run of its own.
     The `elif n > REFUSE_STOP` branch of finish_run cannot be reached (the guard stops at the 26th refusal first); it
     is kept as a second line and has no mutant.
   - 13.4 `refusal_word` maps to "Invalid idValue format", "request refused", "not an object" (case-insensitive),
     else "other"; old raw "w" values are printed as "other".
   - 13.5 EDGAR: a failed read counts once a day whatever its reason (the latest reason kept); outage rule on filings
     tried for the first time only (OUTAGE_MIN 4, more than half unreachable); a filing skipped in an outage is kept
     in `_fails` with count 0, so it is no longer first-time at the next run; any exception while reading one filing
     = "read error"; a record stored for an unreachable reason is tried again at each later run and replaced when it
     reads; `_fails` is pruned to the filings still listed.
   - 13.6 status: "not 9 letters or digits" counted apart from wrong check digits; the first-character rule is the
     same in both count lines (digit first, else letter); the not-readable line only when the EDGAR step ran; the
     refusal line says recorded, or stopped with the word and none recorded. run.py passes the run's day to every
     day count (tested: cache entries and `_fails` carry the run's day, not the scan date).
   - Budget input checked in run.py (`check_budget`: not a number, negative or infinite = 240; at most 280).
   - Tests: invented identifiers in place of the real check-digit examples (the two control identifiers stay);
     the checker's missed copies that matter are pinned (identifiers in the status, raw text, single-request
     refusals, two passes, every outage boundary, the scan date as the run's day, exchCode, a letter in second
     place, other first letters, restore prefix, an input pasted into the script). Checks 11,868. Mutants:
     feed.py 70 of 70, sec13f.py 38 of 38, ids.py 48 of 48, run.py 28 of 28.
9. Lead, after the checker's fourth pass (feed-1.3.0: approved to merge and rehearse, no MUST): `run.status_text`
   catches any error of the reading aid's printer and prints "reading aid: not printed (<class>)" (test with five
   record shapes; planted-fault copy R30). Checks 12,108; mutants feed 70 of 70, sec13f 38 of 38, ids 48 of 48, run
   29 of 29. Rehearsal 51571308952 of feed-1.3.0 on real data: complete, the same counts as feed-1.2.0 (18,291
   picker rows, 55,935 events, 2,648 companies with a running signal). Open for feed-1.3.1: spec 13.11.
10. Rehearsal 51575993495 on main (82c18e3, feed-1.3.0, empty cache): complete in one run of 28.9 minutes, 0
   refusals, the same counts as on the side branch (4,150 identifiers matched to a stock; 18,291 picker rows;
   55,935 events; 2,648 companies with a running signal).

11. feed-1.3.1 (builder, 2026-12-25; spec 13.11 (a)-(d) and 13.12, written before the forward study's report was
   read; nothing else about what counts as a purchase changed; desks/diag.py untouched).
   - 13.11 (a) `sec13f.fault_record(st)`: a stored "not readable" record whose reason ends in "unreachable" or is
     "read error" (a folder without a table, or "... not readable" / "no cover page", is not a fault of the source).
     `sec13f.fault_over(n, listed)`: n > FAULT_MAX (25) AND n > FAULT_SHARE (0.02) x listed. run.py counts such
     records filed in the scan's EDGAR days (d_end, scan] (the same window as the "not readable" count) against the
     number of filings the form index listed for the candidates (update_edgar's first return value); over the limit
     = incomplete ("EDGAR filings left out for an unreachable reason or a read error: n of m listed"). The status has
     a separate line with the count and the limit (the old not-readable line is unchanged).
   - 13.11 (b) `_fails` is pruned only of filings a data set now holds (`have`, the accession numbers of the data-set
     filings); a filing no longer listed keeps its record. A filing read or stored is still taken out of the record
     as before (that is the record moving to its file, not pruning).
   - 13.11 (c) tests `ic_131c_control`: both controls needed (each control in turn unanswered or refused: nothing
     recorded, the identifiers stay due), and seven answers of another shape (one answer for two, three for two, an
     object, a list of lists, a text, nothing, an empty list): nothing recorded.
   - 13.11 (d) `ids.figi_final(e)` = `matched(e)` or `form_final(e)`; `form_final` honours "final" only with "bad" in
     FORM_REASONS ("form", "check digit", "first letter") AND an identifier that really fails `is_identifier`. Old
     "final" lines without a reason (three refusals under feed-1.1.0) or with any other word are not final: asked
     again after 30 days (a letter-first one at once, by 12.9).
   - 13.12 `ids.name_guard(company, issuer_names, figi_name)` with `ids.words` = qs.holders._norm_name, the feed's
     name test. `resolve_figi(..., issuer=)` gets {identifier: issuer names as filed in kept filings} from run.py
     (both look-up passes); a ticker leads to its company only when the guard passes; otherwise the entry has no
     company and "nf": true (unknown, due after RETRY_DAYS, never final). Every entry written by 1.3.1 carries "ng": 1;
     `matched(e)` = a company AND "ng". `info()` and `stock_ciks()` give a company only for a matched entry; status
     counts put "nf" entries under "unknown" (not "known but not a stock"); `guard_count` and a status line count them.
   - TRANSITION (13.12): an entry with a company written before 1.3.1 (no "ng") is no answer (`figi_answer`), so the
     first run of 1.3.1 asks OpenFIGI again for every identifier the cache had matched to any company (not only
     stocks), and writes guarded entries. One-off cost: about one rebuild of those look-ups (the empty-cache rehearsal
     took 29 minutes in all); until they are done the run is incomplete, as for any identifier still to look up.
     No workflow or cache-key change was needed.
   - Status code fault: `run.panel_companies(scan, months, load)` takes the newest panel scan day on or before the scan
     day (panel files are named by scan day, two a month); 1.3.0 compared full dates with the month text and took the
     panel of the month before. It feeds only the status counts of signals on the panel and the desk.
   - Version feed-1.3.1 (feed.py changes only in VERSION).
   - Cases of the old tests that change, and why: none of the hand cases or end-to-end signals change. Three fixtures
     were adapted to 1.3.1: `ic_cache` and `ic_profile` cache entries with a company now carry "ng": 1 (an entry
     without it is a pre-1.3.1 match, asked again by 13.12); in `ic_figi` OpenFIGI's invented name was "X" against the
     SEC name "Berk" with no issuer name, which 13.12 now refuses: the name became "BERK HATHAWAY" so the case still
     tests ticker cleaning (the refusal is tested in `ic_131e_guard`). Mutant anchors I33 and R22 follow the changed
     lines. On real data the 7 identifiers of 13.12 (and any later such case) become unknown; their running signals,
     if any, switch off.
   - Choices: (1) any one of the issuer names as filed (all kept filings) may share the word, not only the first;
     (2) a name that gives no word after normalisation is left out of the comparison, and when the company's name or
     every other name gives no word the guard does not refuse (the feed's name test counts a mismatch only when both
     sides have words; the rule's count of 7 was made that way); (3) a form reason is honoured only when the
     identifier really fails the form test; (4) old matches are re-asked from OpenFIGI rather than re-checked from the
     cache; (5) the fault limit counts records in the scan's EDGAR days against the filings listed for candidates;
     (6) the status keeps its old lines and adds new ones.
   - Tests: checks 19,020 (was 12,108), new cases sc_131a_faults, sc_131b_prune, ic_131c_control, ic_131d_final,
     ic_131e_guard, r_131_panel, e2e_131_guard, e2e_131_faults. Planted-fault copies: feed.py 70 of 70, sec13f.py 49 of
     49 (S24-S34 new), ids.py 68 of 68 (I45-I64 new), run.py 38 of 38 (R31-R39 new); a copy counts only when a check
     fails.
   - sha256 at the check (1a03601): desks/ids.py 70afb29c...0d81, desks/run.py 299eea9c...2c7a (superseded below).
   - Corrections after the independent check (CHECK_FEED_1.3.1.md; still feed-1.3.1; its MUST findings M1-M3 were
     the three planted defects of the checker's copy, not in this build; nothing changed for S1, S2, S4, which go to a
     referee):
     - S6 `ids.shape_ok`: an answer for one identifier must be an object whose "data", when present, is a list of
       objects with text (or missing) fields. Any other shape is a refusal of that identifier ("not an object"),
       under the control rule of 13.2 like every refusal: never a crash, never final. `pick` returns no security for
       such an answer, so a control answered that way is not "answered with a security".
     - S3 (no rule change; status only): the status prints "identifiers matched to a stock now", the guard's refusals
       in all and among stock security types (S4 c), the refusals of the run (already there) and, when the run asked
       old matches again, how many and what came back (same company, another company, no company, refused, no
       answer yet: `ids.old_counts`, from `LookupRun.old` / `.back`). The first real run is read against these.
     - `run.fault_limit(faults, r)`: the limit decision as a function (the same rule), so the 2% bound can be tested
       where it is applied.
     - S5 / S7 tests: words of one and two characters and whole words (ic_131f_words; G8 OpenFIGI without a name);
       a refused company whose SEC name shares a word with ANOTHER row of the same filings, a name as filed that only
       the last EDGAR file gives, and a 1.3.0 cache asked again with all matches the same (e2e_131_guard); the
       default path of panel_and_desk (r_131c_panel_default); an old match refused / answered without a company /
       answered the same at the first run, also after a reload (ic_131g_old); the 2% bound against those listed
       (r_131b_limit); both ends of the window and the upper end of "not readable by scan", no limit line without the
       EDGAR step (e2e_131_faults); the limit on the real update_edgar path (three days of read errors, sc_131c_reader);
       the fourth pass's gaps N12, N08 (ic_131h_p4), N21, N28, E08, E11 (sc_131c_reader); S6 shapes for controls and
       identifiers (ic_131c_control). The checker's copy T2 ("an old match refused keeps its company if the entry is
       a refusal") is equivalent in this build (a refusal line never carries a company) and has no planted copy.
     - Checks 27,300. Planted-fault copies: feed.py 70 of 70, sec13f.py 54 of 54 (S35-S39 new), ids.py 83 of 83
       (I65-I79 new), run.py 51 of 51 (R40-R52 new); the checker's three planted defects are I65, R40, R41.
   - sha256 now: desks/feed.py 782310f2a6c3892ac9248f50014098a28d5fa4f69445221ccdc3b6d140559b05, desks/ids.py
     f7c017f94fd80cea0e6d34627139d6cdb168dea901f2be51624303749b93d93a, desks/sec13f.py
     a72ea4555cd3fad83f6c3ff7e23f003d5a1899ea8d1651f760de9e0059e1e717, desks/run.py
     f849bfc3b0c989ac63b2b93cb185155a8360122f9e50c50014f48e8547674926, desks/diag.py (unchanged)
     be8e6c19f3d14e7ca9f3c7133bb8b164e4615dcd7df0b71a27d6a1a6f7745836.

12. feed-1.3.2 (fresh builder, 2026-12-25; spec section 13 items 13-17 = the referee's ruling REFEREE_FEED_S1_S4.md,
   task list of its section 5, items 1-5; branch agents/feed-1.3.2 from 4f311a9 with main merged in).
   - desks/feed.py: ONLY the version string changes (`VERSION = "feed-1.3.1"` -> `"feed-1.3.2"`, line 40; `git diff
     2e8d872 -- desks/feed.py` is that one line). No rule of the signals changes.
   - 13.13 (a) `sec13f.folder_names(idx)` (sec13f.py 246): a folder index only when the answer is a JSON object whose
     directory.item is a non-empty list of objects each with a name; else None -> `edgar_filing` (262) returns "index
     not readable". The cover page is read BEFORE the folder is judged to hold no table: no primary_doc.xml = "no cover
     page"; a cover page that parses but gives no period of report (`parse_primary` returns no date) = "cover page not
     readable". UNREADABLE ("folder read, no table", no reason word) only after a folder index and such a cover page.
   - 13.13 (b) `sec13f.fault_record(st)` (315) = any stored record without a table (`unreadable`), with or without a
     reason word. run.py (~245-252) counts them for filings filed in (d_end, scan], and of them those with a reason
     word; over the limit = incomplete, message "EDGAR filings stored without a table: n of m listed". The numbers 25
     and 2% and the denominator (filings listed) are unchanged.
   - 13.13 (c) `sec13f.update_edgar(..., stats=None)` (334): every stored record without a table of a listed filing is
     tried again once a run inside the budget (the 1.3.1 test "reason ends in unreachable" is gone); a table replaces
     it; a failure or no table leaves the record byte for byte and adds nothing to `_fails` or to the outage rule's
     first-time tries. A `tried` set gives one try per filing per run, also when the form index lists it twice, and a
     record stored in this run is not tried again in the same run. `stats` gets "retried" and "retry_table"; the
     return tuple (listed, read now, still to read) is unchanged.
   - 13.14 `ids.guard_old(due, cache, tickers, today, run, issuer)` (ids.py 335), called in `resolve_figi` before any
     request: a due line with a company and without "ng" goes through `name_guard` with the company's name from the
     day's ticker file BY THE LINE'S COMPANY NUMBER (not by its ticker, M3), the pass's names as filed and the line's
     own OpenFIGI name. Pass -> a line with the same ticker, type, name and company (+ its "it" if it had one), "ng": 1,
     under the day: final, never asked. Fail, or the number not in the ticker file -> left due and asked again like a
     new identifier (noted in `LookupRun.old`); `todo` re-checks `cache.due` so a guarded line is never sent. With the
     ticker file unreachable `resolve_figi` is not called (unchanged): the run is incomplete, no old match checked.
   - 13.16 status (run.py `status_text`): "stored records without a table (the limit's count): n; with a reason word
     a, without b"; "records without a table tried again in this run: r; of them gave a table: t"; "matches made
     before the name guard, in this run: guarded from their own cache line without a request g; asked again k (same
     company, another company, no company, refused, no answer yet)", printed at every run; the guard's refusals in
     all and among stocks (unchanged line). The words "for an unreachable reason or a read error" are gone.
     New status keys: edgar_faults_reason, edgar_faults_noreason, edgar_retried, edgar_retry_table,
     old_matches.guarded. No key was renamed or removed; edgar_faults now counts every record without a table.
   - Choices the text did not settle (other reading in brackets):
     1. A folder index entry "with a name" = a non-empty text [any "name" key].
     2. "Gives a period of report" = `parse_primary` yields a date (periodOfReport MM-DD-YYYY, or reportCalendarOrQuarter
        in a form `_iso` reads) [any non-empty period text].
     3. A folder index with no XML file at all, or without primary_doc.xml, is now the failure "no cover page" (three
        days, then stored with that reason) [1.3.1 stored a folder without XML at once as no table; 13.13 (a) needs a
        cover page for that record].
     4. Real folder and cover page with a page (or any non-table XML) in place of the table = a no-table record, stored
        at once, counted and tried again [the failure "table not readable"].
     5. "Once at each later run" = once per filing per run, a duplicate listing included; a record stored in this run
        is first tried at the next run [one try per listed line].
     6. A retry past the budget is skipped and not counted as "still to read" (as 1.3.1) [counting it would make every
        run that ends on the budget incomplete].
     7. Retry counts come back through an optional `stats` dict; the return tuple stays [a longer tuple].
     8. The form test runs before the own-line guard: an old match on an identifier that fails the form test is
        unknown for good by its form (as 1.3.1), never guarded [guard first].
     9. Company numbers are compared without leading zeros [as text].
     10. A company number with several rows in the ticker file takes the name of its first row [any row].
     11. The guarded line carries only "ng": 1 as its mark (the run's status counts lines guarded from their own line)
        [a separate mark in the cache].
     12. An old match still due is checked in each look-up pass of the run (the EDGAR pass may add names as filed);
        once guarded it leaves the "asked again" count [checked in the first pass only; see 15 (d), For the lead c].
     13. The old-match status line is printed at every run, zeros included [only when an old match was asked].
   - For the lead:
     a. The ruling's item 4 lists t_transition case (f) ("X's ticker has left the SEC's ticker file"; the checker's
        script removes every row of X's company number) among the cases that "leave X its company and its signals".
        13.14 and the same item's next clause say an old match whose company left the ticker file is asked again.
        Built and tested per 13.14 (e2e_132_transition): in (f) X is asked again; its ticker then leads to no company,
        so X has none and its signals switch off. Cases (c), (d), (e) keep X's company and signals with 0 requests.
     b. The engine branch (agents/engine-1.0.0) is not in this clone, so its reads could not be checked. Nothing it
        can read was renamed: "complete", the signal, pickers, events and manifest files are unchanged; only the text of
        the incomplete-run message for the limit changed, and edgar_faults counts more records.
     c. Choice 12 against 15 (d): settled in round 2 below (decided once in a run, on the text's side).
     d. Choice 3 changes timing: a folder without any XML waits three days before it is stored and counted.
   - Tests (tests/desk_feed_smoke.py): new sc_132a_index (15 index shapes incl. the six of t_index.py; t_table.py's page
     in place of cover page and table; cover page without or with a wrong period), sc_132b_retry (nine reason words and
     none; five ways a retry fails; one try a run; duplicate listing; no-table record stored at once, tried next run,
     replaced when a table appears; none after the budget; only listed filings), e2e_132_transition (through run.feed:
     cases c, d, e with 0 requests; f and a guard failure asked again; ticker file unreachable = incomplete),
     e2e_132_bounds (1,340+ filings listed, mixed kinds: the 2% bound 27 decides), e2e_132_modes (30 managers through
     run.feed: html, jsonobj, nocover, raise, a page as cover page and table, a broken table, a real folder without a
     table: incomplete over the limit, then healthy = complete at the next run with every filing and the healthy
     signals). Changed: sc_edgar (two index shapes are now "index not readable", a raise case added, a "not readable"
     record is now tried again and replaced), sc_131a_faults (every record counts), ic_131g_old (rewritten for 13.14),
     e2e_131_guard (old matches guarded with 0 requests, second run 0 requests), e2e_131_faults (the world's own
     no-table filing now counts, so 25 + 1 = incomplete; every reason counts). Reworded mutant anchors: S22, S23, S30,
     S31, S32, S36, I11, I18, I76, R25, R32, R33, R34, R49, R52.
   - Checks 49,355 (was 27,300). Planted-fault copies, each failing a check: feed.py 70 of 70, sec13f.py 78 of 78
     (S40-S55 new, S41 = nine kinds of record), ids.py 96 of 96 (I80-I92 new; I91 / I92 pin choices 1 and 2 of 1.3.1
     as the checker's G5 / G6; I53 kept), run.py 56 of 56 (R53-R57 new).
   - sha256: desks/feed.py 630b96c6dfe538c5beef75100198f87e9f965af9c6faffad993632bc0933e9df, desks/ids.py
     ac65d4e783fda115fa09885c02326718592cb09ab4ccafd595004f1f25d85d24, desks/sec13f.py
     85c8b4cb651323cb594adfa1bcf89a5027f63c30263b7c9b9c91fc3baa200452, desks/run.py
     e2093fd4d4e95dca4da655a7ed9cc896c2a06c0fa306f7a4eec341632e314abc, desks/diag.py unchanged.
   - Not done: the checker's re-read of 1a03601..head and a person's read of the first real run against 13.16 (ruling
     item 6); no workflow or cache-key change was needed.
   - Round 2, after the independent re-read REREAD_FEED_1.3.2.md (approved with corrections, no MUST; still
     feed-1.3.2; desks/feed.py and desks/run.py unchanged in this round):
     - S1 / S3: choice 12 is REPLACED, on the text's side (15 (d), "decided once, at the look-up"). ids.py 351
       (`guard_old`): an identifier already in `run.old` (it failed the own-line check, or its company was not in the
       ticker file, earlier in this run) is never checked again at a later pass, whatever names that pass holds; it
       is asked. The `run.old.pop` after a pass is gone (it could no longer run). Choice 12 now reads: an old match is
       checked once per run, at the first pass that sees it due; a failure means it is asked. Test ic_132c_second_pass
       (failed in pass 1, unsent by a stop or by the budget; pass 2 holds names that would pass: it is asked, not
       guarded); planted copy I93.
     - S2 / S4: choice 10 stays (first row's name of a company number, ids.py 346). Test ic_132d_first_row (two rows,
       different names, both orders); planted copy I94 = the re-reader's P18 (the last row wins).
     - S5: sec13f.py 361 and 380 (`update_edgar`): the retries of stored records run after every first-time read of
       the run, so they cannot use the budget ahead of new filings; nothing changes in what is counted or stored. Test
       sc_132e_order (20 stored records, a slow source, a small budget: the new filing is read first); planted copy S56.
     - S6: ids.py 602 (`old_counts`): "same" and "another company" compare company numbers through `_cik` on both
       sides. Test ic_132f_counts; planted copy I95.
     - Re-read faults P06 (`run.old.pop` removed) and P11 (refused identifiers not skipped in `guard_old`): after the
       S1 change both are equivalent (the pop line is gone; an old match refused in this run was sent, so it is in
       `run.old` and skipped before the refusal test). The behaviour they guarded is pinned by ic_132c_second_pass
       (counts after two passes, also with a refusal in pass 1) and by I93. P05 (the skip of guarded lines dropped) is
       equivalent: a guarded line is never due. No planted copy for P05, P06, P11.
     - Checks 51,617. Planted-fault copies, each failing a check: feed.py 70 of 70, sec13f.py 79 of 79 (S56 new; the
       anchors of S35, S48-S50, S53-S55 follow the moved retry block), ids.py 99 of 99 (I93-I95 new; I76, I77 follow
       their lines), run.py 56 of 56.
     - sha256 now: desks/feed.py 630b96c6dfe538c5beef75100198f87e9f965af9c6faffad993632bc0933e9df, desks/ids.py
       76477af9be992dab3c3d7a24d6b4afbcf549ed8fe3486c314de092e224bf90fe, desks/sec13f.py
       16f32a263679d7d4c17e16e26a1d17e754dd8753323d4f4480340af15a9aa5e9, desks/run.py
       e2093fd4d4e95dca4da655a7ed9cc896c2a06c0fa306f7a4eec341632e314abc, desks/diag.py unchanged.
     - For the lead (added): the ruling's task list (section 5 item 4) names transition case (f) among the cases that
       keep the match; the registered text (item 14) says it is asked again. The text holds, and that is what is built.

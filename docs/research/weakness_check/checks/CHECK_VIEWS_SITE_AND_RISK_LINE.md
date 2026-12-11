APPROVED WITH CORRECTIONS

# Final check: the macro views dashboard (monitor-2.0.0, MONITOR_PROTOCOL part 3, 3.11 step 5) and the eleventh line 'risk' (gm_live-2.3.0)

Checker: independent Opus agent, 2026-12-11. I did not build what I checked and did not ask its builder. Fresh clone of
haing-dev/stock-screener at main 8c7de8d (the five commits 8395185, 954bf06, 6f63241, f976cb0, 8c7de8d), branch
monitor-record 58e75fe, branch gm-site 1f840c6; the git-ignored cache copied in. Nothing committed, pushed or started; this
file is the only write to the shared tree. The site password was not used or read (preview build only).
Scratch (my scripts and outputs): /tmp/claude-0/-home-claude/a8a60852-162d-5d9b-8463-3f9415508c73/scratchpad/final_check/
(compare.py, compare2.py, indep.py, indep2.py, indep3.py, extract.json, shots/, identity.out, rec_main.log, rec_9110.log,
run_tests.out).

Verdict in one line: every number on the views page matches the one replay and views.json (0 real mismatches in 2,352
page values), the ledger rows for 2026-11 are right, the payload is encrypted on gm-site, the risk line follows the
addendum and its tests pass; four things must be corrected before the user is told it is done (the live append can freeze
a month from last month's averages on 2027-01-02; the phone scoreboard hides the labels; one false sentence for V07; the
identity test claims ten lines where it compares six).

## Job 1. Every number on the views page against replay.json and views.json

How: `python3 -m gm_site --preview --out <scratch>/preview` (the builder's own unencrypted local switch, gm_site/__main__.py;
no password) with the ledger and live files copied exactly as gm_site.yml copies them. Rendered in Chromium (Playwright,
deviceScaleFactor 1), every view's details opened, both levels and both horizons clicked, then the DOM text and the SVG
geometry compared by my own scripts with replay.json (sha256 7e1991af..., the T08 file) and views.json, using JavaScript's
rounding (half away from zero).

| What | Values compared | Mismatches |
|---|---|---|
| Scoreboard, both levels, 33 member rows: name, score, first / second half, second-half calls and hit rates at 6 / 12 months, adjusted p ahead (3 decimals) or "not tested", label + hindsight words, 90% interval (SVG title) | 231 | 0 |
| Each view's record table (17 views, 26 view-levels): all-months score, halves, interval, adjusted p ahead / behind, label, clean row (clean months, clean score, clean interval, Holm p, Faber four items, clean label) or its absence, calls and hit rates (all months), placebo p | 234 | 0 |
| Forecast table, both levels, both horizons (42 rows): stance, median, share ahead, months, "too few cases" rule (no "like now" cell has fewer than 24 months, so none applies), 25th / 75th percentile and median from the bar geometry; views.json forecast cells = replay forecast_now (42 x 2) | 433 | 1 checker artefact (below) |
| Paper portfolio: return, volatility, Sharpe, worst fall, paired dSR / p / interval, months, per half; 0.549 sentence; tilt mean 1, max 4 | 48 | 0 |
| Lean section: overweight / underweight counts per item (21), E1 chip, tooltip counts, "n views with a stance" | 86 | 0 |
| Stance strips of every view at 2026-11 | 89 | 0 |
| E1 n_views per level-month (views.json) recomputed | 1,231 | 0 |
| Total page values | 2,352 | 0 real |

The one flagged value: 7-10 year Treasuries, level A, 6 months, "like now" share ahead = 17 / 40 = 0.425; the page prints 43%
(JavaScript Math.round rounds half up), my first script rounded half to even (42%). The page is right.

Required single figures: V08b level B adjusted p prints 0.052 (scoreboard and its record table); V13 A 0.063 and +7.5; E1 B
second half -11.4 with second-half hit rates 41% / 39%; E2 A second half -7.8 on 39 / 36 calls; B1 "not tested" /
"yardstick, not tested"; V15 B "too few calls" and "not tested"; V03 A and B and V05a A "too few clean months"; V02 B "did
not hold up"; V07 "no stance: source stopped since 2025-03". All present.

Also recomputed, not only copied:
- E1 from the views' stances by 3.5 / 3.12 item 8 at every month and both levels (1,246 level-months): 0 differences.
- Dials and readings at 2026-11 against the pinned board (macro/site_data/monitor/board_history.json, sha256 4f6fe7ca...):
  17 indicator scores and values and 8 group scores equal (42 values, 0 mismatches); growth weak (G 54 > 50), improving
  (7 members, mean 54.43 now against 58.14 six months earlier), inflation rising (cpi_speed +0.1026). The nine reading
  sentences agree with these values.
- Every view's 2026-11 stance checked against my own reading of the rules in 3.4 from the board values, the Fed funds
  series and the menu returns (indep3.py and by hand): V01, V02, V03, V04 (R3 on in the 12-month tail; R1, R2, R4 off),
  V05a, V05b, V06 (no inversion in 12 months, S(curve) 64), V08a, V08b (top Health, Energy, Staples; bottom Industrials,
  Communication, Technology), V09, V10, V11, V12, V13, V14 (real yield +1.06, y10_12m at most 1.07 in 13 months), V15 (S09
  only): all equal to the page.
- Time machine: default month 2025-11 (last month with a full 12-month window); its view rows come from views.json and the
  live months only from the ledger (checked in the code, job 4).

## Job 2. Wording (3.7, 3.10, CHECK_VIEWS_RUN job 7)

Banned words, rendered page text with every view opened (and the level-B scoreboard): "winner", "proven", "beats",
"outperforms", "most often", "does not work", "nearly passed", "reached the bar", "behind chance", "ahead of chance" and
"0.05" do not appear. "best" appears once, in V08b's plain sub-rule text ("the three best are favoured"), which describes
sectors, not views; "top" appears only as "top third" of a reading's history and in the Moskowitz-Grinblatt source text. No
rank numbers. B1 is never called behind chance.

Required sentences present: the headline above the scoreboard (exact NO_VIEW sentence); "written in 2026 with the history
known" on every scoreboard row, in every record table's label row and under every view's summary; "the replay is slightly
better informed than a live reader" in the scoreboard introduction; the 90% interval said to be from the bootstrap and not
adjusted for the number of views tried; adjusted p to 3 decimals; "Undecided means history cannot tell either way"; V07's
dark words; the partly dark sub-rules named (V09 oil since 2024-07, V13 earnings-yield gap since 2025-03, V15 S03 S07 S08
S11 S12 since 2025-03 and S14 since 2024-07), beside the stances and in the 3.10 list; "too few calls" (V15 B); "too few
clean months" (V03, V05a, in their record tables); overlapping windows beside the forecast counts; the paper line "No
difference shown: this is a described line, not a test ...", its 60/40 Sharpe 0.525 / 0.874 explained against the monitor
portfolio's 0.549; Card 4 and the Macro Compass under "Not scored"; "the order is not a ranking of skill"; E1 marked as the
headline lean. The scoreboard sorts by score by default, which 3.7's preamble allows (S6 not adopted) on the condition that
every row carries its label and interval: true at 1280 px, NOT true on a phone (job 7, M2).

Problems (exact replacements under Corrections):
- V07's detail says "None of its rules is on: it holds no tilt this month." A dark view has no stance; the sentence says it
  is neutral (M3).
- The scoreboard heading "Scoreboard: how often each view has been right" describes a hit rate; the score is how much more
  often than a standing stance (S3).
- The 3.10 list speaks in codes: "E2 scored above E1 on the replay: printed; the headline stays E1 ...", "B2 (the machine)
  ...", "B1 scored neither above E1 ..."; "printed" is protocol language. A first-time reader cannot know E1 is the combined
  lean (S2).
- "Holm p", "placebo p" and the row name "Shuffled items" are never explained (S2).
- "too few clean months" (V03 A and B, V05a A) is in the record tables only; the 3.10 list names the after-publication
  labels but not these (S5).
- Losses and negative halves: in the scoreboard and record tables the halves are shown in the same type as gains. They are
  missing where a reader looks first: the collapsed view summaries show only the all-months score (V04 +4.1 hides -2.4, V06
  +1.8 hides -6.3, V09 +0.2 hides -7.2, V13 +7.5 hides -1.0), and the lean section, the headline lean, shows no record of
  E1 at all (level B: +0.6 with second half -11.4) (S6, S7). On the book page the risk line shows only its higher return
  (S1).

## Job 3. Data rules

- No class L or C reading: the board's class L / C indicators (ebp, fuel_share, tech_fwd_pe, cli_major, cli_china,
  spx_iv_1m, spx_iv_slope, spx_skew_25d, fwd_erp, rate_path_fut, gex) do not occur in views.json, the views payload or the
  ledger. The readings' group scores come from board.compute, which averages class A and B members only
  (macro/monitor/board.py compute). No "lseg", "msci", "bloomberg", "datastream" or "refinitiv" string in D.views.
- monitor-record holds one file (views_ledger.csv, one commit 58e75fe): month, member, level, item, stance, board hash,
  dates, version. No values of any series.
- gm-site 1f840c6: data/data.bin is not gzip and not readable ("score_all" absent; keyinfo plain false, AES-256-GCM,
  PBKDF2 250,000); index.html and book.html are byte-identical to my preview build (build stamp masked), so the published
  pages are this code; no replay number appears in any HTML file (only JavaScript key names).
- Note (no correction): views.json and replay.json are plain in the public repository, as the rest of the free-data results
  are; nothing licensed is in them.

## Job 4. The live record (3.9)

- origin/monitor-record:views_ledger.csv: 378 rows, all month 2026-11, board hash 4f6fe7ca... (the pinned board), appended
  2026-12-11, window start "close of 2026-12-11", version monitor-2.0.0; one row per member, level and item (17 views at
  their levels, E1, E2, B1_6m, B1_12m, B2_6m, B2_12m x 21 items), no duplicates.
- All 378 rows equal views.json at 2026-11 (0 differences). Independent of the builder's stance code:
  B1 (6 and 12 months, both levels, 42 cells) by my own window count on the menu returns of the pinned inputs: equal;
  B2 (both horizons, both levels, 42 cells) by my own ridge (augmented normal equations, intercept unpenalised, fitted on
  windows ending by 2025-12): equal; the 17 views as in job 1. E2 was not recomputed independently (it equals E1 at
  2026-11 on level A and is 0 on level B; the run check recomputed E2 over the replay).
- Never rewrites, refuses a wrong hash: macro/views/ledger.py append() refuses a month already present, a month earlier than
  the last, a hash outside the allowed set, and checks the old bytes are a prefix of the new file; tests/views_smoke.py (h)
  covers the three refusals (PASS in run_tests). I also ran live.run by hand on a copy of the ledger: same month -> "nothing
  appended" before any build; an untracked file in macro/views -> "NO ROW WRITTEN: uncommitted changes" (the S5 guard now
  covers macro/monitor); the ledger bytes unchanged. Neither path has an automated test (S10).
- monitor_week.yml diff: schedule unchanged (cron "23 13 * * 6" before and after); the new step skips when the ledger's last
  month is not earlier than the board's last month (shell check) and live.run checks again; the board holds complete
  month-ends only (board.history_json last_full), so no partial month is appended; the step runs `runner --step live`,
  which never calls the replay (the replay step refuses without --i-am-the-logged-run T08); pushes to monitor-record are
  never forced; a refused append exits 3 and fails the step visibly.
- Can live data overwrite history? Not on the views page: views.json is built from the pinned inputs and the weekly workflow
  never runs --step site; the page reads ledger rows only for months after the pinned months; the ledger is append-only.
  views_live.json holds only the newest live month and is replaced each new month (older live months survive in the
  ledger). The monitor board's own time machine does rewrite its last row each week by design (1.9); the views ledger has
  already fixed that month by then, which is the problem below.
- FINDING (M1): 3.9 says live stances are computed "when the board holds month t's readings (monthly averages of month t are
  published 1-3 business days after month-end, 1.9)", and 1.9 says a board built in the first days of t+1 shows t-1's
  averages for FEDFUNDS, GS10, TB3MS, BAA10YM and the H.10 dollar. live.run appends month t on the first Saturday board that
  has month-end t, whatever the age of those readings, and the row is never rewritten. The first live append falls on
  Saturday 2027-01-02, zero business days after 2026-12-31 (1 January is a holiday): December's stances of V04, V05a, V05b,
  V06, V10, V11, V13, V14 and E1 would be read from November's averages and frozen. On the 2026-12-07 board (4 business days
  after month-end) every delay-"none" reading the views use had age 0 at 2026-11; with a Saturday on the 1st-3rd business
  day they would not.

## Job 5. The eleventh line 'risk' against the addendum (a-e)

- (a) record.run_risk: checks CF.cfg_hash(RISK_CANDIDATE) == "ed349d7609" (else stops), refuses if the gm_risk wrappers are
  installed before, runs EX.run_k1(R, RISK_CANDIDATE, D, S, days, seal=None) inside `with RK.installed()`, refuses if they
  remain after; R, D, S, days are the book line's live inputs and data entries; it runs last in engine_lines. Met.
- (b) GATE R: gate_r_risk uses gate_r_line (item 3's thresholds: all months present, corr >= 0.99 with >= 24 non-zero
  months, else 0.0005) against candidate_net_2011-01_2026-09.csv read only when its sha256 is
  7582128610d1521850d8bdd344e95d4b5a2f1d92a1335450425d044238320bf4 (I confirmed that hash; 189 months); a missing or
  changed file fails with the reason; month_checks makes the rows "held, not verified" until a pass. Met.
- (c) period_of: "before the rules were written" for risk months before 2027-01, "live" from 2027-01, restatements keep the
  prefix; other lines always "live". RISK_LIVE_FIRST 2027-01. Met.
- (d) Page: label and sentence word for word as the addendum ("shadow: lowered the 1975-2010 Sharpe by more than the 0.10
  margin"; "Rules written in December 2026 after seeing 1975-2026; these months are not a test."), only on book.html,
  "The frozen book above stays the book of record", 2011-2026 from the saved series, "before the rules were written" under
  a last month before 2027-01, no weekly estimate, no health band, no planning figure (bands loop over LINES only; week.py
  never names the line); no "tested", "safer", "improved" or "did what" on the page. 1975-2010 not shown. Figures checked:
  Sep 2026 +0.4% and 2011-2026 +4.3% a year (saved net plus cash, compounded) equal my computation (0.04344); the frozen
  book's +4.0% on the same months and method (0.04016). Met; see S1 on what it leaves out.
- (e) Code, tests, site line: present.
- Tests I ran (cached store, my clone):
  - tests/gm_record_risk_identity.py (2 min 12 s): book, base, trend, carry, econ, value: net identical True, positions
    identical True (741 / 741 / 716 / 701 / 680 / 536 months); wrappers installed after the runs: False; GATE R of 'risk':
    PASS, 189 months, 0 missing, 189 non-zero, corr 1.00000, largest diff 0.00000; final line "TEN LINES IDENTICAL WITH THE
    RISK LINE ADDED", exit 0. The test compares SIX engine lines, not ten; the four card lines are not compared (M4). The
    ten lines' ledger rows are compared only on invented data (gm_record_smoke "risk" block).
  - tests/gm_record_smoke.py: GM RECORD SMOKE OK. tests/holdout_smoke.py: HOLDOUT SMOKE OK. tests/gm_risk_smoke.py (default,
    synthetic): GM RISK SMOKE OK, 38 passed, 0 failed.
- 8c7de8d: at 9110f1a (before the build) tests/gm_risk_smoke.py FAILS one check ("trial log: rows with family 'risk' ...",
  37 passed, 1 failed), because the deciding run cb99b14 added its 10 'risk' rows to gm/trials.csv and the check counted
  `== 2` absolutely. The change counts the rows already present and still requires exactly two appended, the 103-row
  book / pod digest unchanged and the last trial "risk:candidate:design". A fair repair of a test made stale by the
  deciding run; it does not weaken the check (it could also pin n_risk0 == 10; optional).
- Full record.py run on the cached store: at main 8c7de8d and at 9110f1a it stops at the same place,
  tools/bbgq/lib/b2_batch.py:777 card_rules via holdout.card_nets ("TypeError: Invalid comparison between dtype=period[M]
  and NoneType": the card input files are not in the cached store), exit 2, after the engine runs (at main including the
  risk run) and before any line is written. Confirmed: this is not caused by the risk line. Therefore the first scheduled
  gm_live run (gm_live.yml, the 4th / 10th; next 2027-01-04) will exercise for the first time end to end: the risk engine
  run on refreshed data inside a full run_lines; GATE R of 'risk' on refreshed data (addendum b says a pass is not
  guaranteed); the risk rows 2026-10..2026-12 with period "before the rules were written" appended to returns.csv; the
  'risk' section of status.md and its health flag; the D3 comparison run with risk=False; and the site reading risk rows
  from returns.csv (strategy.js riskBlock with ledger months). Worth watching that run's log.

## Job 6. tests/run_tests.py

`python3 tests/run_tests.py` on a separate copy of the clone at main 8c7de8d (cache copied): it ran to the end (about 28
minutes wall time); last lines "SCREENS SMOKE OK" and "ALL TESTS PASSED", exit 0; 1,220 "ok" lines, 0 FAIL. Inside it: "monitor
views smoke" ok (incl. the ledger refusals and real-data truncation up to the cut month 2019-12) and the gm_site v6 views
checks (lines 1579-1591 of the output) ok. tests/gm_record_risk_identity.py is not part of run_tests (run separately,
job 5).

## Job 7. Screenshots (1280 and 390 px, deviceScaleFactor 1)

Console: no errors or warnings on either page at either width (external fonts were blocked in my sandbox; the pages fall
back to system fonts). No horizontal page scroll (scrollWidth = clientWidth at 1280 and 390). Problems:
- Views page, 390 px, scoreboard: the table is 665 px wide inside a 350 px scroller; the visible part shows name, score and
  interval sorted by score; the halves and the LABEL column ("undecided", hindsight words) are off-screen with no hint to
  swipe. On a phone it reads as a league table without labels (M2).
- Views page, 390 px, paper record table: 792 px in 350 px; only the "1975 to 2010 paper" column is visible, its baseline
  and the second half are off-screen (S11).
- Views page, forecast chart: for neutral items the "like now" bar is dark grey, the "all months" bar light grey; the legend
  says "like now (colour) and all months (grey)" (S12).
- Views page: "Situation S12 (Washout (opportunity))" double brackets (S13).
- Book page: the risk block sits between the book's table and the chart, clear at both widths; at 390 px its table needs a
  swipe for the 2011-2026 column (same pattern as the book's own table; acceptable).
- Book page, Health (not this build): the UK 3-month rate flag still says "A replacement must be registered before
  2027-01", while CLAUDE.md records D2 closed by fallback on 2026-12-10 (S14).

## Job 8. Take down or fix before the user is told

Nothing needs taking down: no licensed value is exposed, the payload is encrypted, every number matches the replay, and no
page claims skill. The MUST items below are fixed before the user is told the dashboard and the risk line are done (M1 at
the latest before the monitor run of Saturday 2027-01-02).

## Corrections

MUST
- M1 (3.9 timing of the live append; before 2027-01-02). Register first, as a clarification under MONITOR_PROTOCOL 3.13
  (no rule changed; monitor rule-change count stays 0): "(h) 3.9 'when the board holds month t's readings' is read as: every
  delay-'none' monthly average the views use (curve, fed_gate and FF, baa, baa_speed, y10_12m, dollar_12m) is
  scored at t with data month t (age 0) on the weekly board; until then no row is written and the step waits for the
  next Saturday (a wait is not a gap)." Code, macro/views/live.py run(), after `month = ...` and the same-month check:
  ```
  bh = json.load(open(board)); k = bh["months"].index(month)
  late = [x for x in READY if bh["score"][x][k] is not None and bh["age"][x][k] not in (0, None)]
  if late:
      log("views live: waiting: month %s readings not yet published on this board: %s" % (month, ", ".join(late)))
      return {"appended": 0, "month": month, "waiting": late}
  ```
  with READY = ("curve", "fed_gate", "baa", "baa_speed", "y10_12m", "dollar_12m") (all age 0 on the 2026-12-07 board;
  realyield is left out because its CPI part normally has age 1; and, if
  the builder agrees, a check that the menu has month t's returns for V08a / V08b); runner exits 0 on "waiting" (only
  "refused" exits 3). Add a views_smoke test: a board whose month-t fed_gate has age 1 writes no row and returns
  "waiting". Rationale: on 2027-01-02 December would otherwise be frozen from November's averages.
- M2 (phone scoreboard; registered condition of 3.7's preamble). gm_site/web/views.js renderScoreboard: in the score cell
  write `<td class="n"><b>${sg(r.score_all)}</b><span class="vw-lab sm">${esc(labOf(r))}</span></td>` and in views.html
  add `.vw-sb .sm{display:none} @media (max-width:640px){ .vw-sb .sm{display:inline-block; margin-top:4px} }`; under the
  table at <= 640 px add the line "Swipe the table to see both halves and the adjusted p-values." (static text, no number).
- M3 (false sentence for a dark view). views.js seesNow: replace
  `let h = on.length ? `<ul>...</ul>` : `<p class="muted">None of its rules is on: it holds no tilt this month.</p>`;`
  with
  `let h = on.length ? `<ul>${on.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : unread.length === v.subrules.length ? `<p class="muted">No stance this month: none of its rules can be read.</p>` : `<p class="muted">None of its rules is on: it holds no tilt this month.</p>`;`
  (V07 then reads "No stance this month: none of its rules can be read." followed by "The valuation rule: source stopped
  since 2025-03".)
- M4 (what the user is told about addendum a). tests/gm_record_risk_identity.py: replace the final print with
  `"SIX ENGINE LINES IDENTICAL WITH THE RISK LINE ADDED (book, base, trend, carry, econ, value); the four card lines run after the risk run and are not compared here (no card inputs in the cached store)"`
  and tell the user: the ten lines' ledger rows are unchanged on invented data, the six engine lines bit-identical on the
  cached store, the four card lines not compared on real data (they never pass through the wrappers; run_risk checks the
  wrappers are removed). Optional: compare the four card lines with and without the risk run on mock card inputs.

SHOULD
- S1 Book page risk block: show the risk side of 2011-2026, computed in strategy.js from D.live.risk (net + cash) and the
  book series on the same months, as one sentence under the table: "In 2011–2026 it took more risk than the frozen book:
  volatility ${a}% against ${b}% a year, worst fall ${c}% against ${d}%." (the RESULT lines: 10.5% vs 7.2%, -20.4% vs
  -16.1%). Add after the label: "In plain words: on the years where the rules were checked, it earned less for the risk it
  took than the frozen book, by more than the margin allowed."
- S2 Plain words. Flags: render member codes with names, e.g. "Asset classes: E2 (views weighted by their record) scored
  above E1 (the combined lean) on the replay; the combined lean stays the headline until the first live review." (drop
  "printed;"), "B2 (the regression machine) did not score above every investor view.", "B1 (the standing ranking) scored
  neither above the combined lean nor above every view." Record table: rename "Shuffled items" to "Same calls on shuffled
  items" and add under the table "Placebo p: how often the same calls on randomly swapped items scored as well (low means
  the choice of items mattered). Holm p: the after-publication p-value adjusted for the number of views tested." If 3.7
  requires the flag text verbatim, keep it and add the names in brackets.
- S3 Heading: "Scoreboard: how much more often each view was right than a standing stance".
- S4 Under each view's "Its record in the replay": "Written in 2026 with the history known; the replay is slightly better
  informed than a live reader." (job 7: with every replay score).
- S5 Flags: add "Too few clean months to judge after publication: V03 (asset classes and inside US stocks), V05a (asset
  classes). Shown with their records; they stay in the combined lean." (from replay.json clean_label).
- S6 Lean section: one line per level under "Where the views lean now", from the scoreboard data: "The combined lean's own
  replay record: ${score} points (${label}; first half ${f}, second half ${s})." (shows level B's -11.4).
- S7 Collapsed view summaries: "${score} pts [${first} / ${second}], ${label}".
- S8 gm_site/views.py check(): also compare p_behind, describe_all / describe_second calls and hit rates, clean_ci90,
  clean_p_holm, clean_months_12, clean_faber_score; run _forbidden over every string of D.views (plain, sub_names, view
  sources) and change macro/views/site.py V08b.rank to "the three strongest are favoured and the three weakest avoided".
- S9 tools/gm_live/record.py: the comment after RISK_BEFORE ("card input that ended by design ...") belongs to
  ENDED_INPUTS; RISK_NAME is unused.
- S10 tests/views_smoke.py: add live.run's two guard paths (same month: no build, nothing appended; dirty macro/views or
  macro/monitor: refused, ledger bytes unchanged), as I ran them by hand.
- S11 Paper record table at <= 640 px: one small table per half (rows: return, volatility, Sharpe, worst fall; columns paper,
  baseline) so paper and baseline sit side by side.
- S12 Forecast legend: "like now (blue overweight, red underweight, dark grey neutral) and all months (light grey)".
- S13 site.py situation names: "Washout (opportunity)" inside "Situation S12 (...)": write "situation S12, Washout
  (opportunity)".
- S14 Book page Health (outside this build): reword the UK 3-month flag to the D2 fallback ("no free replacement found;
  fx_gbp, bd_gb_10y and st_gb_5y hold no position from the 2027-02 decision").

Numbers compared: 2,352 page values (0 real mismatches; 1 checker rounding artefact), plus 42 readings against the pinned
board (0), 1,246 E1 level-months recomputed (0), 378 ledger rows (0), 84 B1 / B2 cells recomputed independently (0).

Token usage of this check: not available to me (no counter is exposed in this session).


## RECHECK (2026-12-11)

APPROVED

Scope: commits adf371b (3.13(h), written before the code), 555851c, d1f9284, d9e16ac on main; gm-site eb7cd43 (run
48736730577, head d9e16ac, success). Same rules as the first check: own clone, read-only except this file, nothing
committed, pushed or started, no password. Scratch: /tmp/claude-0/-home-claude/a8a60852-162d-5d9b-8463-3f9415508c73/
scratchpad/final_check/ (extract2.py, compare3.py, compare2b.py, run_tests3.out, shots/*_v2.png).

1. Diffs (read in full). Files changed since 8c7de8d: MONITOR_PROTOCOL.md (3.13(h) only), this file, gm_site/views.py,
   gm_site/web/{strategy.js, views.html, views.js}, macro/site_data/views/views.json, macro/views/{live.py, runner.py,
   site.py}, tests/{gm_record_risk_identity.py, views_smoke.py}, tools/gm_live/record.py. No change to stance, dial,
   registry, score, series, inputs, ledger or replay code; replay.json unchanged (sha256 7e1991af...); branch
   monitor-record unchanged (58e75fe).
   - views.json: exactly ten paths differ from 8c7de8d: flags 12 -> 14 entries (the new "Names used below: E1 = ..."
     line first and the new "Too few clean months to judge after publication: V03 (asset classes and inside US stocks),
     V05a (asset classes). ..." line; the replay's own flag sentences unchanged); V08b.rank plain text ("three strongest /
     three weakest"); six V15 sub-rule names ("situation S12, Washout (opportunity)" form); "built"; and
     paper.tilts.mean_points 1.0018182726850464 -> 1.0018182726850462 (last floating-point digit, summation order on the
     rebuild; it is printed as "1 point"). No stance, E1, extra stance, score, interval, p, label, forecast or paper record
     value changed; the 2026-11 stances are identical and still equal the ledger's 378 rows.
   - M1: live.py READY = (curve, fed_gate, baa, baa_speed, y10_12m, dollar_12m) = the list of 3.13(h); run() returns
     {"appended": 0, "month": t, "waiting": [...]} before any build or ledger call when a READY reading is scored at t
     with age other than 0; nothing is written (no ledger row, no views_live.json); runner.py exits 3 only on "refused",
     so a wait exits 0 and the workflow's "no ledger change" branch ends the step. tests/views_smoke.py (i) covers the
     wait (fed_gate age 1: "waiting", no build, ledger bytes unchanged), the same-month path and both dirty-tree paths.
     One wording gap (record only, below): the code waits only for a READY reading that IS scored at t with age > 0; a
     READY reading NOT scored at t (score None) does not hold the append, while 3.13(h) says "every ... is scored at t
     with data month t". Under the board's carry rule (Store.monthly carries a monthly average at most 2 months) an
     unpublished average is scored with age 1, so the wait triggers as intended; None arises only when a source has been
     missing for 3+ months (dark), where a strict wait would block every later month. The code's reading is the sensible
     one; 3.13(h) should say so in one sentence.
   - How it behaves next (from 1.9 and the carry rule): Saturday 2026-12-12 and the following Saturdays of December: the
     board's last complete month is still 2026-11, which the ledger holds: nothing. Saturday 2027-01-02 (0 business days
     after 31 December; 1 January is a holiday): the December averages of FEDFUNDS, GS10, TB3MS and BAA10YM are not yet
     published, the board carries November's values with age 1: "waiting", no row, exit 0. Saturday 2027-01-09 (five
     business days later): those averages are published (first business days of January), age 0: December is appended
     once, appended 2027-01-09, window start "close of 2027-01-09". If one source is still late it waits to 2027-01-16; a
     wait is not a gap. Later Saturdays of January: nothing; 2027-02-06 (January ends on a Sunday, five business days
     before): appended if all six are age 0. dollar_12m (Yahoo DXY month-end close) is age 0 from the first board.
   - Menu returns (V08a / V08b) not waited for: I agree. 3.13(h) names board readings only; adding the menu would be a new
     rule; month-end fund closes are known on the first trading day after month-end, before any Saturday run; a missing
     month-t return gives those views no stance that month (3.12 item 4). Suggested (no rule): the live step prints how
     many menu items lack month t's return when it appends.
   - M2 (views.js / views.html): each scoreboard row carries `<span class="vw-lab sm">label</span>` in the score cell,
     shown only at <= 640 px, and the line "Swipe the table to see both halves and the adjusted p-values." (phone only).
   - M3: seesNow writes "No stance this month: none of its rules can be read." when every sub-rule is unread; views whose
     rules are readable but off keep "None of its rules is on ..." (V05b, V06, V11, V14 at 2026-11: correct).
   - M4: the identity test prints "SIX ENGINE LINES IDENTICAL WITH THE RISK LINE ADDED (book, base, trend, carry, econ,
     value); the four card lines run after the risk run and are not compared here (no card inputs in the cached store)".
     Re-run by me: six lines net and positions identical, wrappers removed, GATE R PASS 189 months corr 1.00000.
     record.py: comment moved back to ENDED_INPUTS, unused RISK_NAME removed (no other use in the repo); no behaviour
     change.
   - SHOULD items applied: S1, S2 (names line, "Same calls on shuffled items", plain note on placebo / adjusted / Holm p),
     S3, S4, S5, S6, S7, S8 (views.py now also checks p_behind, clean interval / Holm p / months / four-item score, every
     calls and hit rate, and runs the word check over plain words, sub-rule names, sources and names), S9, S10, S11, S12,
     S13. S14 (Health text on the UK rate) not applied (outside this build).

2. Page against replay (fresh preview build of d9e16ac, same method): 2,358 page values compared, 0 mismatches
   (952 scoreboard / record tables / forecast / paper / combined-lean lines + 1,406 lean counts, chips, strips, E1 view
   counts; E1 recomputed for 1,246 level-months, 0 differences). New elements:
   - combined lean's own record: "+3.6 points (undecided; first half +3.0, second half +3.4)" and "+0.6 points (undecided;
     first half +4.0, second half −11.4)" = replay.json.
   - collapsed summaries "score pts [first / second], label" for all 26 view-levels = replay.json.
   - paper record now one table per half: every figure = replay.json.
   - book page risk sentence: "In 2011–2026 it took more risk than the frozen book: volatility 10.5% against 7.2% a year,
     worst fall −20.4% against −16.1% (returns before interest on cash)." Recomputed by me from the saved series
     (candidate_net_2011-01_2026-09.csv, 189 months) and series.csv's book column on the same months: volatility
     (monthly sample s.d. x sqrt 12) 10.49% and 7.22%, worst fall (compounded, before cash) −20.36% and −16.08%: equal at
     the printed digits and to the run report. Only the code comment in strategy.js says "(net + cash for both)" while
     the code uses returns before cash; the page sentence is right (cosmetic).

3. Wording: on the rendered page (all views open) no "winner", "best", "proven", "beats", "outperforms", "behind chance",
   "ahead of chance", "0.05", "most often", "nearly", "reached", "does not work", and the old heading is gone; required
   sentences present (headline, names line, too-few-clean-months line, V07 dark words, V15 too few calls, paper line,
   overlapping windows, "not adjusted for the number of views tried", the hindsight and replay words under every
   record: 17 times). Book page: no "tested", "safer", "improved", "did what". Phone, 390 px (deviceScaleFactor 1): no
   page-level horizontal scroll, no console message on either page; in the scoreboard every one of the 20 rows (level A)
   and 13 rows (level B) shows its label ("undecided", "too few calls" for V15 B, "yardstick, not tested" for B1) inside
   the visible width next to the score; the hindsight words sit in the last column, reachable by the swipe the page now
   names. The paper record fits the width (two small tables). V07 reads "No stance this month: none of its rules can be
   read." followed by "The valuation rule: source stopped since 2025-03" (screenshot v07_390_v2.png).

4. tests/run_tests.py: on a copy of the clone at d9e16ac with the cache and WITHOUT the site workflow's
   git-ignored live files: ran to the end (17 min 28 s CPU), last lines "SCREENS SMOKE OK" and "ALL TESTS PASSED", exit 0;
   1,220 "ok", 0 failed checks (the one "FAIL lib gm\trials.csv" line is a planted stop inside a passing check, as in the
   first run). Included: "monitor views smoke" ok (with the new (i) checks) and the gm_site views checks ok. A first run
   on a copy that also held the live files I had copied in for the preview (gm/site_data/live_*.json/csv/gz,
   macro/site_data/views/views_ledger.csv, all git-ignored) STOPPED in tests/gm_site_smoke.py line 622 with
   "RulesError: rules_markets.csv has no row for: bd_au_10y, ...": gm_site/rules.load_detail adds rows from the real
   live ledger to the test's mock detail file. That is a test-isolation fault older than this build (it does not occur
   in a clean checkout, CI or the site workflow, which runs no tests); listed under Open.

5. Published gm-site (eb7cd43) against my preview of d9e16ac: the same 20 files; all 18 non-data files equal with the
   build stamp masked; data/data.bin is not gzip, holds no readable "score_all", keyinfo plain false, AES-256-GCM,
   PBKDF2-SHA256 250,000.

Open (record only; none blocks):
- 3.13(h): add one sentence: "A READY reading that is not scored at t because its source stopped does not hold the
  append; the views read it as missing (3.12 item 4)." (the code already does this).
- tests/gm_site_smoke.py reads the git-ignored live ledger (gm/site_data/live_ledger.csv.gz) through rules.load_detail's
  live rows, so the suite fails when the site workflow's live files are present in the checkout (see 4). Make the test
  pass an empty or temporary live path. Pre-existing, not from this build.
- strategy.js comment "(net + cash for both)" -> "(returns before interest on cash, as the run report)".
- S14 Health text (outside this build).

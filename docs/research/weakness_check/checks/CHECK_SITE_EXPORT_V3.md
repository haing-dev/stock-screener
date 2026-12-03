# CHECK_SITE_EXPORT_V3 (independent check of commit 0eae22f, gm_site_export_v3)

Code checked from `git archive 0eae22f` in check_x3/repo (the local main checkout is one commit behind 0eae22f; the repo was not touched).

## Verdict: APPROVED WITH CORRECTIONS (one must-fix before the PC run)

## MUST FIX before the PC run

1. **Gate 5 does not check the printed carry and value measures** (`tools/bbgq/lib/site_export3.py:455-470`, `gate_carry_value`). The gate rebuilds the scores from `mf["C"]` / `mf["V"]`, which are the engine's internal frames. It never uses `mf["carry_m"]` / `mf["value_m"]`, which are the frames that get printed. The ranks at :317-328 are also computed from C and V. On the printed lines, `value_m` is tied to nothing: the printed-form check reads only `value_rank`.
   - Planted test on the sealed cloud run: `value_m` printed one month late passes every gate of the job (gate 5 True, printed form 0 differing).
   - The registration says the job "re-forms the score from the printed measure with the engine's own rule and compares". As coded, the gate is weaker than that.
   - Exact fix: in `gate_carry_value` change the defaults to `C = mf["carry_m"] if C is None else C` and `V = mf["value_m"] if V is None else V`. In `market_frame` (:317) iterate `(("carry", carry_m), ("value", value_m))` for the ranks. Since `value_m` is defined after the loop, move `value_m = ...` (:329) above it.
   - I ran the changed defaults on the sealed run. Clean: PASS (carry 9,339 cells, value 8,015 cells, 4.4e-16). With carry_m and value_m shifted one month: FAIL (carry 2.75, value 3.0).
   - Ranks rebuilt from the printed `value_m` match the coded ranks (0 differ), so the change moves no number.
   - The lib hash changes, so update the pin `LIB_SHA["site_export3.py"]` (job :51) and the gm/CHANGES.md hash. Then re-run tests/site_export3_smoke.py and site_rules_interim.py.

## SHOULD FIX

S1. **No job gate ties a printed line's month to the book** (`site_export3.gate_sums` :378 sums the in-memory frame, not the printed rows). If `long_rows` labelled a whole line one month late, every job gate would still pass (planted on the sealed run: all True). My check, which sums the printed `book`/rule fields by class against `v2frame`, catches it (0.13; clean 2.8e-17). `gm_site.rules.check_against_positions` would catch it at site build. Fix: add a gate over the parsed MK lines. Per month and class, take the sum of the printed book / trend / carry / value / econ fields and compare it with v2 `{class}_net` / `{class}_{rule}` within 5e-5 x (number of lines) + 1e-9. Put it after `export_equal` in job section 6 and include it in the final `if not (...)`.

S2. **A masked risk reading can be recovered from `s_econ`.** `s_econ` is printed to 4 decimals with the other theme readings, so tanh(risk/2) = (number of themes) x s_econ - (sum of the other terms). This recovers the risk reading to about 3e-4. Mock example: eq_us_spx 1990-06 with a planted ('R', eq_us_spx) cell. It prints risk "+1" and s_econ 0.0855, which gives risk ~0.135. The registration does allow scores, and the frozen A1 panel has no ('R', eq_*) cell (its cells are R gold, R corn, C wti), so no line is affected on the PC. Fix if wanted: print `s_econ` as a direction where vendor_risk is set, or record this as accepted. The masked trend and carry readings cannot be recovered this way: their scores carry only signs and ranks.

S3. **Site consumer** (gm_site/rules.py, gm_site/web/index.html). Publishing the per-market reasons should wait for these fixes; the PC run need not.
   - (a) `rules.py` NUM_FIELDS drops `carry_rank` / `value_rank`, and the page re-ranks (`rankIn`, index.html:533) among printed lines of the same type only. On the interim file, carry shows the wrong "of n" in 2,641 of 9,328 lines and the wrong place in 990. Value: 757 wrong n, 555 wrong place. Use the printed k/n: place = n + 1 - k, highest first; `*` means a tie.
   - (b) Value "cheaper half: long" (index.html:575) is judged by `place <= n/2`. For odd n the middle market has a zero weight, and on 11 of 7,276 lines the claim contradicts the position. Use the sign of `s_value` or of the value position.
   - (c) Masked tokens "+1" / "-1" / "0" are parsed as numbers (`_f`). A masked theme reading becomes z = 1.0 in the theme table and its sparkline. A masked `value_m` would show as "+100.00%" (value has no masked branch). Store None for the fields named in flags and keep the direction apart.
   - (d) Trend: a reading printed as 0.0000 is usually a missing month, filled with 0 (402 design lines; platinum, copper, wheat, sugar and others). The vote then says "All readings point up: long at full size" while the score is 2/3, and the word list comes out as "... up,  down". Treat 0 as "no reading".
   - (e) Carry for natgas and gasoline is after the X1 seasonal step. Its sign means "more or less than usual for the season", not "pays / costs its holder". Commodity carry should read "% a year".

## Notes for the site author (units and plain meaning)

- Positions (`book`, `trend`, `carry`, `value`, `econ`): position x the engine's annual volatility estimate, as a fraction. This is a stand-alone risk size, signed (+ = long).
- `s_*` scores, the number the engine turns into a position:
  - trend: -1, -1/3, 0, +1/3 or +1.
  - econ: between -1 and +1.
  - carry: 0.5 x rank part + 0.5 x sign. Rank part = demeaned rank x n / sum of absolute ranks. Seen up to ±1.45.
  - value: the rank part alone. Seen up to ±2.0.
  - Carry and value scores are not bounded to ±1.
- `r1`, `r3`, `r12`: the market's compounded return **above cash**, futures-style (it includes the carry and roll; for currencies it includes the interest differential), over the past 1, 3 and 12 months ending at month-end t. Fraction (x100 = %). Missing months count as 0. The sparkline is a level of these returns, not a price.
- `carry_m`, a fraction **a year**:
  - bonds and 2-5 year notes: yield minus last month's 3-month rate (x100 = percentage points a year);
  - currencies: local 3-month rate minus the US rate, both last month's OECD averages (points a year);
  - energy (wti, heatoil; natgas, gasoline after X1): annualised roll yield 12 x (F1/F2 - 1) (x100 = % a year).
  - Energy carry is **annualised, not monthly**. For natgas and gasoline it is that roll yield minus its usual value for the calendar month. Gasoline has no measure in the design months.
  - Brent, metals, grains and the other commodities have no carry. Stock indexes are not in carry.
  - The GBP and EUR 3-month rates end 2026-01 and are carried forward, so the latest-decision carry of those two is stale.
- `value_m` (fraction; high = cheap for every type):
  - stock index: trailing 12-month dividend yield. Non-US = the 12 months ending 12 months earlier (E4 lag). US = SPY total return minus the S&P price return, current, clipped 0-10%. Only the French-data countries plus the US have one.
  - bonds (10y and 30y only): 10-year (30-year) yield minus the 3-year average of year-on-year CPI. This is a real yield; high = cheap.
  - currencies: minus the 5-year real change against the dollar, in log units: -(log change of the dollar value of the currency + cumulative local-minus-US inflation). High = the currency fell in real terms = cheap. The page's `-v x 100 %` is right (log points ≈ %).
- `carry_rank`, `value_rank`: k/n ascending among all markets of the class block with a measure, including markets with no line that month. n = highest carry / cheapest. `.5` = averaged tie; `*` = a tie somewhere in the class.
- Theme readings, z-like: 12-month change divided by its trailing 10-year volatility, not demeaned, clipped ±3.
  - inflation: change in year-on-year CPI (1-month lag); + = inflation rising.
  - trade: change in minus log trade-weighted exchange rate (BIS); + = the currency weakening.
  - monetary: change in the 2-year yield (US, DE, CA, AU, JP) or the 3-month rate; + = rates rising.
  - risk: average of (12-month stock-index return / annualised 10-year vol) and (minus the change in the **US** Baa-Treasury spread, all countries); + = stocks up, credit improving.
  - Stock index and bond: their own country. **Taiwan reads Korea, Hong Kong reads China, Stoxx 50 reads Germany.** Germany's risk reading uses the Stoxx 50.
  - Currency: local minus US, so the range is up to ±6; + inflation = local inflation rising faster than US inflation. Euro = Germany.
  - Commodity: mean of US, DE, JP, CN.
  - The sign table (rules_markets) gives each theme's effect for the market type, e.g. stock indexes: inflation -, trade +, monetary -, risk +.

## Answers 1-10

1. **Registration.** The job prints:
   - every v2 gate and status line (unchanged, with "no POS line" changed to "no MK line");
   - the versions line; `EXPORT CODE PATH`; `SITE EXPORT V3 UNLOCK`;
   - `V2 FRAME = V2 RUN`; per run `SCORE SOURCE`, `PER-MARKET SUMS = V2 FRAME`, `TREND SCORE = READINGS`, `ECON SCORE = THEME READINGS`, `CARRY / VALUE SCORE = MEASURES`;
   - `SIGN AGREEMENT (not a gate)`; `EXPORT = SOURCE (MK)`; `SCORES FROM THE PRINTED FIELDS`;
   - `MASKED | market | months` (metadata); `MASKED FIELDS PRINT A DIRECTION ONLY`; `PASS SITE EXPORT V3 GATES`;
   - the banner, `MKT HEADER`, MKT lines, `MK HEADER`, MK lines, `MK SHA`, wall time, DONE / END, and `STOP:` lines.

   All are gate, status or registered data. The MK fields are registered (a)-(c) plus the declared `carry_rank`; nothing unregistered is printed (job :420-513), and no v2 POS line is printed.

   The departures:
   - Score read back: a correct reading of "as the engine forms it". It makes sign agreement 1 by construction, but that line was never a gate, and the extra "carry vs sign of measure" (0.92) is informative.
   - 6-decimal measures: harmless; vendor measures are masked anyway.
   - `carry_rank` and the printed-form gate: real additions; it catches P1, P3, P5 and P6 below.

   Softer than registered: gate 5 (MUST FIX 1). Missing: nothing else. Every v2 gate is kept (diff of the job against v2 checked).
2. **Vendor rule.**
   - Frozen A1 cells: ('R', cm_gold) 1980-01..2000-08, ('R', cm_corn) 1971-12..2000-07, ('C', cm_wti) 1984-11..12 (a1_panel.build :389-446; gm_a1_v2.txt; "3 groups").
   - A1 also recomputes S on the extended R. Only commodity value (out of the book) and the risk theme (equity R only) read R, so no other printed field depends on the gold or corn cells.
   - Windows are right:
     - r_h masked t ∈ [a, b+h-1] (:279);
     - carry: month t, or from a to the end for X1 (x1_adjust reads every earlier same-calendar-month value);
     - value: month t;
     - risk: [a, b+119], using themes' choice of the first EQ_CC index present (same column set). Rolling 120-month std plus 12-month sum: correct.
   - A masked line prints "+1" / "-1" / "0" (empty if NaN) and a flag, e.g. `... | +1 | ... | vendor_return+vendor_risk`.
   - Ranks of a masked measure carry no more than the printed score (s_carry and s_value are linear in the rank), so they are consistent with "scores printed".
   - The one recoverable masked number is the risk reading via s_econ (S2); none on the PC panel.
   - STOP and error text: `frames()` gives type and code frames only, with numbers of 3+ decimals scrubbed. Gate lines print only score or position differences and counts.
   - pos x vol reveals scalers only, as accepted in v2.
3. **Seal.**
   - Nothing is written except by `ensure_free_inputs`. Export3Unlock.mark raises; the smoke test confirms no .pyc and the marker unchanged.
   - 2011+ is read only after sections 1-3 and the unlock, and the unsealed theme loaders (`econ_readings_open`) only after the v2 gates PASS.
   - MKT and MK lines print only after `if not (oks and eq3[0] and okm and leaks == 0 and okf): stop`, which covers every gate, V2 SHA included (job :493).
4. **Correctness.** My own script (scripts/hand_check.py, no site_export3 import) checked these market-months: eq_us_spx 1987-10, eq_jp_nikkei 1998-08, bd_us_10y 1994-03, bd_de_10y 2008-10, st_de_2y 2003-05, fx_gbp 1992-09, fx_aud 2007-06, cm_natgas 1996-01, cm_gasoline 2005-08, cm_wti 2001-03, cm_copper 2008-06.
   - What it recomputed: book and rule pos x vol; r1, r3, r12 by compounding R; the trend and econ scores; carry from raw loaders (yield_of - rate, rate3m differences, eia_rolled, my own x1); value from raw loaders (bond real yield, FX formula, S['V'] for equities); the four theme readings from `themes()` per country.
   - Result: **0 differences** (11 market-months, 12-16 fields each).
   - Value is v1 (`value_values`, VALUE_DY_LAG 12; A1_INCUMBENT has no grid). Directions per type are in the notes above.
5. **Cross-checks vs tautologies.** Planted on the sealed cloud run (scripts/plant.py):

   | Planted error | Caught by |
   |---|---|
   | P1: readings of t-1 in the frame | trend, econ and printed form; **value not caught by anything** |
   | P1b: readings shifted only in the printed rows | printed form only |
   | P2: whole line labelled one month late | **nothing in the job** (S1); the site build would catch it |
   | P3: wrong country (fx_aud→NZ, ftse→FR) | econ gate and printed form |
   | P4: country label only | nothing (label taken from the same map) |
   | P5: value rank reversed | printed form |
   | P6: carry printed before X1 | printed form (27 lines) |

   - Partly tautological: SCORE SOURCE and the trend_signal leg (engine against itself), export = source (rows against their own print), sign agreement (= 1 by construction).
   - Real cross-checks: sums vs v2, readings → scores, themes → econ, printed form.
6. **Hand check:** see 4. Everything matches the interim file (sha 52bddd6e... confirmed, 16,586 rows).
7. **Parser.**
   - Refusals are covered by the smoke test: STOP, gates line, DONE, MK SHA, field count, month range, last month, unknown market, unflagged direction.
   - Mock report from the sealed run with planted cells (SR.LAST = 2010-12): parser exit 0; `load_detail` OK (432 months, 62 markets); `check_against_positions` against the run's v2 frame: worst 0.0009, PASS.
   - The consumer turns masked tokens into numbers (S3c).
8. **PC first run.**
   - All five LIB_SHA pins equal the repo files, and the job, parser and interim hashes equal gm/CHANGES.md.
   - Imports: numpy and pandas only. `cut_inputs` with one argument returns the dict. Sections 1-5 are those of v2, which ran.
   - Extra work: one family_positions, trend_signal and theme pass per run. The interim (one run) takes about 65 s in the cloud, so expect v2's 377 s plus a few minutes.
   - Memory: small frames. Report about 28k MK lines, ~5.4 MB.
   - After MUST FIX 1, re-pin.
9. **Tests:** tests/site_export3_smoke.py: SITE EXPORT3 SMOKE OK (14 s). tests/site_export2_smoke.py: SITE EXPORT2 SMOKE OK.
10. **Other things that would mislead a reader:** see S3 and the notes. In short: the site's own ranks, "flat" readings that are missing months, X1 carry wording, Taiwan and Hong Kong read Korea and China, the US credit spread is inside every risk reading, trend readings are above cash, and non-US dividend yields are a year old.

Tokens used: about 160k.

Helper scripts: check_x3/scripts/hand_check.py, plant.py, parser_check.py, fix_check.py; mock parser output in check_x3/parser_out.

**Plain summary:**
The export computes the right numbers: my own recomputation of 11 market-months matched exactly, and licensed data are hidden as intended.
One check is weaker than registered: the printed value figure is not compared to anything. A one-line change fixes it and needs a new hash pin before the PC run.
The site page should use the exported ranks and handle hidden or missing readings before it shows the per-market reasons.

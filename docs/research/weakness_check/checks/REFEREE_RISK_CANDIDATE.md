# Referee: risk candidate gm-3.0.0-risk (gm/CHANGES.md, entry of 2026-12-10)

Referee: a separate agent that did not propose the entry (TESTING_PROTOCOL 7.14 item 6 (a) and (b)). Read only:
gm/CHANGES.md (top entry), docs/research/global_macro/review_2026-12-10/ (REGISTRATION.md, REVIEW.md, diagnostics.py,
output.txt), TESTING_PROTOCOL 7.7, 7.9-7.14, gm/book.py, gm/vol.py, gm/config.py, gm/stats.py, gm/execution.py,
gm/seal.py, gm/signals.py (cs_rank, x1_adjust), tests/holdout_smoke.py, tools/bbgq/lib/diag_a2.py. Nothing was run;
no number of any new version was computed. The only arithmetic below is the break-even volatility implied by F2's own
formula and the engine's cost table (no data).

**Verdict: APPROVED WITH CORRECTIONS.** The idea is sound and the entry is honest about its status (7d). It must not
run until the 12 MUST corrections below are written into the entry: the running count is wrong (8, not 5); editing
gm/ breaks the freeze hashes that tests/holdout_smoke.py checks; logging the runs as family "book" breaks the frozen
trial digest; F1 and F2 are not defined tightly enough for two builders to agree; seal, inputs, measures, ties and
gate failures are not written; two stated reasons do not match the review's printed numbers; and the headline clause
conflicts with 7.9 item 5.

---

## Outcome table (6a)

Notation: G = the engine gates of 7e; (i), (ii-a) 1975-89, (ii-b) 1990-2010, (iii) = the RISK measures; RET = the
RETURN test. "Covered" means a written consequence (7a-7e) applies as the entry is written today.

| # | Outcome | Written consequence today | Gap and proposed consequence |
|---|---|---|---|
| 1 | Reproduction 24/24 fails with the keys off | NONE (7e lists the gate, not what follows a failure) | Gap A: nothing is run; fix, re-run every gate; a fix that changes a written definition is a new entry (correction M9) |
| 2 | Truncation test fails at a cut date with the keys on | NONE | Gap A (same) |
| 3 | Independent code check finds a must-fix before the run | NONE | Gap A (same) |
| 4 | Independent check of the run finds an error after numbers exist | NONE | Gap B: consequence waits; fix without changing any written definition; repeat once with the first result printed beside it; a second error or a definition change closes the entry "not run cleanly", nothing changes (M9) |
| 5 | SealBreach raised in the design run | NONE | Gap A (an engine fault) |
| 6 | (i), (ii-a), (ii-b), (iii) all hold; RET holds | 7a | none |
| 7 | All RISK hold; RET lb95 < -0.10 | 7b | none |
| 8 | All RISK hold; RET lb95 exactly -0.10 | 7b only if "> -0.10" is read strictly (gm.stats tests ">") | Write "strictly" (M8) |
| 9 | All RISK hold; RET not computable (fewer than 24 common months, lb95 NaN) | NONE ("does not hold" not defined for NaN) | Gap C: a measure that cannot be computed on a clean run counts as not holding -> 7b (M9) |
| 10 | Candidate identical to incumbent (keys do nothing) | RET holds (paired_sr_test returns lb95 = 0, "identical"); (i) ties -> fails -> 7c | Covered once the tie rule is written (M8); in practice it is Gap A (code fault) |
| 11 | (i) candidate's largest single-market loss larger | 7c | none |
| 12 | (i) equal | 7c on the literal word "smaller"; not stated | Write the tie rule (M8) |
| 13 | (i) not computable | NONE | Gap C -> 7c (M9) |
| 14 | (ii) lower in one era, equal or higher in the other | 7c | none |
| 15 | (ii) equal in an era | 7c on the literal word "lower"; not stated | Write the tie rule (M8) |
| 16 | (ii) the incumbent never binds in an era (both shares 0) | 7c by the tie (an empty measure fails the candidate) | Proposed: "not applicable in that era, counts as held" (M8). output.txt shows the incumbent binding in 0.20 and 0.26 of months, so this should not occur on a correct run |
| 17 | (ii) not computable (no month with a net return in an era) | NONE | Gap C -> 7c |
| 18 | (iii) equal | Holds ("not higher") | Covered; write it (M8) |
| 19 | (iii) higher | 7c | Covered, but see review Q6: as written it can fail only because F3 lets the book take its target risk; measure fixed in M8 |
| 20 | (iii) not computable | NONE | Gap C -> 7c |
| 21 | Any RISK fails, RET either way | 7c | none |
| 22 | F2 excludes every market of a class in some month | Run behaviour not defined (the class block has no return that month) | Definition gap, not an outcome gap: written in M5 |
| 23 | A market with no volatility (v missing), or a group with fewer than 3 volatilities | Partly: "else v* = v"; v missing not covered (a NaN-skipping max would invent a position) | Definition gap: v* missing wherever v is missing (M4) |
| 24 | F1 or F2 never binds in 1975-2010 | Covered (gates still decide); the run then tests little of that rule | Print counts of floored and excluded market-months per era (already "reported"); no new consequence |
| 25 | The F1 / F2 / F3-alone runs fail or are missing | NONE | Proposed: the decision rests on incumbent and candidate only; the report is not published until the alone-lines exist (M9) |
| 26 | The 2011-2026 lines favour or disfavour the candidate | "described only"; not stated that they change nothing | Write "change no consequence, whichever way they fall" (M9) |
| 27 | 7a or 7b applies, then the live "risk" line has no GATE R reference (no column in series.csv) | NONE: the strategy-record rule makes it "held, not verified" forever | Gap D: name its reference series (M12) |
| 28 | 7a or 7b applies, then the user asks to make it the headline | 7a: "needs the user's yes" | Conflicts with 7.9 item 5 (promotion only on the live record); fixed in M11 |
| 29 | Bootstrap returns se NaN but lb95 finite | RET read from lb95 only | Covered |

Gaps without a written consequence: A (gate failure before the run), B (error found after the run), C (a measure
that cannot be computed), D (no continuity reference for the live line), plus the tie rules (12, 15, 16) and the
2011-2026 statement (26). Proposed wording is in corrections M8, M9, M12.

---

## Review (6b)

### 1. Are F1, F2, F3 fully defined?

No. Two careful builders could write different code in these places.

F1 (vol floor)
- Which object is v. The engine's sizing volatility is the frame `vol` returned by `VM.estimate(R, cfg, daily)`
  inside gm/book.py family_positions (line 106) and family_positions_v (line 246). For A1_INCUMBENT (vol model
  "hybrid") that frame is already floored at 0.75 x the 10-year estimate and filled with m36 where the blend is
  missing (gm/vol.py lines 66-72). The entry should say v = that final frame, and that v* never feeds the hybrid's
  internals (fast, slow, its own floor).
- Scores. Trend kind "sign" (config BASE) does not read vol, but trend_signal "cont" and the grid's graded versions do
  (book.py 74-76, 168). The entry should say v* replaces v only in sizing, never in a score.
- Where else vol is used: the per-market cap in _finish (book.py 465) receives the vol returned by family_positions,
  so v* reaches it only if family_positions returns v*. The alternative-commodity risk share (book.py 147-149) also
  reads vol (inactive while BBG_SWITCHES alt_commodities is False). The output key "vol" (used by diagnostics and the
  site exports) must be named: v* or v.
- Median: "the markets j of i's group that have a volatility at t" does not say whether i itself is included (the
  review's Q14 included it, diagnostics.py line 351) or whether "have a volatility" means present and finite.
- Missing v. `max(v, floor)` written with pandas `max(axis=...)` or `concat(...).max()` skips NaN and would give a
  market with no volatility a v*, and so a position the incumbent never had. Must be: v* missing where v is missing.
- Groups: "every eq_ market" etc. should be written as name lists in the config (cfg_hash then pins them). The three
  sp_ columns are in R but are not book markets (output.txt cell 7).

F2 (cost ceiling)
- Where the "missing score" is applied. Trend is computed inside family_positions from R (book.py 107); the carry
  score is built by G.x1_seasonal (book.py 110), and x1_adjust (gm/signals.py 438-455) reads a 12-month rolling mean
  and the history of same-month values. Masking the raw S["C"] before X1 would change the adjusted carry of later
  months and of other months' seasonal means. The mask must be applied to each family's final score after it is
  built (after X1), never to R or to raw inputs.
- Class count. family_positions divides by n = markets with a position in the class (book.py 140-141). An excluded
  market lowers n, so every other market's position rises by n/(n-1) before the block scaler. The entry says ranks
  use the remaining markets but not this; it should say so, since a builder could instead zero the final position.
- cs_rank (signals.py 538-543) returns nothing when fewer than 3 markets have a score. Value ('cs') then holds nothing
  in that class; Carry ('half') keeps its sign half at half weight (book.py 138). Same as today for small classes,
  but it should be written.
- Exit trade. If the excluded market's final position is left as NaN, `pos.diff().abs()` in _finish (book.py 482)
  gives NaN and the exit trade is not costed. Through the score mask, `total` is filled with 0 (book.py 405), so the
  position becomes 0 and the trade is costed. Write: "final position 0".
- Window. "the avg_months month-ends up to and including t (at least min_months of them)": write as rows t-11..t of
  the monthly grid, mean of the present values, at least 6 present (pandas rolling(12, min_periods=6)).
- Inputs: c_i = cost_bp(i)[0]/1e4, n_i = cost_bp(i)[1]; EM equities have n = 0 and a 1% a year short borrow that h
  does not count. F2 alone: v* = v. Order: F1 first, F2 reads v*, F2 does not change v*.
- A whole class excluded: the block holds nothing that month, its return is missing and its scaler reads the months
  it has. Not written.
- pos_fix (tranches, E8) is not used by run_k1, so it does not matter for this run; the live record also uses run_k1.

F2 in plain arithmetic (from its own formula and gm/book.py cost_bp, no data): h > 0.10 exactly when the 12-month mean
of v* is below 20 x c x (n + 1). That is 1.0% a year for bonds, notes, US stocks and emerging stocks; 2.0% for other
developed stocks and developed currencies; 8.0% for emerging currencies; 4.8% for most commodities and cm_aqr_ew;
10.4% for oil products; 15.6% for natural gas. So F2 is a minimum-volatility rule by cost class. The 8% line for
emerging currencies is high: a pinned real or won floored by F1 to half the currency median is still likely to be
excluded. This should be printed in the run record so the reader sees what F2 is.

F3 (gross weights)
- "notes up to 2 years" and "5-year notes" should be written as names (as in F1). The key exists (E11, _finish
  lines 467-469); A1_INCUMBENT has no gross_weights and no cap_groups, so `variant` sets it cleanly. Weighted gross is
  taken after the per-market cap, as today.
- F3 lets face value rise above 5 times capital (a 2-year note counts 0.2). The unweighted gross should be printed
  beside the weighted one, because the 5x limit was also the book's leverage limit.

### 2. Look-ahead

None found in the three definitions.
- The peer median at t uses only volatilities present at t. A market that enters the panel later is simply absent
  from earlier medians; group membership is fixed by name before the run (hindsight in choosing names, see Q3, but
  no future data).
- The 12-month mean reads v* at t-11..t only. cost_bp is a fixed table.
- v itself is point in time: m36, the 10-year estimate and the monthly EWMA are trailing; the daily EWMA is sampled at
  the last daily row of the month (gm/vol.py 34-37).
- k = 1: positions are decided at the month-end close and earn from the first NYSE day of the next month
  (gm/execution.py 88-120). Nothing in F1-F3 reads that day.
- The seal is not written. The review's cloud run used seal=None (diagnostics.py 238-239). With seal=None the
  December 2010 decision earns into January 2011, and k1_returns adds the first NYSE day of 2011-01 to month 2010-12.
  The deciding numbers must come from a sealed run (seal="design": inputs cut at 2010-12-31, holdings cut at that
  close, check_output guards every output). The 2011-2026 lines need a second run with seal=None. Correction M7.
- One wrong placement would create look-ahead-like damage: masking raw carry before X1 (Q1 above).

### 3. Are the stated reasons true to the printed numbers?

Checked against output.txt. Matches: 66% of months (Q11 2011-26 "binds in 0.66"); 56% of notional ("0.56"); 41% cut
(scale-down 0.59); 20-26% before 2011 (0.20, 0.26); Japan 2-year 1.51 of capital; 7.2% delivered volatility; Brazil
January 1999 (book -9.5% cloud / -9.6% record, fx_brl -9.89% of capital, vol/peer 0.17, notional 0.29, -56.8 sizing
units); won pinned in every held month of 1975-89 (1.0); Japan 2-year every month since 2011 (1.0); Japan 10-year 81%
(cell 7, 0.81); pinned markets earned 1.92-2.97% a year before costs in 1975-2010 and 0.35% in 2011-26 (cell 7);
Japan 2-year 0.48 (Q15) with 0.20% earned and 0.20% cost; median market 0.032; markets above 0.10 took 55% of face
value and 39% of cost, net 0.16%; costs 1.24 of 3.94% (share 0.32); October 1987 7.8 forecasts; |z| > 3 in 4.0% vs
2.1%; every era figure in REVIEW section 1 except the one below.

Mismatches:
1. Running count. The entry, REGISTRATION.md and REVIEW.md say 5. The count kept in gm/CHANGES.md is 8 (strategy
   record entry, amendment A8, line 283-286; the D2/E1 entry, line 99, "unchanged (8)").
2. "Groups (fixed in the review's addendum 2 before any number)". Addendum 2 names "commodities" with no exception;
   Q14 (diagnostics.py cell 6) put cm_aqr_ew in the commodity group and printed it pinned in 92% of its held months of
   1990-2010 (output.txt cell 7, last line). The exclusion of cm_aqr_ew was decided after that number; so was leaving
   out the three sp_ columns (cell 6 had them in the 10-year group, cell 7 removed them). The exclusion is defensible
   (a basket is less volatile by diversification), but the claim "before any number" is not true for it.
3. "Japan's 2-year note: 0.48 a year". This is Q15's measure: actual trading plus rolls, divided by |position| x the
   unfloored sizing volatility (diagnostics.py 356-379). F2's h counts one round trip a year and the floored v*, so
   0.48 is not an F2 value, and no F2 value is known.
4. "A position that costs more than a tenth of a Sharpe unit a year to hold cannot earn its keep." Q15 does not show
   this. The markets above 0.10 netted +2.29% a year in 1990-2010 (gross 2.63, costs 0.34) and +0.16% in 2011-26;
   Japan's 2-year note earned exactly its cost (0.20 / 0.20) in 2011-26. REVIEW W3's title ("cost more to hold than
   they can earn") overstates the same numbers. The rule is a prior (Carver), not a finding.
5. "a market rule is planned at 0.3 to 0.4" reads like the book's planning Sharpe 0.37, which is the 2011-26 holdout
   figure. Carver's speed limit rests on his own assumed pre-cost Sharpe of about 0.4 per instrument (a third of it is
   about 0.13). Cite that, not our planning figure.
6. REVIEW W1: "11.1% before the limit": 11.1 is before both caps; after the per-market cap and before the 5x limit it
   is 11.0. "A third of the intended risk, and of the return, was never taken" and "The Sharpe ratio is not much
   changed by this": Q11 printed volatility only; no return or Sharpe before the limit was computed.
7. REVIEW section 1: "the four types of market carry about equal risk (21-34% each)": the printed shares run 0.17-0.34
   (commodities 0.17 in 1975-89).
8. REVIEW W2: "three times as common as elsewhere (13% against 4%)": 13% is 2 of the 15 largest shocks (one is Brazil
   1999), and 4.4% is the rate among all held market-months, not "elsewhere". Weak evidence; say so.

Items 1-5 touch the entry and are MUST corrections. Items 6-8 are in record files that are not edited; an erratum line
in the entry is enough (SHOULD).

### 4. Are the conventions defensible as fixed before results?

- 0.5 of the peer median: the same line Q14 used to define "pinned", registered in addendum 2 before Q14 was read.
  Defensible. Its known side effect: it also shrinks markets that are calm for real reasons (fx_cad pinned 0.74 of
  held months in 1975-89, eq_us_r2k 0.27, cm_gold 0.24 in 1990-2010; output.txt Q14). That is a cost of the rule,
  shown by the reported lines.
- 0.10: the reporting line registered for Q15 in addendum 2 before Q15 was read, and stricter than Carver's 0.13.
  Defensible as a convention once the source is cited correctly (mismatch 5).
- Duration weights 0.2 / 0.5 / 2.0: rounded duration ratios, not fitted. Rounding the 30-year ratio (about 2.0-2.3)
  down to 2.0 slightly favours the candidate on (ii); immaterial.
- min_group 3, 12 months, 6 months: conventions; no number was printed that could have chosen them.
- What was chosen from 2011-2026: the choice to write these three rules at all. W1 (66% binding against 20-26%) and
  W3 (Japan 2-year 0.48 against 0.16 in 1990-2010) are 2011-2026 findings. So the 2011-2026 side-by-side is in sample
  for the faults: it will show the candidate taking more of its target risk where the faults were found, and that is
  not evidence. The entry says "described only" and 7d says "never called tested on history"; that is honest. Two
  places are not yet honest enough: the site (7a shows the line "beside the frozen book" without saying its history
  is not a test) and the headline clause (see Q5). Fixed in M11 and M12.
- Label 7b "shadow: cost return on 1975-2010" is unclear English; proposed: "shadow: lowered the 1975-2010 Sharpe by
  more than the 0.10 margin" (SHOULD S9).

### 5. Rule-change count and the user's yes

- The count is 8 now, not 5 (Q3 mismatch 1). MUST.
- Does this entry raise it? The registration itself changes no registered rule, verdict, pass mark or locked data,
  and is written before any result of the candidate exists, so 7.14 item 6 (b) is met and the user's yes is not
  needed for the run. I agree with that reading. But by the precedent of D3 (the gap fill adopted for the live record
  "counted: its effect on history was seen", gm/CHANGES.md 181-182) and of A1 (counted although no live result
  existed), adding a live line whose rules were written in sight of results is a change made after a result. So: 8 at
  this entry, 9 if 7a or 7b applies.
- Editing gm/. Item 1 edits gm/ (engine gm-2.3.0). The freeze record FREEZE_2026-11-28.json pins the gm file hashes;
  tests/holdout_smoke.py line 311-313 checks `gm_code_hashes(gm) == items["gm_files"]` and the engine_ref.json hash,
  and is part of tests/run_tests.py (line 1082-1083), so ALL TESTS PASSED would fail. Every PC job pins
  engine_ref.json's gm_files_sha256. The strategy-record entry (2026-12-06) avoided gm/ for exactly this reason
  ("gm/ files are NOT edited ... so engine_ref.json, the freeze record's gm file hashes and every PC job stay valid"),
  and gm_site was put outside gm/ for the same reason. Changing what the freeze lock pins is close to "locked data"
  under 7.14 item 6 (b). Either build the rules outside gm/ (in-process, as tools/gm_live does), or write a separate
  entry for the gm/ edit with a referee and the user's yes. MUST (M2).
- Trial log. Item 8 adds book runs to gm/trials.csv. gm.trials.trial defaults to family "book", and holdout_smoke
  checks that the book/pod rows equal the frozen digest of 103 rows (diag_a2.trial_rows_digest counts families "book"
  and "pod"). The rows need another family label. MUST (M3).
- Freeze record 7.9 item 5: "No redesign from holdout data either way" and "After the holdout every new pod enters as
  Incubator and is promoted only on its live record." A shadow live line is consistent with that. Making the
  candidate the headline "with the user's yes" (7a) is not: it would promote a post-holdout version without a live
  record. MUST (M11).

### 6. The deciding measures

- (i) is nearly settled before the run. Brazil January 1999 (-9.89% of capital) is the incumbent's largest
  single-market loss in 1975-2010 by a wide margin (next: Australia October 1987 -4.53%, output.txt Q14). F1 cuts
  Brazil's position to about a third (vol/peer 0.17 floored to 0.5), and by the arithmetic of Q1 F2 very likely
  excludes it in that month (12-month mean v* below 8%). (i) fails only if some other market loses about 10% of
  capital, which would need a far larger position than any in the record. So (i) is an implementation check, not
  evidence. It is not empty (a mis-coded F1 would fail it), but it must be labelled as known in advance.
- (ii) is largely mechanical: F3 weights the notes that fill the limit at 0.2-0.5, and F1/F2 shrink the low-volatility,
  high-notional positions. It can still fail (the book scaler raises other positions; bd_us_30y counts double), so it
  is a check that F3 does what it is for. Same label. Its definition is missing: which months, which gross (each
  book's own weighted sum), strict or not.
- (iii) as written is ill posed. Cost in % of capital rises with the risk taken. F3 is meant to let the book take
  more of its 10% target in months the limit bound (20-26% of design months), so (iii) can fail because F3 works.
  The measure should be cost per unit of delivered risk: (mean monthly cost x 12) / (realised volatility of the
  monthly gross return x sqrt 12). This is also F2's own unit. This is the only RISK gate whose outcome is open.
- RETURN. The registered hygiene test is 7.7 H1-H4, coded as `gm.stats.noninferiority(inc, cha, inc2x, cha2x)`: pass
  = H1 and H3 (H3 = tail test 5: max fall not worse by more than 2 points and worst month not worse by more than 1
  point). The entry uses H1 only, which is "the registered non-inferiority margin" but not the registered test. H1
  alone is defensible here, because H3 in % points penalises a book that is meant to run closer to its target, but it
  must be said. "Whole-month blocks of 6" is a stationary bootstrap with mean block 6 (gm/stats.py 122-131), as 7.7
  says. Exact call the builder must make:
  `r = gm.stats.paired_sr_test(rb=incumbent_net, rc=candidate_net, n=10000, block=6, seed=gm.config.TEST_SEED)` on the
  earning months 1975-01..2010-12 of the sealed run (common months; n printed, 432 expected); holds if
  `r.get("identical")` or `r["lb95"] > gm.config.NI_MARGIN` (strictly; NI_MARGIN = -0.10); lb95 NaN = not computable.
  Then call `gm.stats.noninferiority(inc, cha, inc2x, cha2x)` for the printed H2 and H3, not gating.
- Circularity overall: every gate was written knowing the incumbent's 1975-2026 diagnostics. With (i) and (ii)
  nearly mechanical, the run in effect asks two open questions: does the package cost more per unit of risk (iii),
  and does it lower the design Sharpe by more than 0.10 (RETURN). That is a fair, small question, as long as the
  labels say so. Wording in M8.

### 7. Other points a referee would stop

- Inputs. "free inputs as cached" is not reproducible: the cache changes with each macro refresh, and the review's
  load printed "2 monthly moves of 60% or more kept in the panel" (output.txt cell 4). Name the store (macro-data
  commit) before the run and have the job print its file hashes. MUST (M7).
- Cloud vs PC. The cloud incumbent is the free-data form of A1_INCUMBENT; the PC record also holds the PC-only A1
  cells (corn and gold returns before 2001, WTI c2). Correlation with the record: 0.9891 in 1975-2010, 1.0000 after
  2011 (output.txt cell 4). The paired comparison is valid (same inputs for both books), but "old result printed
  beside the new" should also show the PC record's design figure. SHOULD.
- Costs in question. F2 reads cost_bp, the flat table. The R13 repair (gm_repairs_v2) found the published era table
  up to 6 times higher before 1992 and 2 times higher in 1993-2002. Under that table h would be up to 6 times larger
  in the early design years and F2 would exclude far more. The deciding run, at the flat table, tests little of F2 in
  1975-2010. Print the markets and months F2 would exclude under the era table (no gate). SHOULD.
- cap_groups / gross_weights: no conflict for this config (A1_INCUMBENT holds neither). If a later config combines F3
  with the strip weight (config.STRIP_GROSS_WEIGHT), the two dicts must be merged by name; say "written in full".
- Churn at the F2 line: a market near h = 0.10 can go in and out month by month, and each exit and entry is a costed
  round trip. Print entries and exits per era. SHOULD.
- Live record. If gm/ is edited (not recommended), the live GATE R of all twelve strategy lines must still pass with
  the keys off before the code is merged, because tools/gm_live/record.py runs gm at HEAD. SHOULD (covered by M2 if
  gm/ is left alone).
- Planning figure. Say that no planning Sharpe is set for the risk line; the book's 0.37 stays the book's. SHOULD.

---

## Corrections

Each gives the exact replacement wording for the gm/CHANGES.md entry. Placeholders in angle brackets are filled by
the session lead before the run.

1. **M1 (MUST) Running count.** Replace "Running count of rule changes made after a result (7.14 item 6d): 5,
   unchanged." with:
   "Running count of rule changes made after a result (7.14 item 6d): 8 at this entry (the count kept in the
   strategy-record entry, amendment A8, 2026-12-06; the '5' in the review's REGISTRATION.md and REVIEW.md is out of
   date). This registration changes no registered rule and does not raise it. If 7a or 7b applies, the live line is a
   change made in sight of results (as D3) and the count becomes 9."

2. **M2 (MUST) Where the code lives.** Replace item 1 with:
   "1. Code. gm/ is not edited: FREEZE_2026-11-28.json, tests/holdout_smoke.py and every PC job pin the gm file hashes
   and tools/bbgq/engine_ref.json. The rules are built in tools/gm_risk/risk.py (gm-3.0.0-risk, code 1.0.0) and enter
   the unchanged engine in-process at three points only: gm.vol.estimate wrapped to return v* (F1); each family's
   final score masked after it is built (F2); the existing config key gross_weights (F3). With the wrappers not
   installed every gm path is the frozen one. tests/gm_risk_smoke.py checks that, with the wrappers installed and the
   keys off, the 24 reproduction cells and every engine_ref number are unchanged, and that tests/run_tests.py still
   prints ALL TESTS PASSED. Editing gm/ instead would change what the freeze record pins: that needs its own entry, a
   referee and the user's yes before the code."

3. **M3 (MUST) Trial log.** Replace item 8 with:
   "8. Trial log: one row per book run of the deciding job (incumbent, candidate, F1, F2, F3 alone; design and
   2011-2026 runs) in gm/trials.csv with family 'risk', never 'book' or 'pod', so the frozen digest of 103 book/pod
   rows checked by tests/holdout_smoke.py stays valid."

4. **M4 (MUST) F1 definition.** Replace the first two sentences of item 2 after the config key with:
   "v_i(t) = the volatility frame the engine sizes with today: gm.vol.estimate(R, cfg, daily) for the config (hybrid:
   after its own 0.75 x 10-year floor and its m36 fill). v*_i(t) = max(v_i(t), ratio x m_g(t)), m_g(t) = median of
   v_j(t) over the markets j of i's group, i included, whose v_j(t) is present; applied when that count is at least
   min_group, else v*_i(t) = v_i(t). v*_i(t) is missing wherever v_i(t) is missing (no position, as today). Groups are
   written in the config as lists of names (every eq_ market; every fx_ market; every cm_ market except cm_aqr_ew;
   bd_us_2y, st_de_2y, st_ca_2y, st_au_2y, st_jp_2y; bd_us_5y, st_gb_5y; bd_us_10y, bd_us_30y, bd_de_10y, bd_gb_10y,
   bd_jp_10y, bd_ca_10y, bd_au_10y). v* replaces v in: the family positions (both position paths), the per-market cap,
   the alternative-commodity risk share (inactive) and F2; the run returns 'vol' = v* and 'vol_raw' = v. v is never
   changed inside gm.vol nor in any score (a graded Trend score keeps v). The block scalers and the book scaler keep
   their formulas; they read the realised returns of the new positions."

5. **M5 (MUST) F2 definition.** Replace item 3's text from "For market i" to "reads v* up to t only." with:
   "For each market i with a column in the book, at month-end t: h_i(t) = 2 x c_i x (n_i + 1) / vbar_i(t), with
   c_i = gm.book.cost_bp(i)[0] / 1e4, n_i = gm.book.cost_bp(i)[1] (emerging stocks n = 0; short borrow not counted),
   vbar_i(t) = mean of the present values of v*_i in rows t-11..t of the monthly grid; fewer than min_months present:
   no ceiling at t. F2 reads v* after F1 (with F1 off, v* = v) and does not change it. When h_i(t) > max (strictly), i
   is excluded at t: its final score is set missing in every family after the score is built (the Trend score, the
   economic-trend score or theme scores, the carry after the X1 seasonal adjustment, the value score), never in R or in
   a raw input. As the code does for any missing score, i then drops out of the class rank (a 'cs' class with fewer
   than 3 markets holds nothing at t; Carry's 'half' keeps only its sign half) and out of the class count n (the other
   markets' positions rise by n/(n-1) before the block scaler). Its final book position at t is 0, so the trade out
   and the trade back in are costed. A class with every market excluded holds nothing at t; its block return is
   missing that month. For reference, h > 0.10 means vbar below 1.0% a year for bonds, notes, US and emerging stocks;
   2.0% other developed stocks and developed currencies; 8.0% emerging currencies; 4.8% most commodities; 10.4% oil
   products; 15.6% natural gas. Point in time: reads v* up to t only."

6. **M6 (MUST) F3 names.** Replace the first sentence of item 4 with:
   "4. F3, the existing key 'gross_weights' (gm-2.1.0, E11), written in full in the config: 0.2 for bd_us_2y, st_de_2y,
   st_ca_2y, st_au_2y, st_jp_2y; 0.5 for bd_us_5y, st_gb_5y; 2.0 for bd_us_30y; 1.0 for every other column. The weighted
   sum is taken after the per-market cap, as today. Printed with it: the unweighted gross notional by era (mean and
   largest), since F3 lets face value pass 5 times capital."

7. **M7 (MUST) Seal and inputs.** Replace the first sentence of item 6 with:
   "6. The deciding run: one job, tools/gm_risk/run.py, in the cloud, on the free raw store at macro-data commit
   <commit> (named here before the run; the job prints the sha256 of every input file and stops if the store differs),
   every book at k = 1 (gm.execution.run_k1), costs x1. The deciding numbers come from the sealed design run
   (seal='design': nothing after 2010-12-31 is read and every holding ends at that close). The 2011-2026 lines come
   from a second run of the same books with seal=None. The incumbent is A1_INCUMBENT re-run in the same job on the same
   inputs (its free-data form, without the PC-only A1 cells); the PC record's 1975-2010 figure is printed beside it with
   the correlation of the two monthly series."

8. **M8 (MUST) Measures, ties, labels.** Replace items (i)-(iii) and RETURN with:
   "RISK, all three must hold. (i) and (ii) are implementation checks: they were expected to hold before the run,
   because the rules were written with Brazil January 1999 and the 5x limit in view, and they are not evidence.
   (i) Largest single-market loss: the minimum over earning months m in 1975-01..2010-12 and markets i of
   position_i(decided at m-1) x the k = 1 return of i in m, before costs, in fraction of capital. Holds if the
   candidate's minimum is strictly above (less negative than) the incumbent's; a tie does not hold. The five largest
   losses of each book are printed with market and month.
   (ii) Limit binding: share of earning months m in 1975-01..1989-12, and separately 1990-01..2010-12, whose position
   (decided at m-1) was cut by the 5x limit, i.e. the book's own weighted gross after the per-market cap was above 5.0
   (weights 1.0 for the incumbent, F1 alone and F2 alone; the F3 weights for the candidate and F3 alone); months
   counted where the net return exists. Holds if the candidate's share is strictly lower in both eras; if the
   incumbent's share is 0 in an era, (ii) is not applicable there and counts as held.
   (iii) Cost per unit of risk: (mean monthly cost charged against earning months 1975-01..2010-12 x 12) / (standard
   deviation of the monthly gross return over the same months x sqrt 12). Holds if the candidate's is not higher (a tie
   holds). Cost in % of capital a year is printed beside it.
   RETURN: r = gm.stats.paired_sr_test(rb = incumbent net, rc = candidate net, n = 10000, block = 6, seed =
   gm.config.TEST_SEED), common earning months 1975-01..2010-12 of the sealed run (n printed, 432 expected; stationary
   bootstrap, mean block 6 months, as 7.7 H1). Holds if r is 'identical' or r['lb95'] > gm.config.NI_MARGIN (-0.10),
   strictly. This is 7.7 H1 only; gm.stats.noninferiority(inc, cha, inc2x, cha2x) is called and its H2 (twice the
   costs) and H3 (tail test) are printed, not gating, because H3 in % points penalises a book meant to run nearer its
   10% target; H3 is also printed with both books rescaled to 10% realised volatility over 1975-2010."

9. **M9 (MUST) Gaps without a consequence.** Replace 7e with, and add 7f-7g:
   "e. Order: (1) code; (2) reproduction 24/24 with the keys off; (3) truncation test at the eight registered cut dates
   with the keys on; (4) independent check of the code (weakness_check/checks/CHECK_RISK_CODE.md) approved; (5) the
   deciding run; (6) independent check of the run (CHECK_RISK_RUN.md) before any consequence is applied.
   f. If a gate of steps 2-4 fails, or a SealBreach is raised: nothing is run or printed; the code is fixed and every
   gate is re-run; a fix that changes the written definition of F1-F3 or of a measure is a new entry under 7.14 item 6.
   If step 6 finds an error: the consequence waits; the error is fixed without changing any written definition and the
   run is repeated once, the first result printed beside the second and both logged; a second error, or a fix that
   needs a definition change, closes the entry as 'not run cleanly' and nothing changes. On a clean run, a RISK
   measure that cannot be computed counts as failed (7c); a RETURN that cannot be computed counts as not holding (7b if
   RISK holds). The decision rests on the incumbent and the candidate only; the report is not published until the F1,
   F2 and F3-alone lines exist.
   g. The 2011-2026 lines and the F1 / F2 / F3-alone lines change no consequence, whichever way they fall."

10. **M10 (MUST) Reasons true to the numbers.** In item 2 replace "Groups (fixed in the review's addendum 2 before any
    number):" with:
    "Groups (as named in the review's addendum 2 before any number, with two choices made after Q14 was read: the three
    spread columns sp_us_2s10s, sp_us_breakeven10 and sp_de_2s10s hold no position and are in no group; cm_aqr_ew, a
    basket, is in no group and is never floored, because a basket is calmer than a single commodity by
    diversification, not by pinning; Q14 had shown it below half the commodity median in 92% of its held months of
    1990-2010):"
    In item 3 replace the two sentences from "Reason: a position that costs" to "planned at 0.3 to 0.4)." with:
    "Reason: a convention, not a finding. Carver's speed limit: spend at most a third of a rule's expected pre-cost
    Sharpe on costs (about 0.13 at his assumed 0.4 per instrument); 0.10 is the reporting line registered for Q15 in the
    review's addendum 2 before Q15 was read. The review does not show that such positions lose money: by Q15's own
    measure (actual trading plus rolls, unfloored volatility) the markets above 0.10 netted +2.29% a year in 1990-2010
    and +0.16% in 2011-2026, and Japan's 2-year note (0.48) earned 0.20% and cost 0.20% a year in 2011-2026. F2's h
    counts one round trip a year and the floored v*, so no F2 value is known."

11. **M11 (MUST) Headline.** In 7a replace "The frozen book stays the headline and the book of record; making the
    candidate the headline needs the user's yes." with:
    "The frozen book stays the headline and the book of record. This entry cannot change that: under 7.9 item 5 a
    version made after the holdout is promoted only on its live record, so a switch needs either a registered live
    checkpoint (as 7.10 item 4: at least 120 live months) and then the user's yes, or a new numbered sub-section of
    TESTING_PROTOCOL section 7 with a referee and the user's yes, counted as a rule change."

12. **M12 (MUST) The live line and its history on the site.** Add to the end of 7a:
    "The live line's continuity reference (GATE R of the strategy-record entry, item 3, same thresholds) is the
    candidate's monthly net series 2011-01..2026-09 from the deciding job's seal=None run, saved with the run record
    (path and sha256 printed) before the first live run; until a live run passes GATE R against it, its rows are 'held,
    not verified'. No planning Sharpe is set for it. On the site its months before its first live month appear only
    under the line: 'Rules written in December 2026 after seeing 1975-2026; these months are not a test.'"

13. **S1 (SHOULD) Era costs.** Add to the reported lines of item 6: "the markets and months F2 would exclude under the
    R13 era cost table (gm_repairs_v2: x6 to 1992, x2 1993-2002), no gate."

14. **S2 (SHOULD) F2 churn.** Add to the reported lines: "per era, the number of F2 exits and re-entries and their
    cost; per era, the market-months floored by F1 and excluded by F2."

15. **S3 (SHOULD) Erratum for the review files.** Add one line under the entry: "Erratum to REVIEW.md (record not
    edited): the count is 8, not 5; W1 '11.1% before the limit' is 11.0 after the per-market cap (11.1 is before both
    caps), and no return or Sharpe before the limit was computed; section 1 risk shares run 17-34%, not 21-34%; W2's
    '13% against 4%' is 2 of 15 shocks against all held market-months; W3's title overstates Q15 (see item 3's reason)."

16. **S4 (SHOULD) If gm/ is edited after all.** "Before the gm/ change is merged, record.py's GATE R passes for all
    twelve strategy lines with the keys off."

17. **S5 (SHOULD) Label 7b.** Replace '"shadow: cost return on 1975-2010"' with '"shadow: lowered the 1975-2010 Sharpe
    by more than the 0.10 margin"'.

Token usage: not available to this agent.

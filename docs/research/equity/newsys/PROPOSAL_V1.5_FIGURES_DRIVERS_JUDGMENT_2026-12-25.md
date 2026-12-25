# Proposal for registration v1.5 (lead, 2026-12-25)

Closes OPEN-F (figure composites) and OPEN-S (sector drivers of the hard-technology desk), fixes the judgment rules
of sections 4 and 9 in detail, and registers one descriptive test of the judge on the months after the models'
cut-off (T008). Written before any live month of any desk and before any run of the judge from a workflow. For an
independent referee. Nothing here touches purchases, weights, the combiner or the portfolio rule.

## 0. What the lead has seen, so the referee can look for hindsight
- Judgment pilot of 23 December (the 40 largest desk companies, 30 June to 30 November 2026, PILOT_RESULT): rank
  correlation with the stock's return of plain earnings yield +0.57, of the 12-month price change -0.67, of the
  judges' four scores +0.30 to +0.47 (about zero once the price change is taken out); business chances +0.33 to
  +0.51, the figures-only runs about as good; the judges' return chances wrong-way.
- Forward purchase study (pooled; technology the weakest sector). Replay of the live screens over eight quarter-ends.
  Reference book on WRDS 2010 to 2025 (value, quality, momentum spreads of the whole market).
- No return of the desk's companies has been computed under any definition proposed below. No sector-driver figure
  of any company has been looked at: the cover check prints counts only.

## 1. Cover check (counts only; tools/equity/desk_cover/cover.py, runs 51724337213 and 51725796803, branch desk-cover)
| | scan 2026-06-30 | scan 2026-11-30 |
|---|---|---|
| Desk companies | 175 | 164 |
| Value forms ey, fcfy, ep, bp: all four | 175 | 163 |
| Quality forms: roc / s01 / s02 / b01 / c04q (fcfm, opm: all) | 147 / 145 / 138 / 137 / 169 | 143 / 140 / 135 / 145 / 159 |
| Quality: at least 4 of 7 forms | 168 | 159 |
| p03 (price against its 12-month high) | 175 | 164 |
| Fresh quarterly sales growth on a year earlier | 173 | 162 |
| Inventory at the newest quarter-end and a year earlier, from the SEC's company-facts file | 163 | 158 |
| Orders still to deliver (RPO) at both dates / else deferred revenue at both dates | 62 / 67 | 59 / 63 |
| Annual report within 460 days / a quarterly report after it | 175 / 159 | 164 / 145 |
| Business section of 800 words or more found by the pilot's reader | 146 | 140 |
| Words of report text in a pack (pilot's limits) | 4,005 for three quarters of the packs | the same |
| Return periods on file in the 12 months before (two a month): companies with all 24 | 170 | 161 |

Found by reading the code (qs/extract.py, facts_subset), not from a number: the Triage facts store keeps inventory,
receivables, deferred revenue and research spending from ANNUAL reports only, and RPO not at all. Quarterly sector
drivers therefore need the SEC's own company-facts file of each desk company (one fetch per company and scan).

## 2. OPEN-F: the three figure composites
Forms: only those screens/ver.py has at engine ver-live-1.1.0 (account_measures, value_of), computed for the desk's
companies at the scan as the live screens compute them. No form is written.
- F1 value: ey, fcfy, ep, bp. High is good for each.
- F2 quality: roc, fcfm, opm (high is good); s01 loss years, s02 margin swings, b01 debt load, c04q share count
  against three years ago (low is good).
- F3 momentum: p03, the price against its 12-month high (high is good). It is the only momentum form the engine has;
  the 12-month price change is in the panel but is not a form of the engine, and section 4 allows no new form.
- A form's x: ranked among the desk's companies that have a value at the scan, ties at the mean rank,
  r = (mean rank - 1) / (n - 1), x = 2r - 1, sign turned where low is good.
- A composite's value for a company: the mean of its forms' x, when the company has at least half of the composite's
  forms (2 of 4; 4 of 7; 1 of 1); otherwise no value. The composite is then a level signal of section 6.
- Status: F1, F2, F3 'weighted', each with its opposite recorded. Recorded at weight zero: F4 growth (gr3, sg, g02,
  dopm; high), F5 size, and the live screens' match scores (already so in section 4). The forms dropped from the
  three composites are the growth forms, capital spending against sales and size, because they are none of value,
  quality or momentum.
Why this assignment: every existing form goes to the idea it plainly belongs to, all at equal weight; none is chosen
or left out for a result.

## 3. OPEN-S: sector-driver signals of the hard-technology desk
The plan of 23 December named two before any desk figure existed: "stock-building against sales, order trends".
Those two are weighted; three more are recorded at zero.
Source and timing: the SEC's company-facts file of each desk company, fetched at the run; only entries filed before
the scan day count (the same cut as the screens' accounts). q is the company's newest quarter-end on file that is
no more than 200 days before the scan; "a year earlier" is a balance-sheet date within 10 days of 365 days before
q. Quarter sales are three-month figures (a cumulative figure minus the one a quarter earlier where needed).
- S1 stocks of goods against sales (weighted): (inventory at q / sales of the quarter ending at q) divided by the
  same a year earlier. All four numbers must be above zero. LOW is good (stocks falling against sales); the
  opposite is recorded. Tags, first with a value: InventoryNet, InventoryGross (us-gaap), Inventories,
  CurrentInventories (ifrs-full).
- S2 order book against sales (weighted): B = RevenueRemainingPerformanceObligation when the company has it at q and
  a year earlier; otherwise deferred revenue at both dates (ContractWithCustomerLiability, else
  ContractWithCustomerLiabilityCurrent plus ContractWithCustomerLiabilityNoncurrent, else DeferredRevenue, else
  DeferredRevenueCurrent plus DeferredRevenueNoncurrent; the same form at both dates). S2 = (B at q / sales of the
  quarter ending at q) divided by the same a year earlier. HIGH is good; the opposite is recorded.
- Recorded at zero: S3 gross margin of the quarter ending at q minus that of the same quarter a year earlier (high);
  S4 capital spending of the last four quarters against sales of the same quarters, divided by the same a year
  earlier (low); S5 receivables against sales, as S1 (low).
- A company without the lines has no value (x = 0 by section 6). At the two scans counted, S1 can be formed for 161
  and 157 companies, S2 for about 129 and 122.
- History (section 10): none is used now. A walk-forward study of S1 and S2 on WRDS may be registered later.

## 4. Judgment: the pack (script)
One pack per desk company and scan, built by script from the SEC's files. Only filings and facts filed before the
scan day are used. A pack holds no price, no market value, no return and no rank against other companies: nothing
in it changes unless the company files something. (The pilot's packs had a line of price-based ranks; the judges'
scores leaned on past price moves. It is dropped.)
- Header: the company's name as the SEC had it on the scan day (the SEC's list of earlier names with their dates),
  its ticker in the panel at the scan, its industry group.
- Figures as filed: four fiscal years (sales, growth, operating margin); the last six quarters (sales, growth on a
  year earlier, operating margin); one line of gross margin, return on capital, three-year sales growth, share
  count change, net debt to cash earnings, free cash flow margin. All from the accounts.
- Report excerpts: from the newest 10-K filed in the 460 days before the scan day: the opening of the business
  section (1,300 words), a competition excerpt (500), the opening of the risk factors (300) and of management's
  discussion (1,000); from the newest 10-Q filed after that 10-K: the opening of management's discussion (900).
- No pack: no such 10-K, no accounts, or no business section of 800 words. The company then has no judge output.
- Business chances are asked only when the table's newest quarter ends on or after the period end of every report
  excerpted and that quarter has a growth figure. Otherwise the pack says "Business chances: not asked" (a report
  newer than the table would give the answer away).
- Three packs per company: full (judge, second judge), figures (header and figures; the figures-only shadow) and
  name (header only; the name-only shadow). A pack's identity is the sha256 of its text.

## 5. Judgment: seats, runs, validity (script; the models have no tools)
- Seats and models: judge claude-opus-5-5; second judge claude-sonnet-5-5; shadow figures-only and shadow name-only
  claude-sonnet-5-5. One call per company and seat: the brief, then the pack. The same brief for judge, second
  judge, figures-only shadow and decoys (desks/briefs/judge_v1.md); one for the name-only shadow (name_v1.md); one
  system text (system_v1.txt). Effort medium for every seat. The command line tool's version is pinned.
- Runs are made by the Claude command line tool with an empty tool list, no servers, a new empty folder and home,
  as the forecasts of the macro monitor do (macro/forecasts/ai.py).
- A run is valid when: its start record lists no tools and no servers; there is exactly one assistant turn and no
  tool use; no error; the main model is the pinned one; the reply is exactly one JSON object with the keys of the
  brief; the four scores are whole numbers 1 to 5; each chance is a number from 0.02 to 0.98 (or null for the two
  business chances where the pack does not ask them). An invalid run is made again at most twice.
- Quotes (judge and second judge): a score counts only if its quote is found word for word in the report excerpts of
  the pack (runs of white space count as one space; nothing else is changed), is one stretch of at most 30 words
  and at least 4. Otherwise that score is void. Chances need no quote.
- Second judge: the packs newly judged at a run whose sha256 of "second|" + scan + "|" + SEC number, read as a
  number, is divisible by 5.
- Carrying: a seat's output for a company is used again at later scans while the seat's pack for that company has
  the same sha256 and the model, brief and system text are unchanged; a name-only output for at most 12 scans. A
  company whose current pack has no valid output yet keeps its newest valid output of that seat from an earlier
  pack, if that output was made no more than 6 scans back.
- Sealing: every output used at a scan is in the ledger before the next scan day, with pack hash, brief hash, model
  and the tool's version.

## 6. Judgment: the signals
- J1 to J4: the judge's dominance, pricing, management and cycle scores. J5, J6: its p_accel and p_margin.
  J7 name-only prior: the name-only shadow's p_beat. All level signals, high is good, opposites recorded, ties at
  the mean rank.
- Recorded at zero: the judge's p_beat; every output of the second judge; every output of the two shadows.
- A J signal can be computed at a scan when its seat has a usable output (5) for at least 80% of the desk's companies
  that have a pack (J7: of the desk's companies). Until then section 5 of the registration applies: the weight
  passes to the family's other signals that can be computed, and a family with none passes it to figures.
- Outcomes, by script. p_accel and p_margin of a pack are scored when the quarter after the pack's newest quarter is
  on file: growth on a year earlier higher than the newest quarter's growth; operating margin higher than a year
  earlier. Not on file seven scans later: unresolved, counted. p_beat: the stock's return over the six months after
  the scan at which the output was made, against the median of that scan's desk companies with a return for all six.
- Drift watch: at each run the rank correlation of the four-score total between judge and second judge on their
  shared packs is printed; below 0.6 it is flagged in the status. A flag changes nothing by itself.

## 7. Decoys (makes section 9's sentence exact)
A decoy is one extra judge call: the true company's header, another desk company's figures (the donor's), and no
report excerpts. Its output is never a signal. In every judge run: 5% of the packs judged, at least 4; true company
and donor drawn by a fixed order (sha256 of "decoy|" + scan + "|" + SEC number), both with a full pack and a
usable judge output after the run. Reading, once 20 decoys have been judged: over the decoys, the rank correlation
of the decoy's four-score total with the judge's total for the true company's own pack, and with its total for the
donor's own pack; the judge is flagged when the first is more than 0.2 above the second.
Why no text in a decoy: with the true company's text beside the donor's figures a careful judge would follow the
text, and the reading could not tell that from following the name.

## 8. Memory check and the clean-window test (T008; descriptive)
- Stand: the scan of 2026-06-30, the desk of that scan (175 companies), packs as known then. Seats as in 5, plus a
  name-only run by the judge's model (the memory probe of section 9 for that model).
- Memory check per model: rank correlation of its name-only p_beat with the companies' return from the stand to
  2026-11-30, with a 90% interval (2,000 resamples). The model's forecasts on this window count only if the interval
  includes zero and lies inside -0.30 to +0.30 and at least 150 companies are covered.
- Reported, with 90% intervals: valid runs and quotes found; judge against second judge and against the figures-only
  shadow; p_accel and p_margin against what happened in the next quarter (rank correlation, Brier score against a
  constant), judge minus figures-only shadow; the J family score, and each shadow judge's score, against the
  stocks' excess over their size-matched line (17.2) from the stand to 2026-11-30, and the excess of the three
  plain books (17.4); decoys; tokens and minutes. The 40 companies of the pilot and the other 135 are shown apart.
- It gives no label and changes nothing: judgment starts at 10 whatever it shows. Only aggregates leave the runner.
- Said plainly: the window is the one the briefs grew up on (40 of its companies), it is one half-year in which the
  sector fell, and it is the only past the models cannot know.

## 9. Technical rehearsal and freezing the briefs
Before the first scored run a rehearsal on at most 12 packs checks only that replies are valid and quotes are found.
No outcome is read. The briefs' wording may be corrected for faults of form found there; each correction is logged.
The three texts are then frozen by sha256 in the registry and in CHANGES.md before T008 runs. After that a changed
brief is a new seat (section 9).

## 10. Cost guard
At most 3 calls at a time and 400 calls per workflow run; a run that stops goes on at the next start (outputs are
kept per pack). Estimate: T008 about 2.0 million tokens (1.4 million of them the judge's); the first live round
about 1.7 million; later rounds about 0.5 million a month (a third of the packs change), against the plan's 0.6.

## 11. Questions for the referee
1. Is any choice above bent by a result the lead has seen (section 0)? In particular: the forms of the three
   composites; momentum on p03 alone; the two weighted sector drivers; no price-based line in the pack.
2. Do sections 2 to 7 change anything already registered, or only fill what sections 4, 9 and 13 left open? Does
   any of it count under section 12?
3. Is the decoy of section 7 a fair reading of section 9, and is its flag safe against a careful judge?
4. Carrying outputs for an unchanged pack while section 9 says "monthly" for the shadows: acceptable?
5. The 80% rule of section 6 and the next-quarter form of the business chances: sound?
6. Is T008 worth its cost as designed, and can it mislead?
7. Anything in the pack or the briefs that leaks the answer or the date.

# Forward purchase study: as built (eq_wf 1.0.3, 2026-12-24, before any report run)

Module `tools/equity/wrds/eq_wf.py` (VERSION eq_wf-1.0.3), smoke test `tests/eq_wf_smoke.py` (in tests/run_tests.py),
jobs `tools/wrdsq/jobs/eq_wf_pull_v1.json` (pull, budget 6,000 s, re-run until "ALL PULLS COMPLETE") and
`eq_wf_v1.json` (report; refuses while any data set is missing). Spec: FORWARD_PURCHASE_STUDY_SPEC_v1.md (A21, T007).
Built by a builder agent on invented data only. 1.0.0 was checked independently on a copy with three planted
defects (CHECK_EQ_WF_2026-12-24.md: 3 of 3 found, APPROVED WITH CORRECTIONS); 1.0.1 to 1.0.3 apply the corrections
below. 1.0.3 is the version in the seal's exempt list (entry `forward_purchase_study`, code
6f974c7907300b5130688355925fc4f7f805cd0e79fa231d30c2bcf11750ec8a; the checker's confirmation: pull and report
approved). Open from that confirmation (X2, not blocking): half lines and nested lines, spec section 13.

## Changed after the final pass (1.0.3; the pull side is text-identical to 1.0.2)
- X1 (spec section 7) in "S-OWN (50%) BY HOME SECTOR": the too-few rule could be undone by subtracting the printed
  sectors from the S-own line. Now a hidden set H is built (hidden_sectors()): it starts with the sectors that are too
  few (fewer than 30 purchases or 10 pickers) and have at least one purchase; while H pooled is itself too few, the
  printed sector with the fewest purchases (ties by sector name) joins H; it stops when the pool clears both bars or
  no printed sector is left. Every sector in H, and every sector with no purchase, prints "too few" on both its event
  and its calendar line with no counts; one line under the block gives only the number of sector lines shown as too
  few. On the invented market (one sector of one purchase) the one printed sector is hidden too.
- Hand cases for three more mutants (S-own on the 70% flag, section 8 reading the 70% line, the record from the
  6-month outcome) and for X1 (including "hide only the natural too-few sectors"); 39 of 39 mutants caught.
- seal_check Z5 (true for every exempt module): for an exempt module and each module it pins, refused when more than
  one lib folder holds <name>.py, a lib folder holds a directory <name> (with or without __init__.py), or a compiled
  <name>.pyc / .pyd / .so / <name>.*.so / <name>.*.pyd. Every existing job keeps its PASS / REFUSED line.

## Changed after the re-read (1.0.2)
- seal_check (Z1-Z3): "imports_exempt" is now a dict {module: {"code_sha256", "input_sha256"}}; a list or a string is
  refused. For an imported M: M needs its own entry without imports_exempt (no chains are allowed); M's code hash must
  equal its own entry and the pin; M's frozen input block must pass the same block check as for M's own jobs and equal
  the pinned input hash. The importer's own code hash limits which functions of M it calls (no function list kept).
  Every existing eq_ job keeps the same PASS / REFUSED lines.
- Tests: hand cases for the eight mutants of the re-read (S-own without the home-sector condition, thirds on raw r,
  exit bar 3%, roster line reading the control group, G with specialists, beat at 0.4, the h query giving shares to
  raw rows, the m query without the $1 floor) and for each seal refusal; 35 of 35 mutants caught; 1,792 checks.
- Spec amendment 2 (section 12): after the calendar portfolios, "S-OWN (50%) BY HOME SECTOR (described only)": per
  GICS sector (eq_rev.SECTOR_NAMES) one event line and one calendar line, too-few rule and MIN_POS as everywhere
  (sector_lines()).
- S1 residue: PLUMBING prints the exact passes that used the count margin (n_lo 151-200) and the filer-quarters just
  outside it (n_lo 201-250).
- roster_ids() is now its own function (the roster line's filer numbers; tested to exclude the control group).

## Changed after the check (1.0.1)
- S1: loose count limit n_lo <= 200 (NLO_MAX). n_lo counts holdings in the 2,900 largest lines whether or not they
  have a GICS sector, while the exact test counts only lines with a sector; a filer with 150 sector lines and some
  lines without a sector would fail a limit of 150. 200 leaves a margin of 50 such lines. The line "exact passes
  outside the loose test (should be 0)" is gone (it could not show a miss); PLUMBING now prints the loose passes
  inside the margins (n_lo 151-200; v_hi from $95m to under $100m) and the exact passes near the boundaries (more
  than 140 stocks; book under $110m), so the size of the grey zone is seen.
- S2: tests. Every registered constant and boundary is pinned by a hand case; 27 copies of eq_wf with a planted fault
  (timing of the following and of the exits, the 12-month window, >= 20 positions, the line ranges, 50% / 70%, 1%,
  the event halves, fdate = rdate in both queries, the loose superset, the interval by quarter, the too-few bars,
  T_BAR, the 60 months, and the four earlier look-ahead mutants) all fail the smoke test.
- S3: pull() keeps only the wf_m sets in memory; the existence of every other set is tested by loading it and
  dropping it at once (the runner's load is the only existence test, as in eq_rev).
- Spec amendment 1 (section 11): a candidate signal has a reading only if its calendar line keeps at least 60 months
  (MIN_MONTHS; the report says so when it does not); "both halves" = halves of the kept calendar months (as built);
  if both candidates show an edge the report says it is one finding, not two; the two new limits are in LIMITS.
- N2: error text masks every digit run and CUSIP-like token. N3: a "too few" line prints no counts. N4: see "Too few"
  below. N5: PLUMBING prints how many purchases and exits have no own return in at least one of their 12 months.
  N7: report() catches any error, prints only "REPORT FAILED: <cleaned text>" and raises RuntimeError("REPORT
  FAILED") so the job ends as failed without data in the message.
- The three MUST findings of the check (M1-M3) were planted in the checker's copy and are not in this code; the new
  hand cases catch each of them.

## Needs the lead's ruling
1. **Seal rule vs "import eq_rev".** The brief requires eq_wf to import eq_rev and call its functions. seal_check
   refuses any lib import in a seal-exempt module: with a trial entry for eq_wf (made in a scratch copy only) both jobs
   are REFUSED with exactly one reason, "exempt module imports eq_rev (not allowed)". Without an entry they are checked
   as ordinary eq_ jobs and refused (direct reads, open, os). Options: (a) a registered change to seal_check allowing an
   exempt module to import another exempt module whose own code hash matches its entry (eq_rev 1.1.0 is pinned), or
   (b) copy the eq_rev parts into eq_wf with a smoke check that each copy equals its source (eq_rev's own precedent),
   which the brief forbids. Nothing was changed. The runner's lib folder must also hold eq_rev.py 1.1.0 (it ran there).
2. **Class pool g (5.3).** "all purchases of all pickers of m's class (specialist or not, as of q)" is built as: the
   purchases whose manager-quarter at the purchase quarter p had the class that m has at q. The other reading (classify
   every purchasing picker by its class at q) is not built.
3. **Record source (5.3).** m's earlier NEW1 purchases are those made while m was in the picker set (NEW1 is defined on
   the book of a picker manager-quarter, sections 3 and 5.1).
4. **Exits (4, 5.6).** The book at the quarter-end before q is m's stock-set book there; it need not pass the section-3
   test (the spec does not ask it to). m must be a picker at q.
5. **"Stocks of the eq_rev stock set" (3).** Read as eq_rev's quarter-end rows: in the 3,000 largest US-incorporated
   common lines, price >= $1, GICS sector known (eq_rev measure_panel's set). A holding outside it is not in the book.

## Lead's rulings (2026-12-24)
- 1 (seal): tools/equity/seal_check.py amended (form of 1.0.2: a dict pinning eq_rev's code and input hashes, see
  "Changed after the re-read").
- 2: the class pool is made of purchases whose buyer was of that class when it bought, compared with m's class at q.
- 3: the record counts NEW1 purchases made while m was a picker.
- 4: an exit's earlier book need not pass the section-3 test.
- 5: the stock set is eq_rev's quarter-end rows.

## Departures from the spec or from eq_rev (with the reason)
- **Manager = one 13F filer number.** eq_rev summed the numbers of one investor; here nothing names an investor. The
  roster line (5.5) takes the manager-quarters of any roster filer number (eq_rev.INVESTORS, group roster) that are
  in the picker set. eq_rev's S2 rule (a number starting beside another) cannot arise.
- **eq_rev.books() is not called.** It is keyed to the frozen investor list, loops per investor (too slow for all
  filers) and weighs all CRSP common lines, while spec section 3 defines the book as the stock-set holdings. NEW1 is
  rebuilt with eq_rev's S1 reading: "filed" = any 13F row of the quarter; "held the quarter before" = any 13F row whose
  CUSIP CRSP has given that line, with or without a price or date match; the book uses date-valid CUSIP matches (first
  line by number, as eq_rev). Quarter-end price = ref_msf `prc` (abs(mthprc)), the field eq_rev's rev_fac holds.
- **Two-stage pull with a loose server test.** s34 is filtered and aggregated on the server, one quarter-end per query.
  Stage 1 (wf_m) counts every filer's holdings in the 3,300 largest US-incorporated common lines with price >= $1
  (n_hi, value v_hi) and in the 2,900 largest (n_lo). Loose pass = n_hi >= 5, n_lo <= 200, v_hi >= $95m. With the same
  CRSP lines as ref_msf this is a superset of the exact test (exact set lies between the two rankings; n_lo may count
  lines without a sector, hence the margin of 50); the margins cover small differences in the line population. Stage 2 (wf_h) pulls the holdings of the filers that pass loosely at
  q - 1, q or q + 1, so every exact pass, the quarter before every picker quarter and every earlier passing quarter is
  present. The guarantee rests on the margins; PLUMBING prints the grey zones (see "Changed after the check").
- **Horizons 3, 6 and 24 months** are not in eq_rev's OUTC. eq_rev.add_outcomes is called unchanged with a temporary
  OUTC (windows (2, h) for purchases, (5, h) for exits), restored afterwards. The 12-month window equals OUTC["12f"].
- **Exits are measured from the quarter-end before q** (matched group and windows of the row where the stock was in
  the book; at q it may have left the stock set), starting 5 months later = the same calendar months as a purchase at q.
- **Calendar months.** Each month's excess = the stock's month return minus the mean of the other stocks of its
  matched group, both by eq_rev.window_returns over that one month (own return, else the sector fill), as eq_rev
  computes 'while held'. Positions = months 3..14 after the purchase quarter-end. "Halves of the months" = the earlier
  ceil(n/2) kept months against the rest. Differences = month by month over the months both legs keep.
- **Event tables.** "Purchases" = events in the line's quarter range; statistics on those with a 12-month excess.
  Beat = place inside the matched group above 0.5 (eq_rev). The best-tenth share is printed "-" when the summed excess
  is not positive (undefined). Halves of purchase quarters: to 2018-12, from 2019-03.
- **Too few** applies to every event-table line (each half line too) and to a calendar line AS A WHOLE (its two halves
  are not tested apart); a difference needs both legs above the bar; a candidate signal printed "too few", or with
  fewer than 60 kept months, counts as "edge not shown". A too-few line prints "too few" only.
- **Thirds** = ceil(rank / n x 3) among the pickers with a record at q (n = 5 gives 1 / 2 / 2).
- **Home sector ties** go to the lower GICS sector code.

## Data sets
Pulled (new, all `wf_*`):
- `wf_m_YYYYMM`, 61 quarter-ends 2009-12..2024-12: mgrno, nall, n_hi, n_lo, v_hi. Every 13F filer: about 5,000-8,000
  rows each (about 0.4M rows in all).
- `wf_h_YYYYMM`, 60 quarter-ends 2009-12..2024-09: mgrno, permno, sh (sh empty for a CUSIP-to-line match outside its
  name dates). Estimate 2,000-3,000 filers x 100-200 lines: 0.2-0.6M rows each, 15-35M rows in all.
Reused (stored by eq_ref, read by eq_rev; not pulled again): ref_msf, ref_link, ref_gics, ref_ff, ref_dv_2008..2025.
Not used: ref_fq, ref_ibes, ref_names, rc_*, rev_* (no measure of a purchased company enters this study).

## Limit on publication
All = S-own + S-other + G and the thirds are whole registered lines; if one of them ever printed too few, its figures
would follow from the others, so in that case none of those sibling lines may be published.

## Run time and memory on WRDS (estimates)
Pull: each query reads one quarter-end of s34 with a CRSP join, like eq_rec's per-quarter query (60 of those took about
2 h): about 2 h for wf_m and 2 h for wf_h, so two or three runs of the pull job at 6,000 s. Report: loading 15-35M
holding rows (int32 / float64, about 0.5-1 GB) plus merges: peak 3-5 GB; 10-30 minutes.

## Which report block answers which line of spec section 6
| Spec section 6 line | Report block |
|---|---|
| Event table: purchases, pickers, quarters; mean, median; share that beat; mean at 3/6/12/24/36 with n; quarter-weighted mean; best-tenth share; 90% interval (2,000 resamples of purchase quarters, eq_rev boot_q) | EVENT TABLES, one line per group of section 5 |
| The same for the two halves | EVENT TABLES, the "to 201812" / "from 201903" lines under each group |
| Calendar portfolio: mean x 12, Newey-West t (6 lags, eq_rev nw_se), months, mean positions, months left out | CALENDAR PORTFOLIOS, one line per group |
| The same for the two halves of the months | CALENDAR PORTFOLIOS, "half 1 / half 2" on each line |
| Differences: S-own minus G; R-top minus R-bottom; purchases minus exits for All, S-own, R-top | DIFFERENCES, first five lines |
| Tacit fitting: roster minus R-top, roster minus All | DIFFERENCES, the two "tacit fitting" lines |
| Section 8 reading | SECTION 8 READING (case A or B in words, with the weights) |
| Section 7 (counts only, too few) | every block; PLUMBING prints counts of filer-quarters, passes, pickers by year, purchases and exits |

## Tests (tests/eq_wf_smoke.py, 1,847 checks, about 2 minutes)
Picker test (5 / 150 stocks, $100m, prior quarter filed, 8 earlier passing quarter-ends not consecutive, a filing
without stock-set holdings counts as filed); NEW1 and exits (raw rows without a price count as held); home sector from
earlier quarters only; record boundary p + 14 <= q on both sides and a future winner not ranked early; shrink; thirds;
calendar portfolio by hand with a month left out; monthly excess against a direct computation; too-few rule;
section-8 rule (one, both, neither, t >= 2 with one half negative); pull (server-side queries, resumable, reuse, error
text with numbers masked); report end to end on an invented market (planted specialist edge -> case A; no filer number,
CRSP line or investor name printed); states up to 2018-06 unchanged when every input ends there. Mutation check: the
hand cases fail on four copies of eq_wf with planted look-ahead (home sector reads q; record lag 11 months; q counted
among the earlier quarters; held-before read at q). 1.0.1 adds: timing of purchases and exits (months q+3..q+14,
windows against a direct product), 20 / 19 positions, line ranges, 50% / 70% and 1% inclusive, $100m inclusive,
both SQL texts read the first filed version, the loose superset on constants and invented filers, the interval by
purchase quarter on data with a quarter effect, too-few lines without counts, MIN_MONTHS, the cleaned report
failure, a resumed pull holding no stored set but the wf_m ones; 27 of 27 mutants caught.

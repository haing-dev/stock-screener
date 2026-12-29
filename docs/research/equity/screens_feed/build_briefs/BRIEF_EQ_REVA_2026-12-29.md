# Builder's brief: the purchase profile of the ADDED investors (WRDS), A22 item 4

You are the BUILDER (Opus). Registered text: `docs/research/equity/V04_REGISTRATION.md`, addendum A22 (items 3, 4),
with A19 / A20 and `docs/research/equity/purchases/PURCHASE_STUDY_SPEC_v1.md` for what the purchase study is. Read
those. Read CLAUDE.md only for: "## WRDS", and the equity statuses of 2026-12-15, 2026-12-22 and 2026-12-24 (first
one), which say how the WRDS jobs, the seal and the PC runner work. The rest is other work.

Your clone: `/tmp/reva_build/repo`, branch `agents/eq-reva-1.0.0`. Work only there. Commit after every step (author
`Claude <noreply@anthropic.com>`, message starts with `[skip actions]`) and push the branch after each commit.

## What to build

For the investors newly admitted by record rule v4, the verified-criteria method (A20) needs the SAME purchase
profile the study printed for the roster: table T2 (the place of each measure at the quarter-end before the
purchase, against sector peers and against same-size sector peers, whole period and from 2018) and the industry
table. Nothing else. A22 item 4: no outcome table, no return of their purchases, never pooled with the roster or the
control group, no figure of A19 recomputed or changed.

### Form: a NEW module that imports `eq_rev` 1.1.0 UNCHANGED

`tools/equity/wrds/eq_rev.py` must stay byte for byte as it is: the forward study's seal entry pins its sha256
(`tools/equity/seal_exempt.json`, entry `forward_purchase_study`, key `imports_exempt`), and tests pin it. So the
registered "eq_rev 1.2.0 = 1.1.0 plus a third group" is BUILT as `tools/equity/wrds/eq_reva.py`
(`VERSION = "eq_reva-1.0.0"`), a seal-exempt module that imports `eq_rev` the way `tools/equity/wrds/eq_wf.py` does
(read how eq_wf does it and how `tools/equity/seal_check.py` treats `imports_exempt`), and reuses eq_rev's own
functions for the 13F books, the purchase sets (NEW1 / NEW / CONV, the profile-set rule), the measure panel, the
profile table and the industry block. No second implementation of any of them. If a function of eq_rev reads the
module-level investor list or a fixed data-set name, feed it the added group from outside (a wrapper), and prove
with a test that for a ROSTER investor your path reproduces eq_rev's own T2 lines exactly on the invented data.

### The added group (frozen input of the new module)

| Investor | Firm | 13F manager numbers (tfn.s34 mgrno) | Note |
|---|---|---|---|
| David Einhorn | Greenlight | 42315 | |
| Chris Bloomstran | Semper Augustus | 11757 | |
| Joel Greenblatt | Gotham | 12775 | a book of about 900 names; the profile-set rule decides the set |
| Chris Davis | Davis Selected Advisers | 78320 | reserve; firm-wide filer |
| Guy Spier | Aquamarine | 9118, 14885 | reserve; two filers summed |
| Christopher Begg | East Coast Asset Management | 13616 | reserve |
| Thomas Russo | Gardner Russo & Gardner | 39925 | reserve |
| Gavin Baker | Atreides | 28301 | reserve; files from 2020 |

Check every number against `docs/research/equity/inventory/frozen_investors.csv` (columns mgrnos / known_mgrnos) and
`docs/research/equity/eq_conv_v2_report.txt`; where they differ, take frozen_investors.csv and say so.

### Entry points

- `pull(sql, save, load, out, budget=...)`: pulls ONE new stored set, `reva_s34`, with eq_rev's own 13F query for the
  added manager numbers (all eight, once). It first prints, by name only, which of the stored sets eq_rev's report
  needs are present and which are missing (the earlier pulls were made on 2026-12-20; if some are gone the lead must
  re-queue the jobs that make them: name those jobs). Resumable like eq_rev's pull. Ends with `ALL PULLS COMPLETE` or
  the list of what is left.
- `report(load, save, out, names)`: `names` = the investors to print, by name. For each: one line of counts
  (filer-quarters, purchases in each set, the profile set chosen and its size, how many have measures), then table
  T2 for the profile set with EXACTLY the columns the verdict rule reads (look at how eq_rev's `profile_table`
  prints them and at the lead's parser `/home/claude/rev_private/parse_did.py`, read-only: the lines for the kept
  columns must parse the same way), then the industry block as `eq_rev.industries` prints it for one investor.
  T2's columns that depend on later returns (the "worked / did not" part) are NOT printed and NOT computed for this
  group: do not call the code that adds outcomes for these events at all if the profile can be built without it; if
  eq_rev's functions cannot be called without outcomes, compute nothing from them and print nothing of them, and say
  how you made sure. An investor not in `names` gets no line at all. Fewer than 20 purchases with measures = the one
  line of counts and the words "below 20: nothing can be verified".
- The registered print rule of the study holds: counts, shares, medians, places and gaps per investor; no company,
  no identifier, no single filing.

### Jobs, seal, tests

- Jobs in `tools/wrdsq/jobs/`: `eq_reva_pull_v1.json` (+ `_v1b`, the same job under a second name for a resumed
  run) and `eq_reva_v1.json` whose steps call `eq_reva.report(load, save, out, names=[...])` for Einhorn, Bloomstran
  and Greenblatt ONLY, one step per investor. Pattern: `tools/wrdsq/jobs/eq_ind_v1.json`, `eq_rev_pull_v1.json`.
  Mind how the runner makes `eq_rev` importable on WRDS (the runner's lib folder; read how eq_wf's jobs do it).
- Seal: a new entry in `tools/equity/seal_exempt.json` (`registered_job` "added_purchase_profile", module eq_reva, its
  code sha256, `imports_exempt` for eq_rev as eq_wf has it, registration = A22 item 4, output = what may be printed),
  the lines in `docs/research/equity/SEAL_LOG.md`, and whatever `tools/equity/seal_check.py` needs so that it passes
  and every earlier job keeps its line. Say the new lock value.
- Tests `tests/eq_reva_smoke.py` on invented data (reuse the invented world of `tests/eq_rev_smoke.py`; one line in
  `tests/run_tests.py`): eq_rev.py's sha256 is unchanged; a roster investor's T2 lines through your path equal
  eq_rev's own; only the investors named are printed; the report text holds no outcome or return word or column (make
  the list of forbidden words from eq_rev's outcome printing code); the below-20 case; the pull's missing-set list;
  seal_check passes. At least 15 planted faults of your own caught.
- Do NOT run the full suite. Run your test, `tests/eq_rev_smoke.py`, `tests/eq_wf_smoke.py`, and the seal check.
- The repository is PUBLIC and WRDS data never comes to you: you see invented data only. Never print a secret.

### Note and report

`docs/research/equity/purchases/EQ_REVA_AS_BUILT.md` (form, entry points, choices numbered, what the lead must do on
the PC: which files go to the runner's lib and jobs folders, in what order, what to read first in the pull's
report). Final message: branch, commit, the module's sha256, test counts, planted faults caught, the new seal lock,
the manager numbers used and any difference between the two sources, how you kept outcomes out, anything open.

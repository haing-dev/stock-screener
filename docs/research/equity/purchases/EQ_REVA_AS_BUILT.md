# eq_reva 1.0.0 as built (V04_REGISTRATION A22 item 4), 2026-12-29

The purchase profile of the investors added by record rule v4, for the verified-criteria method (A22 item 3 = A20):
table T2's profile columns and the industry table, per investor, for the added group only. No outcome table, no return
of their purchases, never pooled with the roster or the control group, no figure of A19 recomputed. Not queued.

## Form

- `tools/equity/wrds/eq_reva.py` (`VERSION = "eq_reva-1.0.0"`), seal-exempt entry `added_purchase_profile`.
  Whole file sha256 `67ad8ff306307573506faf8c5be73e0b33a085ed3695049318f8e86b35f142b1` (15,675 bytes); seal code hash
  `7be18426c7d50ff56a2e63a27b138ed4850822ee957209669e5b61823f87d831`; input hash
  `ac8689a5b3472fc44c96bf3329413460719aaad836ddacf61b0bc6bdd340634c` (frozen block `ADDED`).
- It imports `eq_rev` 1.1.0 UNCHANGED (`tools/equity/wrds/eq_rev.py`, sha256 `8dcf46f3e1879525...`), pinned under
  `imports_exempt` exactly as eq_wf pins it (code `dcee55a9...`, input `e1fa79ce...`). The registered "eq_rev 1.2.0 =
  1.1.0 plus a third group" is this module; eq_rev.py is byte for byte as before.
- Every definition comes from eq_rev: the 13F query (`pull`), the books and the purchase sets NEW1 / NEW / CONV
  (`books`), the stock set (`base_panel`), the measures and places (`measure_panel`), the purchase table
  (`event_table`), the profile-set rule (`profile_set`), T2's rows (`profile_table`), the industry block
  (`industry_codes`, `industry_block`).
- Seal: `seal_check.py` unchanged (its `imports_exempt` rule of 2026-12-24 covers this); new lock
  `a4155f6928a412470e226c58c657dc974b9fdb900185d84e9edf87896c208373` (was `1a2b8ff8...`). SEAL_LOG line of 2026-12-29.

## Entry points

- `pull(sql, save, load, out, budget=N)`: prints, by name, which stored data sets of eq_rev's report are present and
  which are missing, and for the missing ones the job that makes them; then stores ONE data set, `reva_s34`, with
  eq_rev's own 13F query for the nine added filer numbers; resumable; last line `ALL PULLS COMPLETE` or what is left.
- `report(load, save, out, names=[...])`: per investor named (and only those) a separator, `## <name>  [<note>; group
  added]`, one line of counts, then (20 or more profile-set purchases with measures) the profile-set line, the sectors
  line, T2 (37 rows) and the industry block (I1, I2, I3, Q); else `below 20: nothing can be verified`. `save` is never
  called.
- Jobs: `tools/wrdsq/jobs/eq_reva_pull_v1.json`, `eq_reva_pull_v1b.json` (same job, second name for a resumed run),
  `eq_reva_v1.json` (three steps: Einhorn, Bloomstran, Greenblatt).

## Choices (numbered)

1. eq_rev reads its module-level investor list in `pull()` and `books()`. eq_reva replaces `eq_rev.INVESTORS` with the
   added list for the time of that one call and puts the original object back in all cases (`_Investors`); nothing
   else of eq_rev is set.
2. `pull()` calls `eq_rev.pull` itself (the query is written inside it): its `save` / `load` are wrapped so that
   `rev_s34` means `reva_s34` and every other eq_rev data set looks present, so it pulls nothing else even when
   `rev_fac` or `rev_names` are missing; eq_rev's own first and last status lines are dropped and eq_reva prints its
   own last line from what is really stored. The test checks that the query text equals eq_rev's for its own filers
   with only the filer list replaced.
3. Outcomes: `eq_rev.add_outcomes` is never called. `event_table` gets a copy of the measure panel whose outcome
   columns (R / x / pl of every `OUTC` window, and `pidx`, `ti`, `sec`) are empty, and `None` for the return and group
   objects: its "while held" loop skips every row before it reads a return. The report refuses when any outcome column
   of the purchase table holds a number. The return matrix (`Rets`) is built only because the measure panel needs the
   past 36-month price change (r36), as in eq_rev.
4. T2: eq_rev's `profile_table` runs on the profile-set purchases with `pl12` / `pl36` empty and no whole-set
   reference, so its five later-price columns (w-d12 and its fit / chk, w-d36, any stock) print `-`. eq_reva keeps
   eq_rev's row lines as printed (13 fields), so the lead's parser reads them unchanged (those five fields come back
   empty), and refuses if any of the five holds a number. eq_rev's header and footer (which name those columns) are
   replaced.
5. The profile-set line and the sectors line repeat eq_rev's format strings (they sit inside `investor_block`, which
   also prints T3-T5 and is not called). The stock-set counts of the industry block repeat the four lines inside
   `eq_rev.industries`. The test shows both equal eq_rev's own output for a roster investor.
6. Count line: filer-quarters = distinct (filer number, quarter-end) rows of `reva_s34` 2009-12..2025-12 after the
   seal cut; book quarters = eq_rev's coverage; purchases 2010-03..2025-12 by set, all and with measures; the profile
   set and its size by `eq_rev.profile_set`.
7. Below 20 = eq_rev's `MIN_N` for the profile-set purchases with measures (the line of counts is still printed).
8. eq_rev's plumbing lines from `books` are not printed (they can name an investor); only the seal-cut line is.
9. Names must be investors of the frozen added list, each once; otherwise REFUSED and nothing computed. The seal
   pattern allows the eight names (reserves may get a later job); `eq_reva_v1` names three.
10. The imported eq_rev must report `eq_rev-1.1.0` and have the whole-file sha256 above; otherwise REFUSED.
11. Each report step rebuilds the panel (one step per investor, as the brief asks): roughly the time of one
    `eq_ind_v1` part (about 85 s on WRDS) per step.
12. Filer numbers: frozen_investors.csv (`known_mgrnos` where `mgrnos` is empty: Davis and Greenblatt are fund-ranked
    there) agrees with the brief for all eight. The one difference: `eq_conv_v2_report.txt` used Gotham 10969 AND 12775
    (both Gotham names from a name search); frozen_investors.csv has 12775 only, as do the brief and the 13F view of
    `eq_rec_v2` that rule v4 read. Used: 12775 only. Spier, Begg, Russo, Baker are not in eq_conv_v2.

## On the PC (the lead), in this order

1. Write `tools/equity/wrds/eq_reva.py` to `C:\Users\admin\Documents\Screenerdata\runner\lib\eq_reva.py` (fresh unique
   outputs name, commit, stage back, compare sha256 `67ad8ff3...42b1`). Stage back `lib\eq_rev.py` too: it must still
   be sha256 `8dcf46f3...b40f`. List the lib folder once, names only: no second `eq_reva` / `eq_rev` copy, folder or
   compiled file (Z5).
2. Queue `eq_reva_pull_v1.json` in `...\runner\jobs` (the WRDS login must be alive). Read `results\eq_reva_pull_v1.txt`
   FIRST for the two lines `present:` / `missing:`. If anything is missing, re-queue a fresh copy of the job each line
   names (ref_* = eq_ref_pull_v1, rc_* = eq_recall_pull, rev_* = eq_rev_pull_v1; the eq_recall mapping by data-set
   prefix was not run here: check which eq_recall version made the set). Then the `reva_s34 rows ...` line (expect
   tens of thousands of rows: Gotham's book alone is about 900 names a quarter) and `ALL PULLS COMPLETE`. If it says
   what is left, queue `eq_reva_pull_v1b`.
3. Queue `eq_reva_v1.json` (ONE run; it refuses while a set is missing). Its report names investors and is read by the
   lead's private parser; it holds counts, places and shares only.

## Tests

`tests/eq_reva_smoke.py` (one line in `tests/run_tests.py`): 1,784 checks on the invented world of
`tests/eq_rev_smoke.py` plus invented books for five added filers; 22 planted faults of eq_reva, 22 caught.
`tests/eq_rev_smoke.py` and `tests/eq_wf_smoke.py` pass unchanged; the seal check passes for the three new jobs and for
eq_rev's and eq_wf's jobs.

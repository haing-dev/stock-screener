# Desk engine and ledger: as built (engine-1.0.0, 2026-12-25)

Built by the builder seat (Opus) from SYSTEM_REGISTRATION_v1.md (v1.6) sections 2-7, 16, 17.1, 17.2, 17.4, 17.5,
18.2, 18.3, 19, 20, 21, 22.13-22.16 and 24, by the brief newsys/build_briefs (engine). NOT independently checked yet
(a planter and a checker of another model follow). Not run on real data: tests use invented data only; no return file
of a real company was read.

## 1. Files (sha256, first 16 hex digits, at the commit that adds this note)
| File | Lines | sha256 | What |
|---|---|---|---|
| desks/registry.json | 2,331 | b9efef3e01fa21a1 | 118 starting entries (13 weighted), `frozen_texts` empty |
| desks/combine.py | 148 | 47cb74954fb83b16 | section 6 with 16.4 and 20.7; section 5's passing-on |
| desks/figures.py | 83 | d22a2b70bfd15e26 | section 20 from screens/ver.py (imported, unchanged) |
| desks/drivers.py | 275 | ba9d425a4792dc1a | section 21 from the SEC company-facts file |
| desks/book.py | 304 | 0f4123c4a51e8a14 | section 7, 17.1, 17.2, 17.4, 18.2, 24.2-24.4, 24.15-24.17 |
| desks/ledger.py | 285 | 8b7d18203e653232 | 24.7, 24.10, 24.13, 24.14 layout; hash chain; password change |
| desks/engine_cli.py | 756 | f32ce902d4583136 | inputs, part 1, part 2, restatements, scan not made, CLI |
| .github/workflows/desk_scan_dry.yml | 92 | 68a53439cd56d0e0 | by hand, `scan --dry`, counts-only status to branch desk-scan-dry |
| tests/desk_engine_smoke.py | 857 | 896cfd52936535fd | 229 checks; 48 planted-fault copies |
Run `sha256sum` for the full hashes; the manifest of every scan carries them (24.13).

## 2. How to run
- `python -m desks.engine_cli scan --scan YYYY-MM-DD --dry` : part 1 computed, nothing written, counts-only status.
- `DESK_PASSWORD=... python -m desks.engine_cli scan --scan D --ledger CHECKOUT [--earlier-try TEXT]` : part 1 into a
  checkout of branch desk-record (refuses after the time limit of 24.7 and when the folder exists).
- `python -m desks.engine_cli returns --scan D --ledger CHECKOUT` : part 2 of folder D (the month that ended at D),
  then the restatements of 24.14. Refuses before part 1 of D, and for the desk's first scan.
- `python -m desks.engine_cli seal no-scan --scan D` (24.9, only after the limit); `seal rekey` (24.10; env
  DESK_PASSWORD new, DESK_PASSWORD_OLD old); `ledger-check --ledger CHECKOUT` (chain and file hashes, no password).
- Pushing the checkout to origin is NOT built (no live workflow yet): the pushing workflow must call
  `ledger.verify_append(snapshot_before, checkout)` and refuse when it is not empty, push without force.
- Tests: `python3 tests/desk_engine_smoke.py` (about 2 s; with planted faults about 2 min).

## 3. Choices (where the rule is silent; the plainest reading)
1. Standard deviation in section 6 uses divisor n (it reproduces 16.5's +0.87 / -1.15; divisor n-1 gives -1.14).
2. Weights are fractions of 100 points (40 -> 0.40; section 6's "+3 at 40 adds 1.2").
3. A family with no spread: standardised score 0 for all, weight kept (not passed on).
4. Tie rule of section 6 completed by the lower SEC number after the larger company (as 17.4).
5. "Low is good" of S1, S4, S5 is a registry field `direction` = -1 that turns the sign of x; the value sealed is the
   ratio as defined. Opposites are values with the sign turned (so x of the opposite = -x); P1n/P2n/P0n and the yes/no
   forms take the exits (X1n, X2n, X0n, X1, X2, X0) as opposites (section 4, 16.2); the 24-month forms, N1, N0, F, S,
   J and the match scores take an `.opp` entry with the sign turned.
6. Registry ids: P1n P2n P0n X1n X2n X0n P1 P2 P0 X1 X2 X0 P1_24 P2_24 P0_24 P1n_24 P2n_24 P0n_24 N1 N0; F1-F6;
   S1-S5; J1-J7, JB (judge's p_beat), SJ1-SJ7 (second judge), FS1-FS7 (figures shadow), NS1-NS6 (name shadow's
   scores and business chances; its p_beat is J7); M_kan, M_v_nyg, M_v_rob, M_v_zla, M_v_kan, M_v_hoh (live screens'
   match scores, recorded; family F, weight zero). Each with `.opp` where 5 says. Field `defined` = date of the
   registration text (P and M 2026-12-24, F/S/J 2026-12-25); a signal whose `defined` is not before the scan day
   cannot be computed (24.6).
7. Registry code hash: the sha256 of the code file when the entry was added; a later code change does NOT edit the
   entry (append-only); the manifest prints `registry_code_mismatch` (count of entries whose file differs now).
   The test pins the hash of the first 118 entries; new entries may be appended.
8. Judgment is computable only when registry `frozen_texts` is not empty (22.21) and `desks.judge` exists and
   returns outputs; the 22.15 rule is applied to J1-J7 and, for the shadow judges' plain books (17.5), to FS1-FS6 and
   NS1-NS6 ("put through section 6 as the judge's are"). Recorded J signals are otherwise always computed.
9. Interface read from `desks.judge.outputs_in_use`: `seats` keyed judge / second_judge / shadow_figures /
   shadow_name (constant SEATS in engine_cli.py); an output is `{"scores": {...}, "void": [names], "p_accel",
   "p_margin", "p_beat", "pack": "full"|"figures"|"name", "valid", "outside"}`; optional `full_packs` (else judge
   outputs with pack "full"), `hashes` (pack_builder, tool_version, store_commit), `closed`, `decoy_label`. A score
   counts when it is a whole number 1-5, not void; a chance when it is 0.02-0.98.
10. Feed: the panel's month-end scan day D reads the feed's output for the calendar month-end of D's month
    (`signals_<month-end>.json.gz`, checked against its manifest). P1n = distinct pickers of `P1`; missing = 0. A real
    scan refuses without the feed's output; a dry run reports purchases as not computed (weight to figures).
11. Match scores of the live screens are computed with screens/run.py compute over the panel with the yield fixed at
    0.04: the recorded score (kan's quality place, ver's match) does not depend on the yield.
12. Month-end scans = panel scan days whose day of the month is above 15.
13. Size groups: a desk with fewer than 8 companies is one group; 22.15's halves follow 17.1's order.
14. N = 40 at 160 companies or more, else floor(n/4 + 0.5). Keep rule: held names with rank <= 2N, at most N of them
    (best first). When N x 5% < 1 the cap cannot hold with no cash and is not applied (OPEN-B note).
15. Volatility: when no desk company has six own months, every company takes 1.0 ('none'); the median of an even
    count is the mean of the middle two.
16. Fill: when no desk company has a return of its own in a period, the month is refused (not sealed).
17. Drivers: sales line = the revenue fact of the latest fiscal year as qs.extract.CompanyData reads it (22.3); the
    pilot's fallback to another tag within 2% is NOT used. q needs a quarter value (not > 0); "at q" takes the nearest
    date within 6 days (equal distance: the earlier). S4's four quarters = q and the sales table's quarter-ends nearest
    91, 182, 273 days before, each within 10 days; first capex tag whose four quarters at q exist, the same tag at y.
    S3 and S4 need positive sales; a file that cannot be read counts against the 90% of 21.7.
18. Traded value of a plain book after a scan where it had none: prev = none = its whole value (17.4). Random books
    do not trade (18.2: before costs).
19. Part 1 holds no clear file besides the manifest; sealed files companies, lists, random_books, seats, feed.
20. Restatement (24.14): the whole month is recomputed by 24.3 from the sealed own returns plus the newly own ones
    (fills of the group move with it); part name `part2-restated-<day>` (a second one the same day gets `-2`).
21. Time limit of 24.7: "the next month-end scan day" is taken as the last weekday of the next month (holidays not
    known at the run). 'Sealed late' and the limit use the time of writing the manifest.
22. Password change: copies under `<desk>/rekey-<day>/...` with their own manifest (`pairs`); reads prefer the newest
    copy that opens.
23. Sector index funds (section 7 reported line): the panel's index file holds SPY and IWM only; both are reported.

## 4. What the ledger keeps for the rules that run first in January 2028 (17.3-17.9, 18.4-18.7; not built)
Per scan (part 1): every company's group, volatility, every signal's value and x, family scores before and after
standardising, the combined score; weights of the book, the figures book, every family's plain book and both shadow
judges' plain books; the random books' text (its hash in the clear manifest); the weights in force and what was passed
on; traded values. Per month (part 2): per company each period's file return and mark, fill and month return; for
every list its return, size-matched line, excess, traded value and cost; the 1,000 random books' returns; the desk at
equal weight and SPY / IWM; restated parts beside the old. The yearly weight rule and the reading rule (place, t,
labels, the with/without lines for sealed-late, restated and fault months, the zero-fill record line) are left for a
later version.

## 5. Not built / limits
- No live workflow that writes or pushes the ledger; no part-2 schedule.
- Restatement after a CHANGES.md entry for an own return that differs (24.14 second case): only counted.
- 24.7 "every earlier try" is taken from `--earlier-try`; the check that the code passed section 9 is not enforced.
- Figures read accounts from the Triage facts cache, drivers fetch the SEC file at the run (21.1); not tested on real
  files.
- desks/run.py `panel_and_desk` compares full dates with `scan[:7]` (feed code, not touched; noted for feed-1.3.1).

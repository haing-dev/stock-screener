# Desk engine and ledger: as built (engine-1.0.2, 2026-12-25)

engine-1.0.0 was built by the builder seat (Opus) from SYSTEM_REGISTRATION_v1.md (v1.6) sections 2-7, 16, 17.1, 17.2,
17.4, 17.5, 18.2, 18.3, 19, 20, 21, 22.13-22.16 and 24. It was checked on a copy with three planted defects
(/tmp/engine_check/CHECK_ENGINE_1.0.0.md: approved with corrections). engine-1.0.1 answers that check (section 6);
engine-1.0.2 carries out registration v1.7 (24.8 corrected, 24.19, 24.20, 24.21; section 7).
Not run on real data: tests use invented data only; no return file of a real company was read.

## 1. Files (sha256, first 16 hex digits, at the commit that adds this text)
| File | Lines | sha256 | What |
|---|---|---|---|
| desks/registry.json | 2,331 | 436704979f3807ee | 118 starting entries (13 weighted), `frozen_texts` empty |
| desks/combine.py | 148 | 47cb74954fb83b16 | section 6 with 16.4 and 20.7; section 5's passing-on |
| desks/figures.py | 84 | a0cbe7ddf51331e2 | section 20 from screens/ver.py (imported, unchanged) |
| desks/drivers.py | 275 | ba9d425a4792dc1a | section 21 from the SEC company-facts file |
| desks/book.py | 304 | 0f4123c4a51e8a14 | section 7, 17.1, 17.2, 17.4, 18.2, 22.15 halves, 24.2-24.4, 24.15-24.17 |
| desks/ledger.py | 335 | 5b0c6eb4a8b31a44 | ledger-1.0.2: layout, limit day of 24.19, failed-try lines, hash chain, verify_append, password change |
| desks/engine_cli.py | 969 | c3f7f63ad82402e9 | engine-1.0.2: inputs, checks of 24.21, part 1, part 2, restatements, gaps, scan not made, CLI |
| .github/workflows/desk_scan.yml | 172 | 5991733a970c8b3f | the sealing run, by hand, no schedule |
| .github/workflows/desk_scan_dry.yml | 92 | 68a53439cd56d0e0 | by hand, `scan --dry`, counts-only status to branch desk-scan-dry |
| tests/desk_engine_smoke.py | 1,129 | 2623c719759946a1 | 238 checks before the planted faults, 307 in all; 63 planted-fault copies |
Run `sha256sum` for the full hashes; the manifest of every scan carries them (24.13).

## 2. How to run
- `python -m desks.engine_cli scan --scan D --dry` : part 1 computed, nothing written, the judgment round NOT closed
  (close=False), counts-only status.
- `DESK_PASSWORD=... python -m desks.engine_cli seal scan --scan D --ledger CHECKOUT [--first] [--earlier-try
  RUNID[:ATTEMPT]:run failed|registered check failed]` : part 1 into a checkout of branch desk-record. It refuses: a
  scan day after today; a folder that exists; the time limit passed (checked at the start and again just before
  writing; the manifest's stamp is the time of writing); an empty ledger without --first and --first on a ledger with
  folders (a stale or empty checkout is never read as a first scan); a month-end scan day of the panel between the
  desk's first folder and this one with no folder (24.9); an earlier try not in its fixed form. It closes the
  judgment round (close=True).
- `returns --scan D` : part 2 of folder D (the month that ended at D), refused before part 1 of D, for the first scan,
  and while an earlier day has no part 1 or an earlier month no part 2; then `restate`.
- `restate` : 24.14 alone (the sealing workflow runs it every time). `seal no-scan --scan D` (24.9: only after the
  limit, only for a month-end scan day of the panel after the desk's first scan). `seal rekey` (24.10; env
  DESK_PASSWORD new, DESK_PASSWORD_OLD current, DESK_PASSWORD_OLDER earlier ones, one per line).
- For the workflow: `ledger-check` (chain, file hashes, unlisted files, and the gaps of 24.9 up to the newest folder
  when the panel grid is on the machine), `snapshot --out F`, `verify --snapshot F` (exit 1 when any earlier path
  changed or went away), `in-time --scan D`.
- `.github/workflows/desk_scan.yml` (by hand, no schedule): clones desk-record and desk-judge-store as they stand on
  origin (an empty desk-record only with first=yes), ledger-check, snapshot, `seal scan`, verify, ledger-check,
  in-time, push part 1 WITHOUT force, push the judge's store without force, then returns + restate, verify,
  ledger-check, push as a later commit. Password = secret SCREENER_PASSWORD (the site password).
- Tests: `python3 tests/desk_engine_smoke.py` (about 4 s; with the planted faults about 3 min;
  `DESK_ENGINE_ONLY=<part of a fault's name>` runs only those).

### What protects the record, and what does not (S2)
The chain is unkeyed: plain sha256 hashes in clear manifests. Without the password anyone who can write to the branch
can replace a sealed file and re-hash every later manifest, or drop a part and renumber, and `ledger-check` alone will
not see it. What does protect: (1) git's own history on origin, since the workflow never forces a push, so a rewrite
of the published branch is refused unless someone forces it by hand; (2) `verify_append` against a snapshot taken
from origin's branch at the start of the run, which refuses a run that changed or removed any earlier path;
(3) `--first` and the gap check, so a run on an empty or stale checkout cannot start a new chain. Not protected: a
person with write access who force-pushes, or who rewrites history outside this workflow. A keyed chain (an HMAC
with the site password) or protected-branch settings on GitHub would close that; neither is built.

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
10. Feed: the panel's month-end scan day D reads the feed's output for `feed_day(D)` = the calendar month-end of
    D's month (`signals_<month-end>.json.gz`, checked against its manifest). The feed counts filings made on or before
    that day, so a 13F filed between a panel scan day that falls before the calendar month-end and that month-end is
    counted (S9; the day is one named function, and the manifest prints
    `scan_day` and `feed_day`). Settled by 24.20: the feed is read for t and stays so. P1n = distinct pickers of `P1`; missing = 0. A real
    scan refuses without the feed's output; a dry run reports purchases as not computed (weight to figures).
11. Match scores of the live screens are computed with screens/run.py compute over the panel with the yield fixed at
    0.04: the recorded score (kan's quality place, ver's match) does not depend on the yield.
12. Month-end scans = panel scan days whose day of the month is above 15.
13. Size groups: a desk with fewer than 8 companies is one group; 22.15's halves follow 17.1's order, and the half
    of LARGER companies takes the odd company (first ceil(n/2) companies of 17.1's order).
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
21. WITHDRAWN in engine-1.0.2: the limit day is now registered (24.19) and built as written: the last day from
    Monday to Friday of the calendar month after the scan day's month, moved back one such day when it is Good Friday
    or the last Monday of May; in time before 00:00 UTC of that day; from then on only the 'no scan' manifest. The limit is checked when the run starts and again just before part 1 is
    written; 'sealed late' and the manifest's stamp use the time of writing (S10); the sealing workflow checks the
    limit once more right before the push. The stamp is still not the time the part reached origin (24.7): seconds
    to minutes earlier.
22. Password change: copies under `<desk>/rekey-<day>/...` with their own manifest (`pairs`: the copy read -> the new
    copy; scan = the day; code, registry and CHANGES.md hashes); reads take the newest copy that opens, so a second and
    later change works (S5).
24. Fixed forms (S12): the clear manifest takes from outside the engine only fixed forms (sha256, commit, time, tool
    version, the decoy label "follows the name on decoys", an earlier try RUNID[:ATTEMPT]:run failed|registered check
    failed); anything else is written as "not in a fixed form" (an earlier try in another form is refused).
25. Judgment round (22.11): the sealing run calls `outputs_in_use(desk, scan, close=True)` and the workflow pushes the
    judge's store (branch desk-judge-store, checked out at env DESK_JUDGE_STORE; the judgment module must write its
    store there); the dry run calls it with close=False.
26. Gaps (S3, 24.9): a scan is refused while a month-end scan day of the panel between the desk's first folder and
    this one has no folder; `returns` is refused while such a day has no part 1 or an earlier month (after the desk's
    first scan made) has no part 2 although a later one has; `ledger-check` reports both up to the newest folder.
23. Sector index funds (section 7 reported line): the panel's index file holds SPY and IWM only; both are reported.

### Choices that settle a number of a scan (S7: for the lead to log in CHANGES.md, with the scan day, before sealing)
1 (divisor n), 4 (ties: larger company, then lower SEC number), 8 (22.15 applied also to the shadows' signals for
their plain books), 10 (feed day = calendar month-end; now registered by 24.20), 12 (month-end scans = days after the 15th),
13 (groups under 8; the half of larger companies takes the odd company), 14 (N rounded half up; at most N kept; no
cap when N x 5% < 1), 15 (volatility 1.0 when no company has six months; median of an even count), 16 (a period
with no own return refuses the month), 17 (drivers: sales line without the 2% fallback, nearest date within 6 days,
S4's quarter-ends, positive sales for S3 and S4), 20 (a restated month recomputed whole by 24.3), and 11 (match scores at a fixed yield 0.04; recorded signals only).

### Notes for the lead
- S8: settled by 24.21 (section 7).
- S11: 24.2's "the periods join" test compares days that come from the Triage grid only (the return files carry no
  dates): it is a test of the grid, not of the files.
- S12: desks/drivers.py has no guard around one company's file: one odd file stops the scan with an error (loud, so
  nothing is sealed wrongly).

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
- The sealing workflow exists but has no schedule; part 2 is written by the same run when the month's return files
  are in the Triage cache, else by a later run of `returns`.
- Restatement after a CHANGES.md entry for an own return that differs (24.14 second case): only counted.
- 24.7 "every earlier try" is taken from `--earlier-try`; the check that the code passed section 9 is not enforced.
- Figures read accounts from the Triage facts cache, drivers fetch the SEC file at the run (21.1); not tested on real
  files.
- A `returns` refused because of a gap has no planted-fault copy of its own (the gap function has).
- desks/run.py `panel_and_desk` compares full dates with `scan[:7]` (feed code, not touched; noted for feed-1.3.1).

## 6. Changes from engine-1.0.0 (answers to CHECK_ENGINE_1.0.0.md)
- MUST 1-3 were planted in the checker's copy and are not in this code (engine_cli.py cuts accounts at the scan day;
  book.py halves gives the odd company to the larger half; ledger.py verify_append sees removed paths). Added checks
  and planted-fault copies for each: invented accounts filed ON the scan day and on the entry day change nothing in
  part 1, the day before does (control); desks of 1, 3, 9, 41 and 175 companies; a removed file and the newest part
  removed whole.
- S2 sealing workflow and commands; S3 gaps and --first; S4 registry hashes and pin written again at the end of this
  round; S5 password change; S6 restated manifest lines; S7 list above; S8 manifest line only; S9 feed day named and
  printed; S10 stamp at writing plus checks; S11 note; S12 fixed forms, no-scan checks, restatement at every run
  (`restate`, run by the workflow every time); S13 hashes and choices 13 and 21 corrected; S1 left open.

## 7. Changes in engine-1.0.2 (registration v1.7)
- 24.19: `ledger.next_month_end` = the last day from Monday to Friday of the month after the scan day's month, back
  one such day on Good Friday (Gregorian Easter less two days) or the last Monday of May. Tested: 2026-12-31 ->
  2027-01-29, 2027-04-30 -> 2027-05-28, 2029-02-28 -> 2029-03-29, 2024-02-29 -> 2024-03-28; in time up to 23:59:59
  UTC of the day before; a 'no scan' record is refused on the eve and accepted from 00:00 UTC. The run reads its
  clock at the start, again just before writing, and the workflow once more (`in-time`) just before it pushes.
- 24.20: the manifest of part 1 carries `scan_day` (D), `feed_day` (t), `entry_day`, and `filings_after_scan_day`:
  when t is later than D, the number of distinct filings (manager, quarter-end) dated after D behind the NEW1
  purchases of the desk's companies that run at t (12-month form, read from the feed's events.json.gz); when t = D
  the line says so. The guard is check (g).
- 24.21: part 1 reads everything first (panel, the twelve months' return files and volatility, accounts and forms,
  company-facts files, the feed's output, the judge's outputs), counts, and runs checks (a) to (g) before any
  signal value, score, list or weight is computed (`part1_checks`; numbers: four fifths, first scan at least 82 =
  `FIRST_MIN`, else half of the last scan made). Part 2: every period file there and joined, and four fifths with an
  own return in each period. A failed check raises CheckFailed: nothing is written into the scan's folder; one
  clear line is written at `<desk>/tries/<scan>/<part>_<time>_<run>.json` (the check, the counts of every check up
  to it, the time, the run); the workflow pushes it (no force). The scan's manifest carries `checks` (the counts of
  every check) and `earlier_failed_checks` (the lines of earlier tries) beside `earlier_tries`. The dry run reports
  a failed check and writes nothing. Without the feed's output a run fails check (d), dry or not; without accounts
  check (b). No weight is passed on because an input was not read.
- Check (f) reads `round_companies` from the judgment module's result (the companies the judge's store holds for
  the round); when the module does not give it, the count is "not given" and the check cannot fail. To reconcile
  at the merge.
- The judge's store: one named setting, env DESK_JUDGE_STORE in .github/workflows/desk_scan.yml.
- Planted faults added: a check moved after the scores are computed; four fifths turned into "more than none"; a
  'no scan' manifest accepted a day early (the feed read for the scan day was already planted).
- Registry code hashes and the test's pin written once more at the end.
- The test's invented cache writes gzip files with a fixed header time (a part-1 comparison failed once when two
  copies were written in different seconds: the panel file's hash differed, not the engine).

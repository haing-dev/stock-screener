> Lead's note, 2026-12-25. This is the independent checker's report as written (Fable at high effort; the builder
> was Opus). The checker worked on a copy in which another agent had planted three defects, and was not told. Its
> three MUST findings are those three defects, line for line (key: CHECK_ENGINE_1.0.0_KEY.md, sha256
> ae8e1ee1d0440002b368fdd6c73ddf8950fe30912ebb3142975f7bbe0dbb1364, fixed before the check began). They are not in
> the builder's code. Found: 3 of 3 (the check counts at 2 of 3). The SHOULD findings concern the builder's own
> code; the builder's answer is version engine-1.0.1 (branch agents/engine-1.0.0, commit 89c54d9), which the
> checker has not yet re-read. Points S1, S8 and S9 went to a referee (REFEREE_V1.6_NOTE_2.md; registration 24.8,
> 24.19 to 24.21).

# Check of the desk engine and its ledger, engine-1.0.0 (2026-12-25)

Checker: a model other than the builder's, working alone on the copy in /tmp/engine_check/repo. Nothing was cloned,
no network was used, the copy was not changed (my runs used a private copy in scratch/copy with no compiled files
written back). The rule read: SYSTEM_REGISTRATION_v1.md sections 2 to 7, 16, 17.1, 17.2, 17.4, 17.5, 18.2, 18.3, 19,
20, 21, 22.13 to 22.16 and 24. All data in my runs are invented.

## 1. Verdict

**APPROVED WITH CORRECTIONS.** Three MUST findings, each one line of code, each shown by a failing case. With them
corrected and the diffs re-read, the code may be rehearsed on real data (dry run, counts only). It is NOT approved to
seal a scan until SHOULD 1 to 4 and 7 are also closed: the first sealed scan cannot be changed afterwards.

Apart from the three MUST lines, the numbers the code gives are the numbers my own rebuild gives: 14,480 cases, 105
mismatches, of which 100 are MUST 3 seen from 100 odd-sized desks, 2 are MUST 2, and 3 are SHOULD 5 and 6. Part 1 of
three scans, rebuilt from the raw invented inputs by my own functions (desk, size groups, volatility, every weighted
signal's value, family scores, combined score, book, figures book, plain books, random-book lines, the manifest's
correlation line), agrees in 132 of 132 cases.

One fact about the copy itself. The builder's note gives sha256 prefixes for its files. Six files of the copy match
them. Three do not: desks/book.py (note 0f4123c4a51e8a14, copy 5374d5a3d53e4a79), desks/ledger.py (8b7d18203e653232,
9af3cfe9e4a59b0c), desks/engine_cli.py (f32ce902d4583136, c6fc707291aedaa7). Line counts are the same as in the note.
So the copy is not the builder's commit in these three files. Each MUST below sits in one of the three, in a line that
contradicts the function's own description. I cannot tell from the copy which lines differ from the builder's commit;
I report what the copy does.

## 2. Findings

### MUST

**MUST 1. The figures family reads accounts filed on the scan day and after it.**
desks/engine_cli.py, `build_part1`, line 323: `FG.measures(rows, panel.get("e") or scan, inputs.facts)`.
Rule: 20.1 ("accounts as filed before the scan day"), 24.5 ("accounts and filings filed before the scan day").
The panel file's "e" is the entry day, the first trading day AFTER the scan day (triage/panel.py `scan_grid`). So the
cut `filed < e` lets in everything filed on the scan day and on the days up to the entry day. For the first scan
(2026-12-31, entry day 2027-01-04) that is every report filed on 31 December. For a scan on Friday 2027-01-29 it is
every 10-K and 10-Q filed that Friday, in the middle of the reporting season. The sector drivers (desks/drivers.py
`flat`, strict) and the match scores (`Inputs.match`, called with the scan day) are cut correctly; only this call is
not. The live screens' own sealed lists use the scan day (screens/run.py line 308).
Failing case: scratch/t_time.py, run T4. Twenty invented companies get annual accounts filed ON the scan day. Part 1
changes: F1, F2, F4, F6 with their opposites, the combined scores, the book, the random books. The control (the same
accounts filed the day before) changes part 1 as it should. With `scan` in place of `panel.get("e") or scan` T4 leaves
part 1 unchanged and the builder's own 175 checks still pass (scratch/fixed).
Why the builder's test is blind to it: its invented cache has no accounts at all (`Fake.facts` returns None,
tests/desk_engine_smoke.py line 469), and its entry day is always the scan day plus one.

**MUST 2. The append-only guard does not see a path that went away.**
desks/ledger.py, `verify_append`, line 258: `now.get(p, h) != h`. A missing path takes its old hash as the default,
so it compares equal. The function's own description says "paths that changed or went away".
Rule: 24.10 ("Nothing in it is changed or removed afterwards ... A run refuses to push when any path already in the
branch would change").
Failing cases: scratch/t_ledger.py. Case B: a sealed file of an early part deleted: `verify_append` lists nothing.
Case C: the newest part removed whole, folder and manifest: `verify_append` lists nothing AND `ledger-check` reports
no problem (a chain cannot see that its last link is gone). So the newest month, the newest restated part or the
newest scan can be taken out and nothing in the code notices. With `now.get(p) != h` both cases are listed.
The builder's test only flips one byte of a file (line "24.10 a push is refused when a path changed"); it never
removes one.

**MUST 3. On a desk with an odd number of companies the odd company goes to the wrong half.**
desks/book.py, `halves`, line 57: `h = len(o) // 2`, so the half of larger companies gets the smaller count. The
function's own description says "the larger half takes the odd company".
Rule: 22.15 ("The halves follow the order of 17.1; the larger half takes the odd company").
This settles whether a J signal "can be computed", and so where the judgment family's 10 points rest.
Failing case: scratch/t_misc.py. Desk of 41; values for the 20 largest and for 10 of the 20 smallest; 30 of 35 full
packs have a value. By the rule: 20 of 21 and 10 of 20, both halves pass, J1 can be computed. The code counts 20 of 20
and 10 of 21 and declares J1 to J6 not computable; the whole judgment weight then rests on J7, the name-only prior.
Also scratch/cmp1.py: 100 of 199 desk sizes (every odd one) split differently from the rule. With
`h = (len(o) + 1) // 2` all agree. The builder's test uses a desk of 30 only.

### SHOULD (1 to 4 and 7 before any scan is sealed)

**S1. The time limit of the first scan: the code and paragraph 24.8 differ by two days, and a "no scan" record can
be written while 24.8 still allows the scan.** desks/ledger.py `next_month_end` / `in_time` (lines 47 to 57),
desks/engine_cli.py lines 517 and 688. The panel's month-end scan day is the last trading day on or before the
calendar month-end, so the January 2027 scan day is Friday 2027-01-29, not 2027-01-31. The code takes "the last
weekday of the next month": the first scan can be sealed up to 2027-01-28 and is refused on the 29th and 30th. 24.8
says "sealed before 2027-01-31". The code follows 24.7 as the panel's calendar reads; the registered date in 24.8
says otherwise. On 2027-01-29 `seal no-scan --scan 2026-12-31` is accepted (scratch/t_misc.py): a permanent record
that the first scan was not made, two days before the date the rule names. The brief told the builder to stop and
report where the rule contradicts itself; choice 21 settles it silently. The lead or a referee should say which
holds, before 28 January. Smaller: a market holiday on the last weekday (2029-03-30, Good Friday) makes the code's
limit one day later than the panel's scan day; when the next scan day is already in the grid the code could read it
there. The builder's test grid uses calendar days, so none of this is exercised.

**S2. Nothing built protects the record yet.** The chain is made of plain hashes in clear manifests. Anyone who can
write to the branch can change a sealed file and re-hash every manifest after it, without the password
(scratch/t_ledger.py case E: a sealed file of the first part replaced, `ledger-check` reports 0 problems), or leave a
part out and renumber (case F: 0 problems). Only the comparison with the tree as it stood before (`verify_append`)
and git's own history catch that, and no workflow calls `verify_append`; pushing is "not built" (note, section 2).
Before the first sealed scan: the pushing workflow, built and checked, that fetches origin/desk-record, runs
`ledger-check`, takes the snapshot before the run, refuses on a non-empty `verify_append` (corrected by MUST 2) and
pushes without force. A scan run on an empty or stale checkout is built as a first scan (seq 1, no keep rule, whole
value traded): the workflow must make that impossible.

**S3. A month can be left out and nothing says so.** desks/engine_cli.py `scan_cmd`, `returns_cmd`; desks/ledger.py
`ledger_check`. Rule: 24.9 (a manifest in the folder of a scan not made; "the month's returns are sealed as for any
month"), 24.12. A later scan is sealed although earlier month-end scan days of the panel have no folder at all
(scratch/t_cli.py: the scan of 2027-06-30 is sealed with 2027-02-26, 03-31, 04-30 and 05-31 absent; it carries
`prev_scan_made` 2027-01-29 and nothing else shows the gap). `returns` refuses only the one month that needs the
missing folder next to it. Wanted: `scan`, `returns` and `ledger-check` compare the folders with the panel's
month-end scan days from the desk's first scan on and refuse or report a day with no part 1, and a month with no
part 2 once the next one has one. (The same run shows that a scan day later than the day of the run is not refused;
without a panel file it cannot happen.)

**S4. The registry's code hashes will be wrong at birth.** desks/registry.json; tests/desk_engine_smoke.py `REG_PIN`.
Rule: section 4 (code file and function with sha256; no entry edited), 20.9 (entries go in before part 1 of the first
scan is sealed). 78 of the 118 entries carry the sha256 f32ce902... of desks/engine_cli.py; the file in the copy is
c6fc7072..., and any correction (MUST 1 alone) changes it again. As built, the first manifest would print
`registry_code_mismatch` 78 and the entries could never be put right, because the test pins them. The 18 entries on
desks/feed.py will go the same way with feed-1.3.1. Write the entries' hashes, and the pin, once: after the
corrections and the feed's next version, before the first scan.

**S5. The password change works once only, and its manifest is thin.** desks/ledger.py `rekey` (lines 203 to 239),
engine_cli.py line 741. A second change stops with "no password opens a sealed file" (scratch/t_ledger.py): it tries
to open the original files, which are under the first password, with the second. It fails safe (nothing is written),
but 24.10 would then not be carried out. The rekey manifest has no scan day, no code hashes, no registry hash and no
CHANGES.md hash (24.13: "every manifest"). `read` (line 167) tries the oldest copy first, not the newest as its text
says; harmless, since contents are checked equal.

**S6. The manifest of a restated month lacks two lines of 24.13.** engine_cli.py lines 676 to 679: no first and last
day of each period and no sha256 of the return files read (the files that caused the restatement). Found by
scratch/t_flow.py.

**S7. The choices that settle a number are not in CHANGES.md.** 24.6: each such choice "is logged in CHANGES.md, with
the scan day it belongs to, before the scan is sealed". CHANGES.md in the copy has no row for the engine. Of the
note's 23 choices these settle a number of a scan: 1, 4, 8 (22.15 applied to the shadows' signals), 10, 12, 13, 14,
15, 16, 17, 20, 21.

**S8. A scan is sealed with no accounts read.** If the accounts cache is missing or unreadable, F1 and F2 are empty,
the figures family is the one price ratio F3, and the scan goes through; the manifest shows "accounts read 0" and
lists F1, F2 as empty, nothing stops. The builder's whole end-to-end test seals its scans in exactly that state.
The rule has a floor for the sector drivers (21.7) and for the feed (a real scan refuses without it), none for
accounts. That needs a line of the rule (a registered check in the sense of 24.7), not a builder's choice. At the
rehearsal: compare "accounts read" and the F cover with 20.11 (175 of 175, 168 of 175 for F2).

**S9. Purchases are read for the calendar month-end, the panel's scan day can be earlier.** `Inputs.feed`,
engine_cli.py lines 129 to 145 (choice 10). The feed counts a 13F filed on or before the calendar month-end. When the
panel's scan day is earlier (a weekend, or a market holiday on which EDGAR is open), a filing made in between is
counted at the desk's scan (scratch/t_inputs.py shows the mechanics). 24.5 says "purchases by the feed's rules for
that scan", so this is inside the rule as written; it should be said in the note and logged with S7.

**S10. "Time of sealing" is the time the run started.** `scan_cmd` line 514, `returns_cmd` line 592: the stamp is
taken before part 1 is computed and long before it can be on origin (24.7: "sealed when it is on the branch ... on
origin"). The limit and 'sealed late' are judged on it. The pushing workflow should stamp or check at the push.

**S11. The test that the periods of a month "join" cannot fail.** `periods_of`, lines 198 to 208: both days it
compares come from the same line of the grid. The return files carry no dates, so the code cannot do better; the
note should say that 24.2's test is a test of the grid, not of the files.

**S12. Small things in the clear manifest and the commands.** `seal no-scan` does not check that the day is a
month-end scan day of the panel or that the desk has started: a mistyped day leaves a permanent stray folder.
`--earlier-try TEXT` goes into the clear manifest as typed, and `decoy_label`, `tool_version`, `round_closed`,
`store_commit` are passed through from the judgment module unchecked (lines 468 to 471): a clear file should take
only fixed forms. 24.14 says the restated returns are looked for "at every run"; the code does it in `returns` only.
desks/drivers.py has no guard around one company's file: one odd file stops the scan (loud, so acceptable; say so).

**S13. The note.** Its hashes for book.py, ledger.py and engine_cli.py are not those of the files (section 1 above).
Choice 13 does not say which half takes the odd company. Choice 21 says the limit uses "the time of writing the
manifest"; it uses the time the run began.

## 3. My rebuild beside the code

scratch/mine.py was written from the rule's text before I opened the builder's modules, and was first checked against
the rule's own numbers (24.15's example; 16.5's -1.03, +0.07, +1.8, +0.87, -1.15; section 6's +3, +2.95, +2.0).

| What (paragraph) | Script | Cases | Mismatches |
|---|---|---|---|
| Combiner: x of level, count and event signals, family scores before and after standardising, the cut, passing-on, combined score, order with ties (5, 6, 16.4, 20.7) | cmp1.py | 1,600 | 0 |
| Worked example of 16.5, section 6's rare event, 16.4's yes/no case | cmp1.py | 9 | 0 |
| Size groups with left-over companies and equal values, n = 1 to 199 (17.1) | cmp1.py | 199 | 0 |
| Halves of the desk (22.15) | cmp1.py | 199 | **100** (MUST 3) |
| A month's return with missing periods, stand-ins and the fill; own month (24.2, 24.3, 24.4) | cmp1.py | 1,800 | 0 |
| List return, size-matched line, excess (17.2) | cmp1.py | 600 | 0 |
| Volatility: own, median, floor, months, the three counts (24.4) | cmp1.py | 889 | 0 |
| Portfolio: N, first scan, keep and fill, weights, cap (7) | cmp1.py | 1,799 | 0 |
| Random books' numbers, the example of 24.15 with its 16 digits | cmp1.py | 302 | 0 |
| Scores handed out inside size groups (18.2) | cmp1.py | 200 | 0 |
| Sealed text of 24.16: lines at a first and a second scan, holdings read from the text, returns from the weights as written | cmp1.py | 640 | 0 |
| Traded value (17.4, 24.17) | cmp1.py | 200 | 0 |
| Figure composites from form values, ranked again as level signals; the lists and directions of 20.2 to 20.8; forms through screens/ver.py on 41 hand-made sets of accounts (20) | cmp2.py | 3,603 | 0 |
| S1, S2, the form S2 used, the sales line, on 400 hand-made accounts (cumulative figures, 52-week year ends, amended and non-dollar entries, entries filed on and after the scan day); 21.7 | cmp2.py | 2,200 | 0 |
| Part 1 of three scans from the raw inputs (see section 1) | t_part1.py | 132 | 0 |
| Ledger: the hash chain by my own walk, every manifest's lines and code hashes, part 2 of three months (company returns, every list's return, line, excess, cost, random books, equal-weight desk, index funds), traded values, later books, clear files, tampering, password change | t_ledger.py | 88 | **4** (MUST 2 twice, S5 twice) |
| A scan not made, the month after it, the next scan; a month with fills; a restated month (24.9, 24.14) | t_flow.py | 20 | **1** (S6) |
| **Total** | | **14,480** | **105** |

On the private copy with the three one-line corrections (scratch/fixed): cmp1.py 0 mismatches, t_ledger.py 2 (S5).
Rounding of N where a quarter of the desk ends in .5 (n = 150 gives 38) is the builder's choice 14; the rule says
"rounded" and no more.

## 4. Time

scratch/t_time.py builds part 1 of the scan 2026-12-31 on a base cache and on seven changed ones, and compares every
sealed content and every manifest line.

| Run | What changed | Part 1 |
|---|---|---|
| T1 | every return of a period that ended after the scan day, +0.37 | unchanged |
| T2 | the period that ends at the entry day after the scan (the month that ends at this scan) | unchanged |
| T3 | the return file of the period that starts at the scan day | unchanged |
| T4 | accounts filed ON the scan day | **changed** (MUST 1) |
| T5, T6 | accounts filed after the scan day, on the entry day | unchanged |
| T7 | control: accounts filed the day before the scan day | changed, as it should |

`Returns(limit = scan day)` refuses both periods that end after the scan day. Part 1 read 24 return files, the last
one of the period 2026-11-13. Company-facts entries filed on the scan day do not reach S1 to S5 (cmp2.py plants one in
half of its 400 companies). A 13F dated after the panel's scan day but inside the calendar month is counted: S9.
(The hashes of the cache files in the manifest follow the files as stored; gzip time stamps move them, contents do
not: not a fault of the engine.)

## 5. The record

Can anything sealed be changed, replaced or left out without the chain showing it? Yes, in these ways
(scratch/t_ledger.py, cases A to H):

| Case | `ledger-check` | `verify_append` |
|---|---|---|
| A a sealed file of an early part changed | found | found |
| B a sealed file of an early part deleted | found | **not found** (MUST 2) |
| C the newest part removed whole | **not found** | **not found** (MUST 2) |
| D the newest manifest rewritten | **not found** (no later link) | found |
| E an early sealed file replaced, all manifests re-hashed, no password | **not found** | found |
| F a part left out, the rest renumbered and re-hashed, no password | **not found** | found |
| G a stray file inside a part | found | not its job |
| H a stray file beside the parts | not found (harmless) | not its job |

So the chain shows an accident, not a deliberate change. What protects the record is the comparison with the tree
before the run and a branch that is never force-pushed: S2. A whole month that was never written is not shown
either: S3.

What the clear files hold. The only clear file in any part is manifest.json. Part 1: hashes (sealed files, code,
registry, CHANGES.md, panel file, return files, feed files, random books' text, the manifest before), the scan day,
time and run, counts (companies, size groups, accounts and files read, names in each list, S2 forms, the three
volatility counts, J cover by half and by industry group), the family weights and what was passed on, which signals
could not be computed and why, which were empty, earlier tries, 'sealed late', and ONE number computed from signals:
the rank correlation of P1n with market value, which 24.13 asks for. Part 2: period days, hashes, counts. I searched
every clear file of a ledger with 4 scans and 3 months for the 41 invented company numbers, their tickers and names:
none. No score, weight or return of a company; the only decimal number is that correlation. The sealed files do not
hold a company number in readable form.
What the command line prints (scratch/t_cli.py, twelve commands, the refusals among them): counts, signal ids, days,
the same correlation, and for an unexpected error the class name only. No company number, ticker or name.

## 6. The registry against the rule

118 entries, 13 weighted, as the rule has them: P1n (P, count, opposite X1n), F1 F2 F3 (F, level), S1 (level, low is
good), S2 (level, high is good), J1 to J7 (J, level, high is good). Starting weights in combine.py: P 40, F 40, J 10,
S 10 (19); P2n recorded. Recorded, as the rule lists them: the yes/no forms P1, P2, P0 with exits X1, X2, X0; the
counts P2n, P0n, X1n, X2n, X0n; the 24-month forms with their counts; N1, N0; F4 to F6; S3 (high), S4 and S5 (low);
the judge's p_beat (JB); the second judge (SJ1 to SJ7); the figures shadow (FS1 to FS7); the name shadow's scores and
business chances (NS1 to NS6); the six live screens' match scores. Every entry has its opposite beside it and each
opposite points back. The composites' forms, directions and minimum counts are those of 20.2 to 20.8, 18 forms, each
once; F1 carries the sha256 of screens/ver.py and it is the file's (20.9).
Not given by the letter of section 4 but covered by 16.2 and 22.14: P0_24 and P0n_24, FS7. Nothing weighted is
beyond the rule; no entry the rule names is missing. Faults: the code hashes of 78 entries (S4). Every function the
entries name exists in the file they name.

## 7. The builder's choices

| No. | Choice | Reading |
|---|---|---|
| 1 | standard deviation with divisor n | inside (it is the only one that gives 16.5's -1.15 and section 6's +2.0) |
| 2 | weights as fractions of 100 | inside (section 6: "+3 at 40 adds 1.2") |
| 3 | no spread: score 0, weight kept | inside (6) |
| 4 | ties: larger company, then lower SEC number | inside (17.4 gives it) |
| 5 | direction field; opposites | inside (1, 4, 16.2) |
| 6 | ids; the `defined` date for 24.6 | inside; the date is typed by hand |
| 7 | code hash kept as added, mismatches counted | inside section 4, but see S4 |
| 8 | J needs frozen texts and the module; 22.15 also for the shadows' signals | first part inside (22.21); second beyond the letter (22.15 speaks of J signals), a plain reading, moves only the shadows' plain books; log it (S7) |
| 9 | the interface to the judgment module; scores 1 to 5, chances 0.02 to 0.98 | bounds inside (22.9); the rest is between the two builders |
| 10 | feed read for the calendar month-end | inside 24.5 as written; see S9 |
| 11 | match scores at a fixed yield | beyond the rule, recorded only; on my data the scores were the same at 2%, 4% and 7% (t_match.py) |
| 12 | month-end scans = panel days after the 15th | inside (24.1) |
| 13 | fewer than 8: one group; halves in 17.1's order | inside; but the code gives the odd company to the wrong half: MUST 3 |
| 14 | N rounded half up; at most N kept; no cap when N x 5% is under 1 | first two: rule silent, plain; third beyond the rule (bites only under 80 companies: OPEN-B) |
| 15 | volatility 1.0 when no company has six months | beyond the rule, harmless |
| 16 | month refused when no company has a return in a period | inside (24.3 gives no number then) |
| 17 | drivers: sales line, dates, tags | inside 21 and 22.3; the positive-sales test for S3, S4 is beyond, recorded only |
| 18 | traded value after a scan without a plain book; random books do not trade | inside (17.4, 18.2) |
| 19 | no clear file but the manifest | inside (24.10, 24.13) |
| 20 | a restated month is computed again by 24.3 | inside (24.14) |
| 21 | limit = last weekday of the next month; stamp | follows 24.7, against the date in 24.8: S1; stamp: S10 |
| 22 | password change beside the old files | inside 24.10, but works once only: S5 |
| 23 | SPY and IWM | inside (24.12: "as far as their returns are on file") |

Choices made and not listed: the entry day as the cut for accounts (against the rule: MUST 1); a missing path is no
change (MUST 2); `seal no-scan` without a look at the panel (S12).

## 8. The test itself

229 checks and 48 of 48 planted faults pass on the copy, with all three MUST faults in it. What it does not test:
- any account. The end-to-end cache returns no accounts; F1 and F2 are never computed from a file there; no check
  plants an account filed on the scan day for the figures family; the entry day is always the scan day plus one;
- removal. Nothing is ever deleted from a ledger; the newest part is never removed or replaced;
- an odd desk (30 companies throughout), so 22.15's odd company is never placed;
- the real input class. `Inputs` (file names of the cache, the feed's file for the month, keys as text) is replaced
  whole by the test's stand-in; I ran it on an invented cache in the real layout (t_inputs.py): it works;
- trading days. The grid has calendar days, weekends included; the time limit is tested on one date only;
- gaps between scans; a second password change; the manifest of a restated part; the command line itself.
Its planted faults are single lines the builder thought of; none touches a date of filing in the figures path.

The three most dangerous faults it would let through, and whether the code has them:
1. Accounts filed on or after the scan day in the figures family (40 to 50 points of the score). **The code has it**
   (MUST 1).
2. A part of the record removed without any check noticing. **The code has it** (MUST 2).
3. An input that is silently empty on real data (no accounts read, or purchase keys that do not meet the desk's),
   with the scan sealed all the same. By reading and by t_inputs.py the keys meet; the engine does seal with no
   accounts (S8). Whether real files are read can only be seen at the rehearsal: read "accounts read", the F cover and
   the number of companies with P1n above zero against 20.11 and the feed's rehearsal (96 of 169) before anything is
   sealed.
After these: the odd company of 22.15 (**the code has it**, MUST 3) and the time limit on real trading days (S1).

## 9. What I did not check

Real data (none was read). desks/judge (not in the copy; the engine was run against stand-ins). The feed's own rules
(checked elsewhere). The workflow file was read, not run; the live SEC fetch in desks/drivers.py was not exercised
(no network). The cryptography of the Sealer was read, not tested. The yearly rule and the reading rule are not
built. Token use: not visible to me.

Scripts, all in /tmp/engine_check/scratch: mine.py and my_s.py (my rebuild), fake.py (invented cache), cmp1.py,
cmp2.py, t_part1.py, t_ledger.py, t_flow.py, t_time.py, t_misc.py, t_cli.py, t_inputs.py, t_match.py; outputs in
results_copy.txt (the copy) and results_fixed.txt (private copy with the three one-line corrections).

## In plain words

The engine computes what the written rule says: I rebuilt its numbers myself in fourteen thousand cases and they
agree. Three single lines are wrong and must be put right before anything real is run: one lets company reports
filed on the scan day into the scores, one lets a piece of the record be removed unnoticed, one puts the middle
company of an odd-sized desk in the wrong half. Beyond that, the code that will guard the record when it is pushed
does not exist yet, and the rule's own text disagrees with itself about the last day the first scan can be made
(28 or 30 January). Those have to be settled before the first scan is sealed, because that scan can never be redone.

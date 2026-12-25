# Check of judge-1.0.0 (judgment round of the desks)

Checker: a model other than the builder's (Fable), 2026-12-25. Copy checked: /tmp/judge_check/repo. Rule:
SYSTEM_REGISTRATION_v1.md sections 22 and 23 (17.1, 24.1 to 24.3 where the code touches them). Invented data only;
no model was called (the test's stub tool); no return of a real company was read, printed or computed; the real
Triage cache was not opened. My scripts and their outputs: /tmp/judge_check/scratch (ref.py = my rebuild of the
rules; check1.py to check4.py with check1.out, check2.out, check3.out).

## 1. Verdict

**APPROVED WITH CORRECTIONS.** In one line: the technical rehearsal may run once M4 is corrected (M1 with it: it is
one line and changes the pack builder's sha256); T008's calls and any live round only after M1 to M4 are corrected
and re-read; T008's scoring cannot run at all before M3 is corrected.

The parts that carry the weight agree with the rule in my rebuilds: carrying, the close, the second-judge sample,
the order of calls, the 80% rule, the decoy pairs and their reading, the fill of 24.3, the business-chance outcomes,
the validity of a run, the sealed store. Four faults do not.

## 2. Findings

### MUST

**M1. A 10-Q newer than the table does not switch the chances off.**
desks/packs.py, `build`, line 309: `ends.append(tenk[4] or None)`. When the 10-Q's discussion is excerpted, the
period end handed to `chance_info` is the 10-K's a second time, never the 10-Q's (`tenq[4]`). Rule 22.5: the newest
quarter of the table must end "on or after the period end of every report excerpted ... A report newer than the
table would give the answer away." The builder's own choice 6 says the 10-Q is compared; the code does not do it.
Case (check1.py, A2): 27 invented companies, a 10-Q with period end 2026-06-27 excerpted while the accounts' newest
quarter is 2026-03-31 (the facts lag the filing): the pack says "Sales chance: asked. / Margin chance: asked." in 27
of 27; the rule says "not asked" in 27 of 27. Correction: `ends.append(tenq[4] or None)`.
Why the test passes: it tests `chance_info` with period ends given by hand (test lines 324 to 339), never the list
that `build` hands over.

**M2. Decoys: 5% rounded to the nearest, not up.**
desks/judge.py, `run_round`, line 516: `k = max(int(DECOY_SHARE * len(af) + 0.5), DECOY_MIN)`. Rule 22.19: "5% of
the full packs judged afresh in the round, rounded up, and at least 4." Cases (check1.py, G): counts 0 to 400 judged
afresh: 144 of 401 differ (first at 81: code 4, rule 5); at 146 judged afresh the code makes 7, the rule 8. A real
round through the stub with 90 invented companies (check3.py): 87 judged afresh, decoys made 4, the rule gives 5.
Correction: `math.ceil`. Why the test passes: 44 invented companies never leave the minimum of 4.

**M3. Scan days are named by the calendar; the panel names them by the last trading day.**
desks/judge.py `month_end`, `is_month_end` (86 to 96), `carry_window` (420), `drift_line` (781), `run_round` (487);
desks/judge_score.py `nominal_days` (85 to 97), `read_period`, `t008_allowed` (181 to 184), `window_returns` (130).
The code takes a month-end scan day to be the calendar's last day and a mid-month scan to be the 15th. In the copy,
triage/panel.py `scan_grid` (155 to 169) names every panel file and return file by `d`, "the last trading day on or
before" the nominal date. Rules 22.11, 23.5 and 24.1 speak of "the panel's month-end scan days". Consequences:
- T008 can never be scored. Of the twelve period files it asks for, three carry the name of a Saturday or Sunday
  (2026-08-15, 2026-10-31, 2026-11-15; check1.py, K); `t008_allowed` then refuses for good ("not all on file"). A
  refusal is the safe side, but the test is dead as built.
- From the second scan on. 2027-01-31 is a Sunday (the registration's 24.8 says so itself). `round --scan
  2027-01-29` is refused ("a round is made for a month-end scan day only"); `round --scan 2027-01-31` finds no panel
  file, so an empty desk, and then M4. `carry_window("2027-02-26")` looks into the folders 2027-02-28, 2027-01-31,
  ..., 2026-10-31: outputs kept under the panel's days are not found, and the engine, which asks by the panel's day,
  gets nothing. In 2027 this hits January, February, May, July and October.
- Not touched: the rehearsal and T008's calls (2026-06-30 is a Tuesday) and the first live round (2026-12-31 is a
  Thursday).
Correction: take the scan days from the panel (the last panel scan day in each calendar month; the panel's own list
of days for the periods) and keep counting months by the calendar (`midx` already does). Limit of this finding: I
read the panel's code, not the real cache (24.6 and the brief keep me out of it). One listing of file names by the
lead settles it.
Why the test passes: it names its invented return files with the code's own `nominal_days`.

**M4. Packs are sealed once, and nothing guards the moment.**
desks/judge.py, `round_packs` (232 to 255), reached from `run_round` (499 to 501), `run_rehearsal` (872 to 874),
`run_t008_calls` (937 to 938) and the command `packs`. `PK.desk(scan)` gives an empty list when the panel has no
file of that day (`panel.load(scan) or {}`): the Triage cache was not restored, the scan has not settled yet (the
panel of 2026-12-31 is on file from about 2027-01-04), or the day is wrong (M3). `round_packs` then seals a
packs.bin with no company, and the store is append-only. Case (check2.py, J): a round started with an empty desk
seals 0 packs; started again with the true desk of 44 it still has 0 packs and makes 0 calls. That scan has no
judgment for good (J's weight passes to figures), and the same holds for the rehearsal and for T008 under their
own store folders. Second half of the same fault: a round can be started before its scan day is over (case: a round
for 2027-06-30 started with the clock at 2027-06-01 makes its calls, no refusal); its packs then lack every later
filing "filed before the scan day" (22.2) and cannot be rebuilt.
Correction: before packs are built, refuse (and write nothing) when the clock (UTC) is not after the scan day, when
the panel has no file of the scan, or when the desk is under a floor (the engine's check 24.21 uses half of the last
scan's count, 82 at the first scan).

### SHOULD

S1. desks/judge_score.py `resolve_chances` 72 to 80 (22.17): the two business chances resolve together or not at
    all. Case (check4.py): sales growth of the next quarter on file, the margin of the same quarter a year earlier
    not on file: both come back "unresolved"; the sales chance should be scored.
S2. desks/judge_score.py `t008_report` 525 to 533 and the "a." lines (23.8): the memory-check line prints a
    correlation with its interval whatever the number of companies. Case (check4.py): a desk of 14 prints
    "n 14, rank correlation -0.11 [-0.52, +0.38]". Not reachable with 175 companies; the rule is absolute.
S3. The refusal of 23.4. (a) desks/judge_cli.py line 56: `--today` lets the caller name the day, so "2027-01-31 has
    come" can be said from the command line (the workflow passes none): remove the argument or keep it for tests
    only. (b) judge_score.py 178: "sealed" is the existence of a folder ledger/hardtech/2026-12-31/part1; an empty
    folder passes (check2.py): ask for its manifest. (c) LATE_DAY 2027-01-31 follows 23.4's words; 24.8 as corrected
    in v1.7 ends the first scan before 2027-01-29: the lead should say which day holds for T008. (d) "The periods
    join" is checked as "the files exist" (choice 25); the files hold no entry days, so the report should say that
    joining was not checked, or read the grid.
S4. 23.4 order: the scoring code's sha256 is printed when the calls are made (judge_cli `t008`) and kept nowhere;
    the scoring run prints its own and compares nothing. Keep it in the store at the first call, print "same" or
    "changed" at scoring.
S5. .github/workflows/desk_judge_dry.yml, step "Run the step": the output passes through `tail -n 80`. The T008
    report has 78 lines and one head line on invented data (79): one warning on stderr and the registered opening
    sentences of 23.9 fall off the published status. judge_out/status.md holds the whole text and is published
    nowhere: publish that file.
S6. Same workflow, the store push: never forced (good), but the engine's workflow pushes the same branch (the close
    record). Two runs at once: the later push is refused and its sealed replies are lost with the runner; the next
    start asks the model again and gets other replies. One concurrency group for both workflows, or fetch and
    rebase before the push (a file is written once, so nothing collides).
S7. desks/packs.py `quote_found` 345 to 355 (22.10 "word for word"): a plain substring. A quote that starts or ends
    inside a word is found (222 of 4,000 cases against a whole-word reading; e.g. 'tical power module switch'); an
    excerpt's heading, and a stretch running from one excerpt into the next, are "under Report excerpts" too (a
    quote made of the heading 'Business (opening), 10-K, period ended 2025-12-31' is found). Match on word
    boundaries inside one excerpt's body.
S8. T008 decoys (23.3 "20 of them, so that a first reading exists"): exactly 20 are called; one decoy left invalid
    after three tries and there is no reading at all (check4.py prints that line). For the lead or the referee.
S9. desks/judge_cli.py line 109: the scoring run forms the desk again from the panel (`PK.desk(stand)`), not from
    the rows sealed with the packs. If the panel file of the stand was rebuilt in between, desk and packs differ
    silently. Compare the SEC numbers with packs.bin and refuse on a difference.
S10. desks/ai.py `check_run` 142 to 144: a model id reported with a suffix ("claude-opus-5-5[1m]", a dated id), or
    a run without modelUsage, stops the round (check2.py, N). The safe side; the rehearsal will show it at its
    first call. Decide the comparison then, and log it.
S11. For the merge (known to the lead): `outputs_in_use` gives no `round_companies`; the close record is written
    into the local store only, so the engine's workflow must push the store even when its run fails later, or a
    later try reads outputs made after the close (22.11).

## 3. The pack (22.2 to 22.6)

Built 44 packs from invented filings (check1.py, A): 41 full, 3 name only. Scan day in a pack: 0. A date on or after
the scan day in a pack: 0. A price, market value or rank word in the built parts: 0. The three lines the same in
the three packs: all. The header takes the name in force on the scan day (the renamed company shows its old name
at 2026-06-30). The cut is strict: with the scan day set to a 10-Q's filing day the pack still shows the quarter
before; one day later the new one. 20 packs rebuilt 20 days later with no filing between: 20 the same, 0 changed.
The account measures of the 'Other' line take no market value (screens/ver.py `account_measures`; read). The copied
quarter functions and the text reader are the pilot's line for line (comparison of the parsed code: durations,
qval, year_before, quarters, section, first_words, competition identical; html_text also accepts text), with the
reader's start and end patterns changed as the note says (R1 to R3).
When are the chances asked: by `chance_info`, which is right for the period ends it is given; `build` gives it the
wrong one (M1). The day is named to the model only by {TODAY} in the brief = the scan day; the pack never holds it.
A report's own text may speak of prices; no script can help that.
Not checked: the reader on real filings (how many business sections it finds); section 2's desk rule against its
text.

## 4. The runs (22.8, 22.9)

38 hand-made cases (check2.py, N), all as the rule says. A tool or a server in the start record stops the round. A
missing tool list, two assistant turns, num_turns 2, a tool-use block, an error, another subtype: invalid. Another
main model stops the round. Text before the object, two objects, a fence followed by a sentence, an array: invalid.
Scores 0, 6, 3.0, true, "3": invalid. Chances 0.019, 0.981, NaN, true, "0.5", null though asked: invalid; 0.02 and
0.98 valid. A chance not asked is not read (kept as None). A missing key: invalid. `outside` not "none": used.
What reaches the tool (stub in dump mode, with six invented secrets in the caller's environment): PATH, HOME, the
OAuth token, LC_CTYPE (Python's own) and the stub's folder variable; none of the secrets; an empty new folder; a
new home outside the repository. The command is macro/forecasts/ai.py's, argument for argument, with effort medium.
A round under a cap of 37 calls a start (check2.py, M): 4 starts, 143 calls, no (seat, pack) with two valid outputs,
0 new calls at a further start. Unparseable replies: three tries each, 0 more at the next start. A listed tool or
another model: the round stops, no valid output. Without frozen texts the round and T008's calls are refused.
Not checked: the real tool's record format (it rests on macro/forecasts/ai.py's precedent; the rehearsal tests it).

## 5. Rebuilds (ref.py, written from the rule's text after seeing only the list of function names)

| Rule | Cases | Mismatches |
|---|---|---|
| Quote rule 22.10, read as a substring | 4,000 | 0 |
| Quote rule, read as whole words | 4,000 | 222 (S7) |
| Second-judge sample 22.12 | 3,000 | 0 (share picked 0.201) |
| Order of calls 22.11, rehearsal order 22.21 | 3,000 companies | 0 |
| Carrying 22.13 with the close of 22.11 | 3,000 | 0 |
| 80% rule with size halves 22.15 (each half counts all its companies) | 4,000 | 41, all desks of one company (my rebuild refuses an empty half; 20,000 more cases: 209, all of that kind) |
| Latest close 22.11 | 36 month-ends | 0 |
| Decoy count 22.19 | 401 | 144 (M2) |
| Decoy pairs 22.19 | 2,000 | 0 |
| Reading points 20, 40, 80, then every 40 | 600 | 0 |
| Decoy reading: a, b, flag | 300 | 0 |

The close: written at the first start of the part-1 run; a later call returns the same time; a first start after
the tenth day gives the end of the tenth day; after the close `run_round` makes 0 calls. The decoy text is the
donor's full pack with the true header and nothing else changed (checked on text). A reading is made from the
first n valid decoys in order of run end, and kept once.
Read, not rebuilt: the drift line 22.18, the label state, the resampled intervals.

## 6. Outcomes and T008 (22.17, 23)

| What | Cases | Mismatches |
|---|---|---|
| Size groups 17.1 | desks of 1 to 119 | 0 |
| Six-month return with the fill of 24.3 (missing, stand-in, a whole group empty) and the excess of 23.5 | 4,052 values | 0 |
| Business-chance outcomes against my own figures | 82 | 0 |
| Figures of the T008 report (b; c for three seats; judge's p_beat; J family against the excess; memory check) | 23 | 0 |

Timing of a business chance: the 10-Q is filed 2026-08-05; state "pending" on 2026-08-30, "resolved" on
2026-08-31; with no later quarter "pending" six scans on, "unresolved" seven scans on.
Refusals of 23.4 (check2.py, T): no part 1 and 2027-01-15 or 2027-01-30: refused; 2027-01-31: allowed; a period
file missing: refused; a second scoring without a reason: refused; calls before the texts are frozen: refused.
Weak points: S3. The opening is 23.9 word for word. No company name, ticker or SEC number in the 78 lines. 22
lines say "fewer than 20". A model that fails the memory check has its lines under "set aside".
Not rebuilt: the plain books and their place among the random books (line e), the composites of section 20, the
"taken out" line of d.

## 7. What is shown

Stores after a round and after T008 (144 and 202 files): no file holds a company name, a ticker, an SEC number or
a score word in clear, in its content or in its name. Writing over a file is refused; a wrong password fails; no
password is refused. The round status (10 lines) and the hashes block for the manifest name no company. The
date-probe reply is printed in clear, cut at 80 characters: a model's free text, with no pack behind it.

## 8. The builder's choices

Inside the rule: 1, 2 (not compared with section 2's text), 3, 4, 5, 7, 8, 10, 11, 12, 14, 16, 18, 19 (my rebuild
agrees), 20, 21, 22, 23, 24, 26 (the literal reading), 28, 29, 30, 31.
Beyond the rule, reasonable, to be logged in CHANGES.md: 9 (a document the SEC does not serve: name pack only, for
good; count them in the status), 15 ("judged afresh" counts packs whose three judge runs were all invalid: they add
to the 5% and get a second judge), 17 (a decoy without a judge total is left out of the reading; n is printed),
27 (random books of line e from the numbers of 24.15; "highest numbers" not compared with 18.2).
Against the rule: 6 as coded (M1; as written it is inside), 13 at the edge (S7), 25 (weaker than "join", and the
names are wrong: M3, S3d).

## 9. The test itself

290 checks pass (`--no-mutants`). What it does not test, and whether the code has the fault:
1. What `build` hands to `chance_info`: the fault is there (M1).
2. Anything that depends on the size of the desk or on real file names: the decoy count above the minimum (M2,
   there), scan days that are not the calendar's (M3, there), an empty or early start (M4, there).
3. The numbers of the T008 report: the test checks its form and its refusals; I rebuilt 23 figures, 0 differ; the
   plain books are tested by nobody.
Two of the four MUSTs (M1, M2) look like one-line slips of the kind a planted defect would be; M3 and M4 are faults
of design. I cannot say which other line, if any, was planted.

## 10. What I ran, what I did not reach

Ran: tests/desk_judge_smoke.py once, whole (scratch/smoke_full.log): 290 checks passed; the builder's planted
faults 70 of 70 caught (secfacts 5, packs 16, ai 11, judge 23, judge_score 14, judge_cli 1); "DESK JUDGE SMOKE OK",
1,119 s. So the test is sound for the faults its builder thought of, and M1 to M4 pass it. check1.py to check4.py
as described. The copy was not changed. About 50 tool calls; I cannot see my token use.
Not reached: the engine side; the real tool; real filings; the real panel's file names (M3 rests on the code); the
plain books, the composites and the intervals; the workflow in a runner.

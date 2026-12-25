# Addendum to REFEREE_V1.5.md: sections 20 to 23 brought into line with section 24 (2026-12-25)

Read: /tmp/v15_referee/SECTION_24_AS_RULED.md, 24.1 to 24.14. Checked: every paragraph of sections 20 to 23 that
speaks of scans, months, returns, sealing, the ledger or the first scan. Seven paragraphs change. They are given in
full below and replace the same numbers in part 7 of the note. Everything else in the note stands as written.

What clashed, in short:
- 22.11 tied the round's close to "the scan's ledger rows" and gave it 10 days. 24.7 gives a scan until the next
  month-end scan day and only marks it 'sealed late' after 10 days.
- 24.7 makes part 1 by one run. A round takes several workflow runs. The two had to be told apart.
- 22.23 put outputs "in the ledger when the round closes". By 24.7 and 24.11 the scan's run seals them later.
- 22.17 and 23.5 had their own rule for a company without a return. 24.2 and 24.3 now say what a return is.
- 23.5 said OPEN-L "is still open". Section 24 closes it.
- 24.6 lets nobody who settles a scan's code read or add up a return that ended after its scan day until the scan
  is sealed. T008's window ends on the entry day after 2026-12-31, so its scoring run has to wait for that scan.
- 24.8 says the first scan's code is finished in January. 20.9 put the registry file before the first scan.
- 24.5 lets only models whose knowledge ends before the scan day run for a scan. T008's stand must not be read as
  a scan of the desk.

## 1. Paragraph 22.11, corrected

22.11 Rounds. There is one round for each month-end scan day of the desk (24.1). A round only makes seat outputs
and puts them into the store (22.23). It is not the run of 24.7. It comes before that run, and it may take several
workflow runs (22.22). Calls are made in this order of seats: judge, name-only shadow, figures-only shadow, second
judge, decoys. Inside a seat the companies come in the order of sha256("order|" + scan + "|" + SEC number). That
order does not know size. The round closes when the run that makes part 1 of the scan first starts (24.7), and at
the latest at the end of the tenth day after the scan day (UTC). After the close the round makes no more calls. An
output whose run ended after the close is not used for that scan. It can be in use from the next scan on (22.13).
The run that makes part 1 reads the outputs as they stood at the close. A later try of that run reads the same
outputs. So a scan that is sealed late (24.7, 24.8) still takes only replies made in its first ten days. The
reason: a figure can be computed again from the files of the scan day, and a model's reply cannot. Where this
section counts scans or rounds, it counts the panel's month-end scan days by the calendar, whether a scan was made
or not (24.9).

Why this close. The outputs must be fixed before the one run of 24.7 reads them, so the start of that run closes
the round in any case. The tenth day is kept as a latest time of the round's own, for three reasons. A reply cannot
be made again and checked, as a figure can, so the time in which replies may be made for a scan should not grow
with the delay of the scan. The round then never is the cause of a scan marked 'sealed late': it uses the same ten
days as 24.7. And the lead has no choice to wait for the judge beyond a fixed day. The price: if the round's code
or the frozen texts are not ready by 2027-01-10, no J signal can be computed at the first scan, and its 10 points
pass to figures for January (section 5). That is a rule, not a fault.

## 2. Other paragraphs that change, each in full

20.9 Registry. This section is the list that section 4 asks for. It must be on origin/main before the scan day of
the desk's first scan (24.6). The entries themselves go into desks/registry.json, with the sha256 of screens/ver.py,
before part 1 of that scan is sealed (24.7). A changed list of forms, a changed direction or a changed form of the
engine is a new id (section 4).

22.17 Outcomes, by script. An output is scored once, however many scans it was in use.
- p_accel and p_margin are scored when the quarter after the pack's newest quarter is in accounts filed before a
  later scan day. Sales chance: yes when that quarter's growth on a year earlier is higher than the growth the pack
  showed for its newest quarter. Margin chance: yes when that quarter's operating margin is higher than the operating
  margin of the same quarter a year earlier, both as filed by then. If the quarter is not on file seven scans after
  the output's scan, the chance is unresolved, and it is counted as such.
- p_beat. The window is the six months that start at the output's scan day and at the five month-end scan days
  after it (24.1): as a rule twelve periods, which must join as 24.2 says. A company's return for the window is the
  product of (1 + period return) over the periods, minus 1. A period without a return of the company's own is
  filled as 24.3 says, with the size groups that 17.1 gives on the output's scan day, kept for the whole window.
  The outcome is yes when the stock's return is above the median of the desk's companies of that scan day. It is
  scored in the yearly note, and never before the scan at which the sixth month ends is sealed or can no longer be
  made (24.6, 24.7, 24.9). The note says how many outcomes rest on a filled period. The judge's p_beat is recorded
  only.
- For each seat the yearly note prints the rank correlation of each chance with its outcome, and the Brier score
  (the mean squared miss of the chances) beside that of a constant at the rate that happened. These records move
  nothing.

22.23 Sealing. Outputs name companies and the repository is public. So no output is ever written in clear (section
3, 24.10).
- The store. Every output is put, as it is made, into a store on a branch of its own, sealed with the site password
  and append-only. Each output is kept with the hashes of its pack, brief and system text, its model, the tool's
  version and the time its run ended. Decoy outputs stay in the store, and the decoy reading is made from it. So do
  the outputs of the rehearsal and of T008: nothing of them enters the ledger. All of these are made from filings
  and accounts. No return is read for them, so the rule of 24.6 is kept.
- The ledger. The run that makes part 1 of a scan (24.7) takes from the store the outputs in use at that scan
  (22.13) and seals them in part 1, as 24.11 says. Beside what 24.11 lists, part 1 seals two things that these
  sections ask for: with every seat output the hash of its system text and the tool's version, and the form of S2
  that each company used (21.4).
- The manifest. Beside the lines of 24.13, the clear manifest of part 1 carries the lines that section 22 names.
  For each J signal: the number of companies with a value in each size half and in each industry group (22.15).
  The number of outputs whose `outside` is not "none" (22.9). The sha256 of the pack builder and the tool's version
  (22.6, 22.8). The commit of the store that the run read, and the time the round closed (22.11). The decoy label
  of 22.19 while it is on. These are counts, hashes, times and two short texts. None names a company or holds a
  score.

23.2 Stand and window. The stand is the panel's scan day 2026-06-30, with the companies that the desk rule of
section 2 gives on that day (175). It is not a scan of the desk in the sense of section 24: the desk's first scan is
that of 24.8, and nothing of T008 enters the ledger. Packs as known then, built as 22.2 to 22.6 say. {TODAY} is
2026-06-30. The rule of 24.5 on models is a rule for scans. Here the memory check does that work (23.6). The window
is the six months that start at the scan days from 2026-06-30 to 2026-11-30 (24.1). Its returns run from the entry
day after 2026-06-30 to the entry day after 2026-12-31. That is six months, as the brief asks and as 22.17 scores
p_beat.

23.4 Order of work. The rehearsal (22.21). The texts are frozen. The scoring code is committed and its sha256
printed. The calls are made. The outputs are put into the store (22.23) and the sha256 of the sealed set is
printed. Then the scoring run reads outcomes. It waits for two things. The return periods of 23.5 must be on file.
And the desk's scan of 2026-12-31 must be out of the way: its part 1 is sealed, or the day 2027-01-31 has come
without it and the scan is never made (24.7, 24.9). The reason is 24.6. The window's last period ends on the entry
day after 2026-12-31, and nobody who settles that scan's code may read or add up such a return before the scan is
sealed. The scoring run is made once. A repeat after a fault is logged.

23.5 Returns and excess. T008 reads returns as 22.17 does for p_beat, with the stand in place of the output's scan
day. The periods are the twelve that start at the panel's scan days from 2026-06-30 up to, and not including,
2026-12-31. They must join as 24.2 says. A period without a return of the company's own is filled as 24.3 says,
with the size groups of the stand (17.1) for the whole window. The report prints how many companies have a filled
period. A company's excess is its return minus the mean return of the companies of its size group. This is T008's
own plain form. It is not the line of 17.2: that line is formed month by month for a list, with the size groups of
each scan, and T008 has one stand and reads the companies one by one.

Small edits outside sections 20 to 23:
- The three edits at the head of part 7 become two. The title line is that of the last version registered on the
  day (v1.6 if section 24 goes in with it). OPEN-F and OPEN-S change as the note says. The edit to the OPEN-L row is
  dropped: section 24 closes OPEN-L, 24.7 fixes when a scan is sealed, and the store of seat outputs is now in
  22.23.
- The row for CHANGES.md: in the referee's cell, after "REFEREE_V1.5.md, approved with corrections M1-M16", add
  "and REFEREE_V1.5_ADDENDUM.md (seven paragraphs brought into line with section 24 before registration)". Nothing
  else in the row changes.
- Annex A (the three texts): no change.

Checked and left as they are: 20.1, 21.1, 21.2, 21.4, 21.7, 22.2, 22.7, 22.13, 22.15, 22.18, 22.19, 22.21, 22.22,
22.26, 23.3, 23.6 to 23.11. Three notes on them. 22.13, 22.17 and 22.18 count scans and rounds: the last sentence
of 22.11 now says how. 22.22 speaks of several workflow runs of a round: 22.11 now says that a round is not the run
of 24.7. 23.7 d and e say "and a return": with the fill every company has one, so the words are empty and harmless.

## 3. Ruling and count

Unchanged: approved with corrections M1 to M16, and the running count stays 1. M5 and M12 are read with this
addendum. M16's deadline is now the rule of 24.6: sections 20 to 23 must be on origin/main before the scan day
2026-12-31. If they are not, there is no scan on that day, the desk starts at the first month-end scan day they do
precede (24.8), and the count still stays 1.

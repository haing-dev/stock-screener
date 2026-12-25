# Referee's addendum to REFEREE_OPEN_W_R.md: the runner's status file (2026-12-25)

**The fact, as the lead reports it.** Between the queuing of the report job (2026-12-25 01:54 UTC) and now, the
lead staged one file of the runner, twice: the one-line status file runner_status.txt. Its whole content was
"running eq_wf_v1 since 2026-12-24 19:01" at about 02:02 UTC and "idle, last check 2026-12-24 19:20" at about
02:20 UTC. Nothing else of the runner was staged after 01:54: not the result file, not the log, not a listing of
the results folder. I cannot check this from my folder; I take it as stated.

**Ruling.** The ruling on timing stands: closing OPEN-W and OPEN-R is not a change after a result, and the count
stays 1. The two lines say that the job ran and that the runner is idle; they hold no line and no figure of the
report and do not even say whether the job succeeded, so nothing in them could bend a rule. My note (section 1,
point 5) asked that a staging of the status file be put on the record with what it showed; my draft of 17.0 and
of the row stated the opposite as fact and would have been untrue. Both are corrected below. From now until the
commit, no file of the runner is staged at all, the status file included: the state of the job can wait, and
"nothing was staged after the ruling" is a sentence that is simple to keep true. If that is not kept, 17.0 and
the row must be corrected again before they are committed.

The main note has been brought in line (its 17.0, its row, section 1 point 5). Use the texts below.

## 17.0, corrected (replaces 17.0 in "The text to register")

```
17.0 Timing, said plainly. Sections 17 and 18 close OPEN-W and OPEN-R before any live month exists and before the
forward purchase study's report was read (16.10). The report job was queued on the user's PC on 2026-12-25 01:54
UTC, before these sections were written, because the PC was awake then. So the result file may already have
existed when this text was committed. Between the queuing and the commit the lead staged one file of the runner,
twice: its one-line status file, runner_status.txt. At about 02:02 UTC it read "running eq_wf_v1 since 2026-12-24
19:01" and at about 02:20 UTC it read "idle, last check 2026-12-24 19:20" (the PC's own clock). That was its
whole content. It says that the job had started and that the runner was idle again. It does not say whether the
job succeeded, and it holds no line and no figure of the report. No other file of the runner was staged between
the queuing and the commit: not the result file, not the log, not a listing of the results folder. From the
referee's ruling on this point to the commit, no file of the runner was staged at all, the status file included.
Neither the lead nor any agent had opened or read the result file, and no figure of the study was known to the
lead or to the referee. That rests on the lead's word. What can be checked are times: the time of the commit that
first holds this text, the result file's own time, and the time and sha256 of the file at its first staging. They
are written into the study's result note. Closed this way, the two items are not a change after a result. Had any
line of the report been read first, the closing would count and would need the user's yes.
```

## CHANGES.md row, corrected (replaces the row in "The text to register")

```
| 2026-12-25 | 1 | SYSTEM_REGISTRATION v1.3 -> v1.4: OPEN-W closed (section 17: size groups of 8, the size-matched line, the yearly weight rule) and OPEN-R closed (section 18: the two deciding comparisons, labels, what a label does, the lean to large companies). Closed before any live month and before the forward purchase study's report was read, so NOT a change after a result: the count stays 1. SAID PLAINLY: the study's report job was queued on the user's PC on 2026-12-25 01:54 UTC, before these rules were written, so the result file may have existed when they were committed. STAGED between the queuing and the commit: one file of the runner, twice, its one-line status file runner_status.txt, which read "running eq_wf_v1 since 2026-12-24 19:01" at about 02:02 UTC and "idle, last check 2026-12-24 19:20" at about 02:20 UTC (PC clock); it does not say whether the job succeeded and holds no line or figure of the report. NOT STAGED before the commit: the result file, the runner's log, a listing of the results folder, or any other file of the runner; from the referee's ruling on this point to the commit, no file of the runner at all. The result file had not been opened or read by the lead or any agent, and no figure of it was known to the lead or the referee; that rests on the lead's word; the commit's time, the file's time and the file's sha256 at its first staging are in the study's result note. SEEN: nothing beyond the two status lines above and what the row of 2026-12-24 (count 1) lists. Simulations on invented data only | REFEREE_OPEN_W_R.md, approved with corrections M1-M11 (the referee replaced size thirds by size groups of 8 and the fresh deal at every scan by fixed random numbers), and REFEREE_ADDENDUM.md (the status file); not counted | not needed (open items closed before the study's report was read and before any live month); told |
```

## One more thing the lead should know

After the note was first written to disk I made small corrections to it, unrelated to this point. One of them is
inside the text to register: 18.7, first bullet, now reads "at its first reading in 0 to 2%" (it read "in about
1%"; my desk runs gave 0 to 2.4%). The others are in my own sections (the limits bind for one better family after
some 50 years, not 28; the wording on the floor; which t each table uses). Take the text to register from the
file as it stands now, not from an earlier read.

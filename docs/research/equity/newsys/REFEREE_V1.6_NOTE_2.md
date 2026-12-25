# Referee's note 2 on section 24: three points of the engine's checker (2026-12-25)

The referee of section 24, on three points the engine's checker raised. I had: section 24 as I wrote it (the lead
says it is registered so, v1.6, commit 76c4e3310205), the registration up to section 19, the cover status, and the
lead's message. I have not seen: PURCHASE_FEED_SPEC_v1.md (I rule on the two sentences the lead quotes from it),
sections 20 to 23 and 25, the engine's code, the checker's own note. Alone, no network, nothing committed, nothing
on the user's PC. Calendar facts are from my own script (scratch/v16/note2/cal.py and cal_output.txt); it reads no
data of the project.

## Rulings

**1. The date. 24.7 holds: the limit is the next month-end scan day, Friday 2027-01-29, and part 1 must be sealed
before it begins (00:00 UTC). The "2027-01-31" in 24.8 was my error.** I took the end of the calendar month for
the scan day; it is a Sunday. 24.7 states the rule, 24.8 only applied it to the first scan with a wrong date, and
where the two disagree the rule holds. The stricter day is also the one the rule is for: on the next scan day
the month is over but for one night. What the code may use: the calendar, by a fixed rule (24.19). It is the
last day from Monday to Friday of the next calendar month, moved back one such day when that day is Good Friday
or Memorial Day. Those are the only two scheduled closures of the exchange that can fall on a month's last
weekday. The builder's rule (the last weekday, no more) gives the same day for January 2027, so the code's
behaviour there is right: no part 1 from 29 January 00:00 UTC, the "no scan" manifest from then on. It is wrong
by one to three days in such months as May 2027 (Monday 31 May is Memorial Day; the scan day is Friday 28 May),
then March 2029, May 2032, May 2038, March 2040. The limit is the calendar's day even if the exchange closes
without notice: a limit has to be known in advance.

**2. Purchases. The present reading is the registered one. It stands. Nothing changes, so nothing is counted.**
24.5 gives purchases "by the feed's rules for that scan", and the feed's rule, as quoted, fixes its scan date t
as the calendar month-end and takes filings dated on or before t. I wrote 24.5 that way so that section 24 would
not redefine purchases; the general opening of 24.5 ("what was known on its scan day") does not override the
item that names the feed. It is also the sounder reading: the study's holding months are calendar months (4a);
no market trades between D and t, so a filing dated in between can carry no price that the scan has not seen;
and it is public before the book's entry day. To run the feed for D would change which filings count. That would
be a counted change that touches purchases, with a referee's note first, and I see no reason for it. How much it
matters: from 2027 to 2045 a weekday lies between D and t at five month-ends. Three are Memorial Day, a federal
holiday. Two are Good Friday (2029-03-30, 2040-03-30). 24.20 writes the reading down so that nobody "repairs" it
later, makes the manifest show the two days and the number of such filings, and adds a guard: if a trading day
ever lies between D and t, the run does not seal.

**3. A run with nothing read. Yes: a run refuses to seal and is a failed try when a registered check of its
inputs fails. 24.21 gives the checks and the numbers.** 24.7 already says that a run is repeated "when a
registered check failed"; no check had been listed. The checks count what was read (files there, complete,
covering the desk) before any score is computed, so a refusal cannot depend on what the scan shows. The numbers:
four fifths of the desk's companies for accounts, company-facts files, own volatility and (part 2) own returns;
half of the last scan's company count for the panel. The cover check found 100%, 100% and 97 to 98%, so a store
that was not read fails by a wide margin and the desk's own changes do not. Two things in the builder's test do
not agree with the registration as it stands and must go. Section 5 passes weight TO figures; it has no rule for
passing the figures family's own weight on, and 24.6 says "Without the figures family there is no scan". And an
input that exists and was not read is not section 5's "cannot be computed", which is for inputs that "do not
exist yet". One consequence, said plainly: a scan is not sealed without the feed's complete output. For the
first scan that means feed-1.3.1 must have run for 2026-12-31 before 29 January, or there is no first scan.

## Does any of it count under section 12?

**No. The count stays 1. No user's yes is needed. She is told.** All of it must be on origin/main before
2026-12-31 (24.6).
- Point 1 replaces a printed date, not a rule: 24.7 is unchanged and 24.19 completes it. No result bears on a
  sealing day, and the correction takes two days from the lead's time.
- Point 2 changes nothing.
- Point 3 completes 24.7's "registered check" before any scan exists and treats every input alike. Its one
  sentence on purchases (no scan without the feed's output) changes no signal, no weight and no filing that
  counts. I hold it to be the registered reading: 4a says the picker count "can be computed from the first live
  month", and section 5's state is for inputs that do not exist yet. If the lead holds the other reading to be
  the registered one (the feed missing, 40 points passed to figures), then choosing between the two after the
  study's report is a counted change that touches purchases, and it goes to the user. I do not think so.

## Check before pasting

- The two sentences of the feed's spec as quoted (t is the calendar month-end; filings dated on or before t).
- 24.21 (d) against the feed's own rule of "complete", and against anything the feed's spec says a scan does
  when the feed is not complete. 24.21 (f) against section 22; strike (f) if section 22 already has it.
- 24.19 against 22's "tenth day" rule: they are different limits and both hold.

## The text to register

24.8 replaces the registered 24.8. 24.19 to 24.21 are new. Nothing else in section 24 changes.

```
24.8 The first scan. The hard-technology desk's first scan is 2026-12-31 and its first month is January 2027,
if 24.6 holds for that scan day and part 1 is sealed within the time limit of 24.7: before Friday 2027-01-29,
00:00 UTC, the next month-end scan day (24.19). If not, the desk starts with the first month-end scan for which
both hold. Corrected on 2026-12-25, before any scan: this paragraph first said "before 2027-01-31". That is the
last day of the calendar month, a Sunday, and not a scan day; the rule of 24.7 was meant and holds. Said
plainly: the code for the first scan is finished in January, so that scan is sealed late, when part of
January's prices are public. What keeps it honest is 24.5 to 24.7: every definition was registered before the
scan day; the scan reads nothing later than the scan day; it is made by one run; those who finish the code do
not look at the desk's January returns; the scan is marked, and every reading shows the record with and without
it.

24.19 The time limit, to the day (completes 24.7). The limit of 24.7 is the next month-end scan day. The panel
does not hold that day yet when the limit has to be applied, so the day is taken from the calendar: the last
day from Monday to Friday of the calendar month after the scan day's month; when that day is Good Friday or the
last Monday of May (Memorial Day), the day from Monday to Friday before it. Part 1 is in time when the run
reads its clock before 00:00 UTC of that day, just before it pushes. From 00:00 UTC of that day a run writes no
part 1; it writes the manifest of 24.9 that says there is no scan. For the scan of 2026-12-31 the day is Friday
2027-01-29. For the scan of 2027-04-30 it is Friday 2027-05-28, because Monday 31 May is Memorial Day. If the
exchange closes without notice on the calendar's day, the limit does not move. If the panel later holds its
month-end scan of that month on another day, the next manifest says so, and what was done stands.

24.20 Purchases and the scan day (how 24.5 is read; nothing changes). The feed's scan date t is the last day of
the calendar month. The desk's scan day D is the panel's month-end scan day of that month, a trading day, so t
is D or a later day. "Purchases by the feed's rules for that scan" (24.5) means the feed's output for t, and
the feed's run for t uses the filings with a filing date on or before t (PURCHASE_FEED_SPEC_v1.md). So a filing
dated after D and on or before t counts at the scan of D. It is the one input of part 1 that may be dated after
the scan day. It is registered so and stays so. The study's holding months are calendar months (4a). Every such
filing is public before the book's entry day, which is after t. And to run the feed for D instead would change
which purchases count. It matters only where a day on which the SEC takes filings lies between D and t. The
known case is a Good Friday at a month's end: the next two are 2029-03-30 and 2040-03-30. The manifest of part
1 gives D, t and the entry day and, when t is later than D, the number of filings dated after D behind the
purchases that run for the desk's companies at that scan. If a trading day ever lies between D and t, so that
the entry day is not after t, the run does not seal (24.21) and the case goes to a referee.

24.21 What a run must have read (completes 24.7: these are its registered checks). A scan is not sealed on
inputs that were there and were not read. Before a run computes a signal value, a score, a list or a weight, it
counts what it has read. If a check fails, the run seals nothing and is a failed try (24.7). The checks count
inputs only: none looks at a score, a list, a weight or the size of a return. They are the only checks of what
was read; an error of the code and the other rules of this section stop a run as before (24.2, 24.6, 24.7).
Part 1, counted over the desk's companies at the scan:
(a) Panel. The panel's file of the scan day was read, and the desk has at least half as many companies as at
    the last scan that was made (first scan: at least 82, half of the 164 counted at 2026-11-30).
(b) Accounts. For at least four fifths of the companies the company's accounts were read and at least one form
    built from accounts has a value.
(c) Company-facts files. The SEC's company-facts file, which the sector drivers read, was read for at least
    four fifths of the companies.
(d) Purchases. The feed's output for the scan's month-end (24.20) is there and is complete by the feed's own
    rule.
(e) Returns. Every return file of the twelve months of 24.4 that the panel holds was read, and at least four
    fifths of the companies have a volatility of their own.
(f) Judgment. Where section 22 lets the judge's outputs count at the scan, the run read the outputs of every
    company the judge's store holds for that round.
(g) Days. The scan day lies in the calendar month of the feed's scan date, and the entry day is after that
    date (24.20).
Part 2: every period file of the month is there and the periods join (24.2), and at least four fifths of the
desk's companies at the month's first scan have a return of their own in each period.
The numbers. On 2026-06-30 and 2026-11-30 the cover check found accounts and a company-facts file for every
company of the desk, and all 24 return periods of the year before for 97% and 98% of them. A store that was not
read leaves far less than four fifths; the desk's own changes do not come near it. A later desk's addendum may
set other numbers before its first scan.
A failed try seals nothing and shows nothing of the scan. It leaves one clear line: the check, its counts, the
time, the workflow run. The scan's manifest carries the lines of all earlier tries and the counts of every
check. The cause goes into CHANGES.md and the run is made again when the fault is put right (24.7). The time
limit does not move: if no run passes before it, the scan is not made (24.9). Part 2 has no limit: a run that
fails its check tries again at the next run.
The checks are not loosened, switched off or added to for a scan whose scan day has come (24.6). If a check
fails and there is no fault, because the desk has really changed, the scan is still not made; the check is
changed by registration, for later scans.
How section 5 is read with this. "Cannot be computed" is the state of a signal whose inputs do not exist yet
(P2 until 30 pickers have a record; a judgment score before the judge's first run). An input that exists and
was not read is a failed try, not that state, and no weight is passed on because of it. P1n can be computed
from the first live month (4a), so a scan is not sealed without the feed's output. The figures family has
nowhere to pass its weight: without it there is no scan (24.6).
```

## CHANGES.md: one row (the header's running count stays 1)

```
| 2026-12-25 | 1 | SYSTEM_REGISTRATION v1.6 -> v1.7 (section 24: 24.8 corrected, 24.19 to 24.21 added), on three points of the independent check of the engine (three planted defects, 3 of 3 found). (1) 24.8 printed "before 2027-01-31" as the limit of the first scan. That is the last day of the calendar month, a Sunday, not a scan day. The rule of 24.7 holds: part 1 is sealed before the next month-end scan day, Friday 2027-01-29, 00:00 UTC. 24.19 says how that day is known before the panel holds it: the last day from Monday to Friday of the next calendar month, or the one before it when that day is Good Friday or Memorial Day. (2) 24.20 records how 24.5 is read: the feed's scan date is the calendar month-end t, and a filing dated after the desk's scan day and on or before t counts at that scan, as the feed's spec has it. NOTHING CHANGES in which purchases count. (3) 24.21 lists the registered checks of 24.7 with their numbers (panel, accounts, company-facts files, feed output, return files, judge outputs, days; four fifths of the desk's companies; half the desk): a run that fails one seals nothing and is a failed try; an input that exists and was not read is not "cannot be computed"; no scan without the feed's output or without the figures family. None is a change after a result: (1) corrects a printed date to the registered rule and shortens the time by two days, (2) changes nothing, (3) completes 24.7 before any scan exists and treats every input alike. No live month exists and no return after 2026-11-30 had been read (the lead's word). The count stays 1 | REFEREE_V1.6_NOTE_2.md (the referee of section 24); not counted | not needed (nothing registered is replaced but a printed date; which purchases count is unchanged); told |
```

## For the builder

- The limit day by 24.19, not "the last weekday". Test days: scan 2026-12-31 gives 2027-01-29; scan 2027-04-30
  gives 2027-05-28; scan 2029-02-28 gives 2029-03-29; scan 2024-02-29 gives 2024-03-28.
- No pass-on of the figures family's weight. The end-to-end test without accounts must now end in a refusal
  with check (b), and a second test must show that a failed try writes nothing into the scan's folder.
- Plant these: a check moved after the scores are computed; four fifths turned into "more than none"; the feed
  read for the scan day instead of the calendar month-end; a 'no scan' manifest accepted a day early.
- Manifest of part 1: D, t, the entry day, the number of 24.20, the counts of every check, the lines of earlier
  tries.

## Limits of this note

The checks catch a store that was not read. They do not catch a store that was read and is wrong, or a join that
leaves the purchases family empty on the desk while the feed is complete; section 5 treats "empty" as a state.
The manifest's counts show both, and 24.14 says what is done with a fault found after sealing.

## In plain terms

Three small repairs to the rulebook before the first month starts. A date in it was wrong by two days (the
month ends on a Sunday, so the deadline for the first portfolio is the night before Friday 29 January, not the
31st). The way big investors' purchases are dated stays exactly as it was written down; I only wrote it out so
that nobody changes it by accident. And the program must now refuse to record a month if it failed to read its
data, instead of quietly recording a portfolio built on nothing. None of this changes a rule after seeing a
result, so the count stays at one.

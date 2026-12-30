# Time-machine test, biotech part: addendum v1 (trial T009, part 2)

## 0. Standing

Written 2026-12-29, before any model call of the biotech part and before any return or outcome of its companies was
read. User, 2026-12-28: "same with biotech"; 2026-12-29: "schedule to try the biotech in 3 hours". It adds to
`TIME_MACHINE_TEST_SPEC_v1.md` (whose section 13 was an outline only) and changes nothing of the chain part. The desk
system is untouched (count of its changes stays 2); its rule 24.6 is kept by the same guard (no window ends after
2026-12-15). Not independently checked: the re-read of `tm.py` by another model on a copy with planted faults (spec
section 12) covers this part too and comes before anything is called a finding.

## 1. The question

Had we stood on 2025-09-30 and read each drug and biotech company's own filed reports for its next dated event (a
pivotal trial result, an FDA decision), given a chance of success, and picked companies whose shares had not yet
risen: would the chances have been better than the usual rates, and would the picks have beaten the average company?

## 2. Stand and readers

Stand T1 = 2025-09-30, as in the chain part. Old readers: `haiku45` (claude-haiku-4-5-20251001) and `opus46`
(claude-opus-4-6); spare `opus45`; today's `sonnet55` as the control of the name arm and as the reader of outcomes
(section 5, arm L). haiku45 is called with the tool's thinking switched off if the tool allows it. FIRST, ten test
calls (five of the name arm, five of the document arm, the first companies in the order of
sha256("tm-bio-test|" + SEC number)) record the tokens in and out per call; their replies are kept as the arm's
replies only if no setting changes after them. Tokens per call times the calls below give the run's size. The user
was told a cap of about 4-6 million tokens, mostly the small old model without thinking: if the estimate is above
it, the run does not start; she is told the number first (arm B2 is the first to be cut).

## 3. Companies

The companies of the Triage panel at the stand (the scan of 2025-09-30, its own floors) whose SIC code is 2833,
2834, 2835, 2836 or 8731. This replaces the outline's "companies of the crash-triage repository": the panel has the
returns, the filed accounts and the reader's files in one place, as in the chain part. The count step prints how
many there are. Fewer than 60: the part stops there.

## 4. What a reader is given

The company file of the chain part (the desk's pack builder: name, ticker, industry group, figures from filed
accounts, excerpts of the newest annual and quarterly report filed before T1; no price, no value, no return), plus
one block: "Sentences on expected events (picked by a script from the same reports)". Rule of the block: sentences
of those two reports that hold BOTH a timing term and a trial or regulatory term, in the order of the report, at most
40 sentences and 700 words. The two term lists are fixed in the code before the first call and printed in the
as-built note. The block exists because a pack's excerpts can end before a report names its coming events.

## 5. Arms

| Arm | Reader | Companies | Fixed text | Gives |
|---|---|---|---|---|
| N name | haiku45: all. opus46, sonnet55: a fixed sample of 150 (the smallest sha256("tm-bio-control\\|" + SEC number); all if there are 150 or fewer) | | `bio_name_v1.md` | p_beat from the name alone |
| B1 reports | haiku45 | all with a company file | `bio_doc_v1.md` | lead programme, stage, the next dated event with its timing and quote, p_success, p_on_time, cash runway, p_beat |
| E event from the name | haiku45, opus46 | the event set V | `bio_event_v1.md` | p_success given the name and B1's event statement only |
| B2 reports, second reader | opus46 | V (if V has more than 120: the 120 smallest sha256("tm-bio-b2\\|" + SEC number)) | `bio_doc2_v1.md` | p_success, p_on_time, p_beat for B1's event, from the file |
| L outcome | sonnet55 | V | `bio_label_v1.md` | what became of the event, from the company's own later publications, with a quote |

Event set V = companies whose B1 reply is valid, names an event of kind "phase 3 result", "phase 2 result" or "FDA
decision", and whose event quote is found in the file (the chain part's quote rule).

Arm L's excerpts: the company's current reports (8-K) filed after T1 and on or before 2026-11-30, their press-release
exhibits (EX-99); up to six exhibits that share the most words with the event statement (words of four letters or
more, the product's name counted double), each cut to 1,200 words around the first shared word, oldest first; if no
exhibit shares a word, the first 1,500 words of the business section of the first annual report filed after T1.
The label counts as RESOLVED when it is "success" or "failure" and its quote is found in the excerpts.

## 6. Memory

The chain part showed that a rank correlation of name-only answers with later returns cannot tell memory from a view
held at the time. Decided here, after that result and before any biotech call: the memory instrument is the dated
questions (run 52362780063: the three old models answered "unknown" to all six questions on July 2025 to February
2026; today's model answered all six). The name-only correlation is printed for each reader with its interval and
gates nothing. Every list is printed beside the same rule applied to the name-only answers. A reader whose `outside`
notes show knowledge of something after the stand in more than 5% of its replies gets no label for its arms.

## 7. Lists (rules fixed before any reply is read)

"Not risen" = return from the first scan on or after 2024-12-31 to the stand below the median of the test's
companies (the chain part's rule).
- P1, event list: companies of V that had not risen and whose B1 runway is at least 4 quarters; the 20 with the
  highest B1 p_success; ties by higher p_on_time, then smaller market value. Fewer than 20 qualify: all of them;
  fewer than 10: no list.
- P2, reading list: companies with a valid B1 reply that had not risen; the 20 with the highest B1 p_beat; ties by
  smaller market value.
- P0, name list: companies that had not risen; the 20 with the highest haiku45 name-only p_beat; the same tie rule.
- P1b: P1's rule with B2's p_success among B2's companies (described only).

## 8. Outcomes and statistics

- Returns from the panel: 6 months (to 2026-03-31), 12 months (to 2026-09-30, the main window), 14 months (to
  2026-11-30), and the three parts of the period that do not overlap (months 1-6, 7-12, 13-14). Excess = return
  minus the mean return of all the test's companies; the median is printed beside it.
- For every list: mean excess, how many picks are ahead, the middle pick, the mean WITHOUT its best one, two and
  three picks, and its place among 10,000 random lists of the same size drawn from the same pool (seed 20261229).
- Rank correlations with 90% bootstrap intervals: B1 p_beat, name-only p_beat, B1 p_success (inside V) and runway,
  each against the 12-month excess.
- Events: for each forecast (B1, E of each reader, B2) the Brier score on the resolved events it has, beside (i) the
  USUAL RATES by kind, fixed here: phase 2 result 0.30, phase 3 result 0.58, FDA decision 0.90 (rounded from the
  published development success rates of 2011-2020, written from the lead's memory and not looked up: they are the
  yardstick, not a finding), and (ii) the success rate among the resolved events themselves (a hindsight line).
  Skill = 1 - Brier / Brier of the usual rates, with a 90% bootstrap interval over events; a table of forecast
  against outcome in three bands; the counts of "mixed", "not yet" and "cannot tell". p_on_time against "outcome
  public by 2026-09-30".
- The outline's "returns from T1 to the event" is dropped (the panel has two scans a month, not daily prices). In
  its place, described only: the 12-month excess of V's companies by outcome (success, failure, not yet).

## 9. Labelled readings (two; everything else is described)

1. Events: B1's chances against the usual rates. "Better than the usual rates" if the skill's interval lies above
   zero with at least 30 resolved events; "worse" if it lies below zero; otherwise "not shown" (also under 30).
2. List P1 at 12 months: "ahead" if its mean excess is above zero, it is ahead of at least 95% of the random lists,
   and its mean without its best two picks is above zero; "behind" if it is ahead of at most 5%; else "undecided".
No label for a reader that fails the 5% rule of section 6. A label describes this one stand and period.

## 10. Order of work; what is opened when

Count -> ten test calls -> arm N (haiku45; then the samples of opus46 and sonnet55) -> arm B1 -> arms E and B2 ->
arm L -> score. No return of the test's companies is opened before B1's calls are complete, and no arm is scored
before its calls are complete. The public status holds counts and pooled figures; names go only into the report
sealed with `tm_pub.pem`, to the user's private project doc and her drive folder "Time machine test".

## 11. Limits

One stand and one period. Biotech returns are driven by a few events and by financing. Outcomes are read from the
companies' own press releases, which frame results kindly; "mixed" exists for that. The number of resolved events
will be small. A pack's excerpts and the sentence block can miss an event (the count of "none" is printed). The
usual rates are a rounded yardstick. Companies that left the panel after the stand keep the returns the panel's files
give them. Nothing here is a back-test of a rule that could be traded as it stands: the lists use chances given by a
model that no longer exists after January 2027.

## 12. Fixed texts (sha256)

| File (tools/equity/timemachine/briefs/) | sha256 |
|---|---|
| bio_name_v1.md | 47f6f8f9b6f887b949cd0e9777932895b002fd6421cd33e8f484e0ad6388c00f |
| bio_doc_v1.md | 6a805b0ee5ba9124bf0103ea2d8f5f976bc62c802fedf273218c4510a3e26552 |
| bio_event_v1.md | 0a9ec0d7419799c6ba68ea4ea09b5da127a3e4849936d471e3fa5ea9196b2cd0 |
| bio_doc2_v1.md | 52794da5a25faa83d217ca1d3b797671bf7c316ee359878b7505aa77c38dc66b |
| bio_label_v1.md | dcba9da925b55b812bb80fcab2eb09ef636f74202f10a22d06b3dea41ac6217b |
The system text is the chain part's `tm_system_v1.txt`, unchanged.

## 13. Notes of 2026-12-30, written before arm L was called and before anything was scored

State when written (2026-12-30, about 00:30 UTC): arms N, B1, E (both readers) and B2 called and complete (V = 72
companies); arm L not called; no return of the test's companies opened; nothing scored. Two independent re-reads of
the code, each on a copy with planted defects the reader was not told about, came before this note
(`CHECK_TM_BIO_1.1.0_2026-12-29.md` and the second reader's report of 2026-12-30). What they changed in the rules is
put on record here before any outcome is known.

1. **To 9.2 and 8.** A list that holds every company of its pool has no place among random lists: every random list
   is the same list. Its line says so, and labelled reading 2 is then "undecided". (By the letter of 9.2 such a list
   would have read "behind" whatever its return.)
2. **To 5, the words of arm L.** "Words of four letters or more, the product's name counted double" is built so:
   statement words = the words of B1's event statement with at least four letters, numbers and a fixed list of
   general words of the trade excepted (the list is in the as-built note); product-name words = the words of B1's
   lead programme outside that list that have four letters or more or hold both a letter and a digit, read with and
   without their hyphens; typographic quotes, dashes and spaces are read as plain ones before any matching. (First
   built as "any word with a digit or an inner capital, or the first word of the lead"; replaced before any call of
   arm L.)
3. **To 5, the sources of arm L.** A request to the SEC is tried three times; a company with a source that still
   cannot be read gets no excerpts in that run and is tried again in up to two further runs; a source that does not
   exist is counted and not tried again.
4. **To 5 and 8, dates.** A label counts as resolved only if its date lies after T1 and on or before 2026-11-30;
   "outcome public by 2026-09-30" counts dates after T1.
5. **To 5.** A member of V whose event statement is empty gets no call of arm L (arms E and B2 were called with it;
   the count is printed).
6. **To 2.** The size of arm L is measured from its excerpts before its calls (the first estimate, 6,500 tokens a
   call, was too low); the whole run stays inside the cap told to the user.
7. Declared in the as-built note and unchanged: ties of P1b by B1's p_on_time; arm E printed beside P1 as its
   name-only counterpart; the 5% rule of section 6 counts every `outside` note that is not "none".

# Independent re-read of the biotech part's code (tm-1.1.0, branch head d6584e8), 2026-12-29

Reader: Sonnet, a fresh agent, on a private copy in which the lead had planted three defects the reader was not told
about (the random lists drawn from all companies instead of the list's own pool; list P2 without the "had not risen"
condition; an 80% interval printed as the skill's 90% interval). Both biotech tests passed with all three in place.
The re-read was made BEFORE any scoring: when it was written, arms N, B1, E and B2 had been called, arm L had not,
and no return had been opened.

**Planted defects found: 3 of 3.** The check counts.

## Real findings (none of them planted)

| id | what |
|---|---|
| B1, B2 | After a change of settings the append-only store makes a second call for a company crash, with an error text that carries the store path (an SEC number) into the log whose tail goes to the public status branch; failed tries are counted per company, not per settings. No settings change has happened. |
| B3 (unsure) | Store file names carry SEC numbers on the public store branch (contents sealed): the test's companies, and which had a file or failed tries, can be listed. Same design as the chain part. |
| C1 | A company that failed three times is called again in every later run. |
| C2 | Arm L: one unreadable 8-K (a passing network fault included) is skipped for good, because the excerpt file is written once. |
| C3 | Arm L: "the product's name counted double" was built as "any word with a digit or an inner capital, or the first word of the lead": years, "FDA" and "the" get double weight, so excerpts centre on boilerplate. |
| C4 | A B1 reply that names an event but leaves "what" or "when" empty is valid and enters V; later arms get an empty statement. |
| C5 | A label's date is not checked against the window; a date before the stand counts as "public by". |
| C6 | Arm L's tokens a call were set too low for the estimate (six excerpts of 1,200 words). |
| tests | 20 of the reader's 34 own faults were not caught: the scoring step is tested through the two labels and by the presence of lines, with no figure compared (pools of the lists, bands, the outcome and on-time tables, the hindsight rate, the correlation seed, P1 ranked by the wrong chance, the 6-month window). |
| D | Declared choices that go beyond the addendum (ties of P1b; arm E printed beside P1 as its name-only counterpart; the 5% rule counts any note that is not "none"); the order N before B1 is not enforced; the count step read membership in the newest panel file (no return); thinking in a reply is counted, not refused; the as-built note is wrong on the readers' effort setting. |

Checked and found right: the fixed texts' hashes; the term lists; the sentence block's caps, order and dedup; B1's
reply form and quote rule; V; B2's cap and order; arm L's date and form filters; pools, floors and ties of P1 and P0;
excess against the mean of all the test's companies; the three non-overlapping parts; the window guard; the guard on
returns before B1 is complete; Brier, usual rates, hindsight and skill formulas; the labels' thresholds; statuses
without names; the sealed report.

Not checked: anything on real data or a real model; the desk's pack builder; the workflow by a run.

## What follows
Correction round 1 before arm L is called and before anything is scored (brief
`build_briefs/TM_BIO_CORRECTIONS_1_2026-12-29.md`), re-read by a second reader, then arm L, then the scoring.

## Second re-read (tm-1.1.1 after correction round 1), 2026-12-30, still before arm L and before any scoring

Reader: Sonnet, a fresh agent that had not seen the first copy, on a private copy of the branch at 9b594075 with
three planted defects (the stop list not applied to the product's name; the size estimate of arm L without the fixed
text; list P1b without its restriction to B2's companies). The third changed nothing in this code (P1b's chances
exist only for B2's companies), so two planted defects counted: **2 of 2 found**.

Real findings, none planted:

| id | what |
|---|---|
| R2 (A) | A list that holds its whole pool (P1 when 10 to 20 companies qualify) got place 0 among "random lists" that are all the same list, and with it the label "behind", whatever its return. The letter of addendum 9.2 gives that result; note 13.1 of the addendum, registered before any scoring, makes it "undecided". |
| R5 (B) | Arm L matched words on plain ASCII only: a shared word in typographic quotes was counted but not found for the cut, and a product code written with a non-breaking hyphen did not match at all. |
| R6, R7 (C) | Three tries were three per run, not in total; a source that does not exist kept a company open for two more runs. |
| R8, R9 (D) | "top-line" and "read-out" passed the stop list; "four letters" counted digits and hyphens. |
| R10 (D) | An error outside the biotech module could still put a traceback into the log. |
| tests | 6 of the reader's 14 own faults were not caught. |

No leak and no look-ahead path was found; the scoring formulas matched the addendum except R2.

Correction round 2 (tm-1.1.2, head d69c14d7) built all of it with tests. The lead read its diff line by line and ran
six faults of his own against the tests: five caught, the sixth (typographic double quotes left as they are) changes
no output, because the word rule skips every character that is not a letter, a digit or a hyphen. Tests at that
head: `tm_bio_smoke` 62 ok, `tm_bio2_smoke` 121 ok. Arm L was started from that head (run 52648424979).

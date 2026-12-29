# Correction round 1 for the biotech part (tm-1.1.0 -> tm-1.1.1), 2026-12-29

Builder: Opus, branch `agents/tm-bio-1.1.0` (head d6584e8), commit and push after every step (`[skip actions]`).
Read first `docs/research/equity/newsys/timemachine/CHECK_TM_BIO_1.1.0_2026-12-29.md` and the addendum again.
State of the runs: arms N, B1, E (both readers) and B2 are complete in the store; arm L has NOT been called; nothing
has been scored; no return has been opened. HARD CONDITION: nothing in this round may change the settings key or the
stored form of arms N, B1, E or B2 (pin the seven key strings in a test); arm L's key may change.

Before arm L is called:
1. **Unreadable sources (C2).** Each SEC request of arm L's sources is tried three times with a pause. A company
   whose 8-K list could not be read whole gets NO excerpt file in that run (it stays open and the step says how many
   are left); only when a third run still fails is its file written, with the count of unreadable filings in it and
   in the status.
2. **The product's name (C3).** Addendum 5: "words of four letters or more, the product's name counted double".
   Build it so: statement words = the words of four letters or more of "what" (a pure number or year is not a word;
   a fixed stop list of general words of the trade: the, and, with, from, that, this, phase, trial, study, studies,
   data, results, result, topline, interim, readout, patients, treatment, FDA, approval, decision, PDUFA, filing,
   submission, expected, anticipated, quarter, half, year); product-name words = the words of B1's `lead` that are
   not in the stop list and are either four letters or more or hold both a letter and a digit (a code such as
   AB-123 counts whole, with and without its hyphen); these count double. Say the rule in the as-built note.
3. **Empty statements (C4).** A member of V whose "what" is empty after trimming gets no L call (counted "no
   statement"); the status prints how many members of V have an empty "what" and how many an empty "when" (arms E
   and B2 have been called with them; their forecasts stay).
4. **Dates of a label (C5).** A label is resolved only if its date lies after the stand and on or before the last
   day of arm L's window; "public by" counts dates after the stand and on or before the day section 8 names.
5. **Arm L's size (C6).** Before the calls the step prints the words of the excerpts it built and an estimate of the
   tokens (words x 1.4 + the fixed text), and stops without calling when that estimate is above 1.5 million tokens.

Scoring and the rest:
6. **Tests with figures.** An invented world with known answers, and the printed figure of every line of the score
   compared with it: each list's pool, picks, mean, middle pick, picks ahead, means without the best one / two /
   three, and its place among the random lists FROM ITS OWN POOL (P1, P1b, P2, P0 and every "beside" line); the
   three windows and the three parts; the rank correlations and their seed; Brier, usual rates, hindsight rate,
   skill and its 90% interval (5th and 95th percentiles); the bands; the table by outcome (12-month excess); the
   on-time table; both labels at their boundaries (30 events; 95% and 5%; the mean without the best two; an interval
   that touches zero); the 5% rule at its boundary. Every one of the reader's 20 uncaught faults must be caught (the
   list is in the reader's report, repeated in the lead's message).
7. The line "returns of all companies (mean / median)": the mean over the companies that have a return.
8. **Settings and tries (B1, B2, C1).** Failed tries are counted per settings key (keep the existing files readable:
   tries stored before this round count for the key they were made under, which for N, B1, E, B2 is the present
   one); a company with three failed tries under the present key is not called again; a reply that exists under
   another key stops the step with a plain message that holds no path and no number of a company. No traceback text
   may reach a log: the command line prints the type of an unexpected error only.
9. As-built note brought in line (rules 4, 13, 22, 28, 29, 32 and the new ones); version tm-1.1.1; `tm_smoke` and
   both biotech tests pass; registry check 0 differences; at least 25 new planted faults of your own caught.
10. Do NOT start a run with model calls. Report (short, counts only): head, test counts, faults caught and missed,
    the plan strings for arm L and the score parts.

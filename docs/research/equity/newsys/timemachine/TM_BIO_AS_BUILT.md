# Time-machine test, biotech part: as built (tm-1.1.2)

Version tm-1.1.2 = tm-1.1.0 plus correction rounds 1 and 2 (round 2: a second independent reader of 1.1.1);
round 1 (`CHECK_TM_BIO_1.1.0_2026-12-29.md`,
`build_briefs/TM_BIO_CORRECTIONS_1_2026-12-29.md`); the settings keys of arms N, B1, E and B2 are those of d6584e8
(pinned in `tests/tm_bio2_smoke.py`). Code: `tools/equity/timemachine/tmbio.py` (imports `tm.py`; the chain part's behaviour is unchanged). Tests:
`tests/tm_bio_smoke.py` (milestone 1) and `tests/tm_bio2_smoke.py` (milestone 2), both run by `tests/tm_smoke.py`.
Workflow: `.github/workflows/tm.yml` (steps `bio-count`, `bio-test`; chain plans of biotech items only). Registered
text: `TIME_MACHINE_BIOTECH_ADDENDUM_v1.md`. Below: the rules the builder had to choose where the addendum leaves a
choice, numbered. Nothing here changes a registered rule; each choice was fixed before any reply or return of the
biotech part was read.

## Milestone 1 (fixed before the first call; part of the settings key of arms N and B1)

1. Companies: the panel at 2025-09-30 through `screens.run.base_rows` (price $5, $2m traded a day), SIC 2833, 2834,
   2835, 2836, 8731; largest first; the industry group of a company is its SIC label.
2. Arm N's sample for opus46 and sonnet55: the 150 smallest sha256("tm-bio-control|" + SEC number) (all when fewer).
3. Test calls: order sha256("tm-bio-test|" + SEC number); arm N the first five companies, arm B1 the first five that
   have a company file; one try each.
4. Thinking switch for haiku45 in every biotech arm: environment `MAX_THINKING_TOKENS=0` and
   `CLAUDE_CODE_DISABLE_THINKING=1` (Claude Code 2.1.353 has no flag; its help names only `--effort`; both names
   are in its program). Effort: opus46, opus45 and sonnet55 are called with `--effort medium` (the chain part's
   reader table), haiku45 without an effort flag; no thinking switch is set for them. Thinking that still appears in
   a reply stream is COUNTED (in the status) and not refused.
5. Settings key = sha256 of (arm, model, effort, switch, brief hash, system hash, term-list hash). A stored reply
   counts only under the same key (addendum 2: test replies are kept only if no setting changes after them). The
   keys of arms N and B1 of commit e132384 are pinned in `tests/tm_bio2_smoke.py`.
6. The events block, TIMING terms (case-insensitive, on word edges; a hyphen before a term blocks it):
   expect / expects / expected / expecting; anticipate / anticipates / anticipated / anticipating; plan to /
   plans to / planned; on track; by the end of; first half; second half; mid-year / mid-2025 / mid-2026;
   year-end / end of the year; first / second / third / fourth quarter; Q1-Q4; 1H / 2H; 2025; 2026; PDUFA;
   target action date.
7. The events block, TRIAL terms: topline / top-line; data; readout / read-out; result / results; phase 2 (2a, 2b,
   II, IIa, IIb, 2/3); phase 3 (III); pivotal; registrational; NDA / sNDA; BLA / sBLA; approval; FDA.
8. A sentence enters the block when it holds at least one term of each list. Sentences are split by line, then at
   . ! ? followed by a space and a capital or digit; the dots of a fixed abbreviation list (U.S., Inc., Corp., e.g.,
   months ...) do not end a sentence.
9. Report order: the newest 10-Q before the stand (filed after the 10-K) first, then the 10-K (the two reports the
   desk's pack builder reads); inside each, the report's order. Whole report texts, not only the excerpts.
10. Left out: sentences under 6 or over 120 words; a sentence that repeats one already taken (same words); a sentence
    that would take the block past 700 words (the next is tried). The block ends at 40 sentences.
11. The block is placed under the pack's excerpts as its own excerpt, headed "### Sentences on expected events (picked
    by a script from the same reports)", one sentence a line ("- "), "(none found)" when empty; so the chain part's
    quote rule (`desks.packs.quote_found`) reads quotes from it.
12. Arm B1 reply: `event` must be one of the four words and `stage` one of the seven, else invalid; numbers in their
    ranges (chances 0.02-0.98, runway a whole number 0-40); each of `lead_quote`, `event_quote`, `runway_quote`
    that is not found is void (None), the reply stands; "" stays "". With event "none" the chances are kept as given
    and not used.
13. Tries: three a company (one for a test call); a usage-limit message stops the run at once (as tm-1.0.5). Failed
    tries are counted per settings key (each try record holds the key it was made under; tries made before tm-1.1.1
    count for that key, which for N, B1, E and B2 is the present one); a company with three failed tries under the
    present key is not called again; a reply stored under another key stops the step with a plain message (no path,
    no company number). An unexpected error prints its type only (no traceback reaches a log).
14. The estimate (step `bio-test`): calls per arm x the measured tokens a call; E uses N's, B2 uses B1's, L 6,500 a
    call; V taken as 45% of the companies with a file until B1 has run; opus46 and sonnet55 in arm N priced at
    haiku45's N tokens (not measured).
15. Status: biotech runs write `bio_status.md` to branch tm-status and keep the chain part's `status.md`; biotech
    files in tm-store are under `bio/` and `status/bio-*`.

## Milestone 2

16. Event set V exactly as addendum 5 (valid B1 reply; one of the three kinds; event quote found). B2's companies: V,
    or the 120 smallest sha256("tm-bio-b2|" + SEC number).
17. Order of work (addendum 10) enforced: E and B2 refuse before B1's calls are complete; L refuses before E (both
    readers) and B2 are complete. Complete = every company has a valid reply under the present settings or three
    failed tries; a company whose file has no text needs none.
18. Arms E, B2, L put B1's `event`, `event_what`, `event_when` into the fixed texts' Kind / What / Expected; `{STAND}`
    = 2025-09-30, `{END}` = 2026-11-30. E reads the name file (as arm N), B2 the B1 file. Their records add the hash
    of the filled text and the event; the form of N and B1 records is unchanged.
19. Arm E reply: `p_success` in range. Arm B2 reply: three chances in range; `basis_quote` under the quote rule
    (void when not found, the reply stands).
20. Arm L reply: `outcome` one of the five words, `date` "" or a real YYYY-MM-DD day, else invalid; `quote` under the
    quote rule; RESOLVED = success or failure with the quote found (a success or failure whose quote is not found is
    counted apart as "..., quote not found"; mixed is never resolved).
21. Arm L's sources: forms 8-K and 8-K/A filed after 2025-09-30 and on or before 2026-11-30; a filing's exhibits are
    the documents of its EDGAR index page (`-index.htm`) whose type starts with EX-99 and whose name ends in .htm,
    .html or .txt (PDF and images are left out). An unreadable filing is counted and skipped.
22. Shared words (correction brief point 2): statement words = the words of four letters or more of B1's
    `event_what`, a pure number or year excepted, and the fixed stop list excepted (the, and, with, from, that, this,
    phase, trial, study, studies, data, results, result, topline, interim, readout, patients, treatment, FDA,
    approval, decision, PDUFA, filing, submission, expected, anticipated, quarter, half, year), weight 1;
    product-name words = the words of B1's `lead` outside the stop list that have four letters or more or hold both
    a letter and a digit (a code such as AB-123 counts whole, with and without its hyphen), weight 2. An exhibit's
    score = the sum of the weights of the words it contains (each once; an exhibit's hyphenated words count also
    without the hyphen). Ties: the older filing, then the accession, then the document name.
23. The cut: 1,200 words starting 600 words before the first word of the exhibit that is a statement word (earlier
    when the exhibit ends sooner); the six exhibits are printed oldest first. Fallback: the first 1,500 words of the
    business section (the desk's section reader) of the first 10-K filed after the stand and on or before 2026-11-30.
24. A company with no exhibit sharing a word and no such 10-K gets no excerpts and no call of arm L; it is counted as
    "no excerpts" (not resolved).
25. The excerpts text starts with a line break and "## Report excerpts", each excerpt under a "### " heading, so the
    quote rule applies to it unchanged. It is built once and kept sealed in the store (`bio/2025-09-30/files/L/`);
    the raw SEC files are kept in the SEC cache.
26. Returns: the chain part's `window_returns` (two scans a month; a period without the company's own return takes its
    SIC group's mean). Spans: 6m, 12m, 14m from the stand, and the parts months 1-6 (to 2026-03-31), 7-12 (to
    2026-09-30), 13-14 (to 2026-11-30); a span ending after 2026-11-30 is refused. Excess = return minus the mean of
    all the test's companies; the mean and median of all companies are printed for each span.
27. "Not risen": the chain part's rule (`tm.not_run`), opened only after B1's calls are complete.
28. Lists P1, P1b, P2, P0 as addendum 7. P1b's pool is restricted to B2's companies. Ties in P1 and P1b use B1's
    p_on_time (the addendum says "with B2's p_success" only: a declared choice beyond the addendum). P2 and P0 with
    fewer than 20 in the pool: all of the pool; an empty pool: no list. Every pool is in the order of the companies
    (largest first) and the store is read in sorted order, so random lists and bootstraps repeat exactly.
29. "Beside it" lines (addendum 6): beside P1, the same rule on arm E's p_success of each reader (arm E is taken as
    P1's name-only counterpart: a declared choice beyond the addendum); beside P2, the same rule on haiku45's
    name-only p_beat in P2's pool; P0 is itself the name list. A line beside a list is printed only
    when its arm's calls are complete.
30. List statistics: the middle pick is the median of the picks' excess (the mean of the two middle values for an even
    count); random lists are drawn from the list's own pool with `random.Random(20261229)`, 10,000 draws; "ahead of
    x%" = the share of random lists with a lower mean.
31. Rank correlations: the chain part's `corr_line` (2,000 bootstrap draws, 5,000 permutations) with seed 20261229.
32. Brier: y = 1 for success, 0 for failure, on the resolved events each forecast has; usual rates fixed by the
    addendum; hindsight line = the success rate among the same resolved events (not the forecasts' mean); skill
    interval = 2,000 bootstrap draws, each resampling all n events with replacement, seed 20261229, the 5th and
    95th percentiles of the sorted draws (a draw whose usual-rate Brier is zero is left out).
33. Bands of the forecast-against-outcome table: under 0.40, 0.40 to 0.69, 0.70 and over.
34. "Outcome public by 2026-09-30": a success, failure or mixed label with its quote found and a date on or before
    2026-09-30 counts 1, a later date 0, "not yet" 0; cannot tell and no excerpts are left out.
35. Section 6's 5% rule: a reader's share of replies whose `outside` note is not "none" (case and a final dot
    ignored) or empty, over all biotech arms it read (haiku45: N, B1, E; opus46: N, E, B2; sonnet55: N); exactly 5%
    keeps the label, more loses it. Counting any other note is a declared choice (the addendum says notes that
    "show knowledge of something after the stand"). The two labels both rest on haiku45's B1.
36. Score parts (`bscore:<part>`): memory (section 6; needs N of the three readers and B1), lists (sections 7-8,
    returns; needs N of haiku45 and B1), events (section 8, events; needs B1, E, B2, L), full (everything, the two
    labelled readings of section 9). Each refuses while an arm it needs is not complete.
37. The report that names companies is written by every score part (as the chain part does), sealed with
    `tm_pub.pem` (AES-256-GCM, key wrapped by RSA-OAEP), one row per company: identity, flags (file, V, B2 read, not
    risen), B1's reply and event, every forecast, the label, returns and excess by span, list memberships, the labels.

## Correction round 1 (tm-1.1.1)

38. Arm L's sources (check C2): every SEC request (the list of filings, each index page, each exhibit, the annual
    report) is tried three times with a pause of 3 seconds. A company with any source still unreadable gets NO
    excerpt file in that run (a record of the try is kept under `bio/2025-09-30/files/L_open/`; it stays open and the
    step says how many are open); at its third run the file is written with the count of unreadable sources in it
    and the status prints the sum.
39. Empty statements (check C4): a member of V whose `event_what` is empty after trimming gets no excerpts and no
    call of arm L (counted "no statement"; it needs no call for completeness). The L step and the events part print
    how many members of V have an empty `event_what` and an empty `event_when`; arms E and B2 were called with them
    and their forecasts stay.
40. Dates of a label (check C5): a label is resolved only with a date after the stand and on or before 2026-11-30; a
    success or failure whose date lies outside is counted apart ("..., date outside the window"). "Public by
    2026-09-30": a success, failure or mixed label with its quote found and a date after the stand and on or before
    2026-09-30 counts 1, a date after that and on or before 2026-11-30 counts 0, "not yet" counts 0; other labels
    and dates are left out.
41. Arm L's size (check C6): before the calls the step prints the words of the excerpts it built and the estimate
    1.4 x (excerpt words + the fixed text's words x calls); above 1.5 million tokens it stops without calling (the
    excerpt files stay built).
42. "Returns of all companies (mean / median)": the mean over the companies that have a return in the span (with the
    panel's stand-in rule every company of the test has one).
43. Declared, as the re-read found it: the count step read company membership in the panel's newest file
    (2026-11-30) before B1's calls; that is a count of companies, no return was opened. The order N before B1 is not
    enforced by the code (the runs kept it).

## Correction round 2 (tm-1.1.2)

44. A list that holds every company of its pool (P1 with 10 to 20 qualifying, or any list in that case) has no place
    among random lists: the line says "the list is its whole pool: no place among random lists", and labelled reading
    2 gives "undecided" (never "ahead" or "behind"); with one company more in the pool than in the list the place is
    computed as before.
45. Arm L's texts are made plain before any tokenising (the exhibits, B1's `lead`, `what`): curly single and double
    quotes to ' and ", the hyphens and dashes U+2010-U+2015, U+2212 (and the small and full-width hyphens) to "-",
    the no-break and thin spaces to a space, the soft hyphen U+00AD removed. The scoring of exhibits and the search
    for the cut use the same tokens (a whitespace token holds the shared word when one of its words, or that word
    without its hyphens, is a statement word).
46. A token is a stop word when it, or it without its hyphens, is in the stop list ("top-line", "read-out"). "Four
    letters or more" counts the letters a-z only ("10-k", "q3-2026", "ab-1" are not statement words of `what`); a
    product code of the `lead` counts by its own rule (a letter and a digit), so "ab-1" there counts.
47. A company gets only TRIES minus the failed tries already stored under the present settings (three in total).
48. A source that is not there (the SEC client's `qs.sec.NotFound`, raised on HTTP 404) on an exhibit, an index page
    or the annual report is not tried again and does not hold the file open: it is counted as a "missing source" in
    the file and in the step's status. Other errors as rule 38 (three tries, the file left open). The list of filings
    itself, if it cannot be read, counts as unreadable.
49. The estimate of the test step uses, for arm L, the measured figure 1.4 x (excerpt words + the fixed text's words)
    a call once excerpt files exist (the same formula as the L step's stop of rule 41, with the fixed text's words
    of `bio_label_v1.md` with the stand and end filled in, before the event is put in); before that the line says
    "arm L: not measured (about 10,000 a call)" and 10,000 a call is used.
50. `tm.py` prints only the type of an unexpected error on the biotech paths (steps bio-count, bio-test and chains of
    biotech items, the import of tmbio included).

Rules in this note: 50.


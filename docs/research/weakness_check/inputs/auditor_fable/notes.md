# Notes, auditor 1 (method and logic), phase 2

## How to read findings.csv

43 rows: the 37 phase-1 items plus 6 new ones (N01 to N06). `build_findings.py` checks all 361 quoted passages against the two packs and writes nothing if one fails. `phase1.csv` is unchanged.

- Phase-1 text and scores are unchanged. Phase-2 evidence follows the words "PHASE 2" in "what breaks", in the order reviewer, occurred, depends.
- **bit**: the record shows the weakness occurred and shaped a verdict, a label or a reported number.
- **did not bite**: the record shows the feared effect did not occur or made no difference.
- **cannot tell**: the record cannot settle it. Often a verdict demonstrably depends on the assumption, but whether the assumption is false needs something outside the record.
- Probed in full: A01 to A10, A12, A13. Fourteen more carry a result because the record answered them on the way; they are marked "seen in passing". Eleven are "not probed": a test is named, nothing was checked.
- Confidence refers to the row as it now stands.

## What got in the way

1. **Results were not hidden from me** (see the disclosure).
2. The phase-1 pack had result paragraphs removed, but later registrations in it (7.12, 7.13, the freeze record) still name earlier outcomes.
3. `gm/CHANGES.md` has different line numbers in the two packs. Each passage cites the pack it came from.
4. Documents cited but absent: the statistics audit, BOOK_FACTS, the batch 0 and 1 outputs, the Macro Compass code, the claims vault. So faithfulness to the investors' own words (A12) and the trials made before the log (A05) could not be traced to source.
5. The pack holds no monthly return series, rightly. N01 therefore cannot be settled here.
6. The rubric has no grade for "tested and found wanting". Priority = impact x gap ranks an untested claim above a test that failed, which is why A05 and A08 score 6 and not 9.
7. **A correction of my own.** My first standard error for the holdout Sharpe used the form for annual observations (0.33). The monthly form gives 0.26. I corrected it and checked it on invented data before writing findings.csv (`work/calc_sharpe_se.py`). The corrected figure makes A01 stronger: 3.1 standard errors, not 2.5.
8. My run was interrupted twice (context limit, usage limit) and resumed from my own summary and files. I have no token counter; the figures I report are estimates.

## Disclosure on prior context

The repository's CLAUDE.md was loaded into my context before the task, and again during phase 2. It summarises the programme's results: A2 failed, the Core book came out empty on the tail test, the holdout passed 6 of 6 at Sharpe 0.373 against a design figure of 1.44, the registered expected Sharpe is 1.18, the pods alone were weak, four card rules reached Incubator, and the post-B2 unit erratum.

So the results were not hidden from me in phase 1. That could have influenced which assumptions I looked for and how I ranked them, most plausibly A01, A04, A05, A06, A07, A08, A09 and A13, which match outcomes named there. Every phase-1 item was still proven from phase-1 pack quotes only, and none cites CLAUDE.md.

The reloaded copy also told me that the other auditor handed in 23 rows and that planted weaknesses are part of the design. I saw nothing of the other auditor's content or of the planter's key.

Nine of my twelve probed items came out "bit". That is not a blind hit rate.

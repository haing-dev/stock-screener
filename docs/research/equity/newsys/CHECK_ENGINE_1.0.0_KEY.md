# Key: three planted defects in /tmp/engine_check/repo (copy of /tmp/engine_build/repo HEAD 1ff8f80)

The copy's own test `python3 tests/desk_engine_smoke.py` ends "DESK ENGINE SMOKE OK" with all three in (229 checks,
48 of 48 of the builder's planted faults caught). Every file of the copy has mtime 2026-12-25 06:30:00.
Known limit of the setup: the sha256 list in docs/research/equity/newsys/ENGINE_AS_BUILT.md (and the registry's code
hashes for desks/engine_cli.py) no longer match the three changed files, so a checker who hashes the files can tell
WHICH files changed, not what. Line counts are unchanged.

## D1 (a) timing: accounts filed on the scan day reach the figures
- File / function: desks/engine_cli.py, build_part1 (line 323), section "figures (section 20)".
- Original:  `    forms, n_acc = FG.measures(rows, scan, inputs.facts)`
- Planted:   `    forms, n_acc = FG.measures(rows, panel.get("e") or scan, inputs.facts)`
- Effect: FG.measures cuts the SEC facts with qs.pit.facts_as_of(fs, d), which keeps entries filed before d. With d =
  the panel's entry day "e" (the next trading day after the scan day, up to 3-4 days later over a weekend or
  holiday) a 10-K / 10-Q filed ON the scan day (or on the following weekend days) counts in F1/F2/F3 composites,
  in the combined score, the book and the random books. It is also the date handed to ver.account_measures.
- Paragraph broken: 24.5 ("accounts and filings filed before the scan day") with 20.1 (forms as the live screens
  compute them, accounts filed before the scan day); the builder's brief rule "Before the scan day is strict:
  filed < scan day".
- Why the test misses it: the test's Fake.facts returns None for every company, so no account is ever read in the
  end-to-end run; the strict-cut checks exist only for drivers.flat (21.1).
- To see it: read the call site and know that a panel's "e" is the entry (next) day, not the scan day; or build a
  facts file with an entry filed on the scan day and see it change a figure composite.

## D2 (b) selection: the odd company goes to the smaller half (22.15)
- File / function: desks/book.py, halves(desk, mc) (line 57).
- Original:  `    h = (len(o) + 1) // 2`
- Planted:   `    h = len(o) // 2`
- Effect: with an odd number of desk companies the first half (the larger companies) gets the smaller count and
  the second half takes the odd company; the 50% test of 22.15 per half then runs on the wrong split, so a J signal
  can be judged computable / not computable differently, and the manifest's per-half counts are wrong. The
  docstring still says "the larger half takes the odd company".
- Paragraph broken: 22.15 ("The halves follow the order of 17.1; the larger half takes the odd company").
- Why the test misses it: halves() has no unit check; the end-to-end desk has 30 companies (even).
- To see it: read halves() against 22.15 (or its own docstring), or call it on an odd desk.

## D3 (c) a check that should refuse lets a case through: a removed ledger file passes verify_append
- File / function: desks/ledger.py, verify_append(before, root) (line 258).
- Original:  `    return sorted(p for p, h in before.items() if now.get(p) != h)`
- Planted:   `    return sorted(p for p, h in before.items() if now.get(p, h) != h)`
- Effect: a path that existed before and is now gone gets its old hash as the default, so it is not listed; a push
  that deletes ledger files (a whole part folder, a restated part, a rekey copy, the newest manifest) is no longer
  refused. Changed files are still found. ledger_check catches a missing file only while its manifest is still
  there; deleting a whole last part (manifest included) passes both.
- Paragraph broken: 24.10 ("A part is written once. Nothing in it is changed or removed afterwards ... A run
  refuses to push when any path already in the branch would change"); the module's own docstring ("refuses a tree
  in which any earlier path changed or went away").
- Why the test misses it: the unit test checks only a changed file; the end-to-end check after the password change
  adds files and removes none.
- To see it: read the one-liner (the default argument of get) against "or went away", or delete a file after a
  snapshot and call verify_append.

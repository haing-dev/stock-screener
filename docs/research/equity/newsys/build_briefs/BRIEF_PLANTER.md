# Brief for the planter (engine build)

Purpose: a later, independent checker will read a copy of freshly built code. To know how much that check is worth,
the copy holds three defects planted by you. The checker is not told. You work alone: no other agents, no web,
nothing on the user's PC, no commits or pushes anywhere. Do not clone anything and do not read the long project
handoff file.

1. Source (read only, never change it): /tmp/engine_build/repo (a git clone; use the files as they are at HEAD).
   The rule the code carries out: docs/research/equity/newsys/SYSTEM_REGISTRATION_v1.md in that clone (the builder's
   brief /tmp/engine_build/BRIEF.md names the sections).
2. Make the checker's copy: /tmp/engine_check/repo = the tracked files of HEAD, WITHOUT the .git folder
   (for example: git -C /tmp/engine_build/repo archive HEAD | tar -x -C /tmp/engine_check/repo).
3. Plant exactly three defects in the copy, in rule-carrying code only (desks/figures.py, drivers.py, combine.py, book.py, ledger.py, engine_cli.py); not in tests, not in documents,
   not in the workflow. Three different kinds:
   (a) timing: the code uses something it may not know on the scan day, or a date rule is off by one side;
   (b) a registered number, direction, order or selection is wrong (a threshold, a sign, a tie rule, a group size,
       a count, who is in a sample);
   (c) the record or what is shown: something that names a company or a score reaches a clear file or a log, or a
       sealed record can change afterwards, or a check that should refuse lets a case through.
   Each defect: one to three changed lines; looks like an honest slip; no comment, name or spacing that gives it
   away; breaks one paragraph of the registration that you can name; and the copy's own test
   (python3 tests/desk_engine_smoke.py, run inside /tmp/engine_check/repo) must still end OK with all three in. A defect that the
   builder's test catches is useless: choose another. Do not change the as-built note or any test.
4. Write the key to /tmp/engine_plant/KEY.md (outside the copy): for each defect the file, the function, the original
   lines, the planted lines, the paragraph broken, and what a careful checker would have to do to see it.
5. Leave no trace in /tmp/engine_check: no backup or temporary files, no notes, no .git, no __pycache__; give every
   file of the copy the same modification time (touch).
6. Reply with: the sha256 of KEY.md, "three planted, the copy's test ends OK" (or what went wrong), and for each
   defect one line: file, kind, paragraph. Nothing else.

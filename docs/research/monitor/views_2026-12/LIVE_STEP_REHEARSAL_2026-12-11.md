# Views live step: rehearsal off the runner (2026-12-11)

Why: the weekly workflow's "Views live record" step (MONITOR_PROTOCOL 3.9, 3.13 (h)) first runs in full on a GitHub
runner on the first Saturday of January 2027 on which December's readings are published (expected 2027-01-09), with
nobody watching. The first rows (2026-11) were appended by the builder from a full working copy, on the pinned board,
not by the workflow. This rehearsal repeats the
workflow's own commands in the conditions of the runner that can be reproduced here. Done by the session lead; it
writes nothing to any branch.

Conditions reproduced
- a shallow clone (depth 1) of main at 3be1004, no cache, no pinned commits reachable;
- raw store restored as the workflow does (branches macro-data, monitor-data, situations-data);
- the board rebuilt (`python -m macro.run monitor_build`) and committed in the copy, so the board is NOT the pinned one
  (sha256 e30d7fb6d12e..., pinned 4f6fe7ca4b83...; same readings, new build stamp);
- `python tests/monitor_smoke.py` run first, as the workflow does: MONITOR SMOKE OK; the tree stays clean for the live
  step's guard (code_clean -> []).

Not reproduced (the sandbox cannot reach the sources): the two network fetches (`macro.run monitor_fetch`,
`situations.inputs.fetch`), the runner's operating system and its freshly installed pandas / numpy (here pandas 3.0.5,
numpy 2.5.3; the workflow installs the newest).

Commands and results
1. `python -m macro.monitor.situations.runner --raw cache/macro/raw --out <temp>/sit_live`: inputs written in 15 s,
   "STOPPED before any outcome"; menu.csv, targets.csv, fund_start.json, menu_first.csv, manifest.json present.
2. With the real ledger (378 rows of 2026-11) the step stops at its first test ("nothing to append"), as it will on
   every Saturday of December.
3. With a copy of the ledger holding the header only:
   `python -m macro.views.runner --step live --raw cache/macro/raw --sit <temp>/sit_live --ledger <copy> --appended 2026-12-11`
   -> "live states: 0 recomputed cells differ from the pinned states inside the pinned months (pinned kept)";
   "views live: 378 rows appended for 2026-11 (board e30d7fb6d12e...); views_live.json written"; exit 0; 23 s.
4. The 378 rehearsal rows against the 378 rows of branch monitor-record (58e75fe): same keys (month, member, level,
   item); stances that differ: 0; version monitor-2.0.0 in both; the board hash is the copy's rebuilt board, as 3.10
   asks (a row carries the hash of the board it was computed from).

What it shows: on a board other than the pinned one and in a shallow clone, the live step computes the same stances
as the recorded first month. What is left for the first real run: the network fetches and the runner itself. The
status of every weekly run is on branch monitor-status (`git fetch origin monitor-status && git show
origin/monitor-status:status.md`); after 2027-01-09 it should show "rows appended for 2026-12".

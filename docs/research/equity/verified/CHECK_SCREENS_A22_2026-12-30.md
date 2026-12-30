# Independent check of the build for the screens v_blo and v_grb (2026-12-30)

Reader: Sonnet, on a private snapshot of branch `agents/screens-a22-1` at 4e2c3e87 with three defects planted by the
lead that the builder's test did not catch and the reader was not told about. Found: 3 of 3 (zero sales read as a
missing figure in `sp`; `lev` shown as a multiple instead of a percentage; the status counting companies with any
figure as "with every figure"). The reader planted 28 faults of its own: 20 caught, 8 of the new code or old engine
not caught (listed below), and confirmed by its own recomputation that the eighteen existing figures, the six existing
screens' hashes and lists, the two new specs and the page texts are as registered.

## Real findings (the planted ones left out)

| id | where | severity | what |
|---|---|---|---|
| B1 | `desks/figures.py` `check_engine` (called by every desk scan and by T008's scoring) | A | The desk system pins the screening engine: `ver.ENGINE` must be `ver-live-1.1.0` and `ver.MEAS` must hold exactly the eighteen registered forms (SYSTEM_REGISTRATION_v1 20.1, 20.9). The build raises the engine to 1.2.0 and adds three forms to `ver.MEAS`: every desk scan and scoring call would stop with an error. `tests/desk_engine_smoke.py` fails on the branch; `tests/screens_smoke.py` does not see it. |
| B1b | `desks/registry.json`, `uses["screens/ver.py"]` | C | The registry records the sha256 of `screens/ver.py`; the build changes the file. `registry-check` does not compare this entry. |
| B5 | first formation | C | One constant for all screens: merged before the lists of 2026-12-31 are sealed, both screens form their first list on 2026-12-31 (A22 item 6, first clause); merged later, the code would seal a late 2026-12-31 list. |
| B6 | tests | B | Not caught: negative sales read as missing in `sp`; the minus sign dropped from a figure shown as a multiple; the sentence of `sp` changed; a cell's place truncated instead of rounded; a sentence's place inverted; and in the old engine: the sector floor's boundary, `LIVE_FROM`, the order of ties, the record's cut-off day, a sum of exactly zero in `ey`. |
| B7 | tests | C | Only `v_grb` goes through the company row, with one sentence checked; `v_blo` has no check of its cells and sentences; no record or replay run of the new screens with the real engine. |
| B8 | notes | D | The "as built" paragraph of spec section 10a stops at 1.1.0. |

Checked and found right: `roe` = net income of the last 12 months / equity at the latest balance sheet (missing when
equity is missing or not positive; a loss gives a negative figure); `lev` = net debt as in `ey` / total assets at the
latest balance sheet (missing when assets are missing or not positive or net debt is missing; net cash gives a
negative figure); `sp` = sales of the last 12 months / (market value + net debt), missing when that sum is not
positive; total assets was already a concept of the company store; criteria, sides, classes, order, version, date, no
sector rule, live; page order; `verified.json` and `criteria.json` rebuild exactly from their tables.

## Second re-read, after correction round 1 (module `screens/verx.py`, branch head e9efc952 rebased on the merged feed)

Reader: Sonnet, on a private snapshot with three new defects planted by the lead that the builder's test did not
catch. Found: 3 of 3 (`roe` missing when the loss is larger than equity; total assets falling back to an older
balance sheet; one shared list of skipped specs for both data files). The reader planted 27 faults of its own: 22
caught, 5 not (three of them the removal of the lead's planted lines, one equivalent, one in a table no code reads).

Found right: `screens/ver.py` is byte for byte the registered file (its sha256 equals every `uses` entry of the desk
registry; `check_engine` passes; the registry check prints 0 differences); the re-use is sound: the five methods and
the two functions that look up a measure run with the new module's table, the three methods that are not replaced do
not touch it, and the engine's cache returns copies, so nothing of the new module reaches the six existing screens;
`sp` and `lev` in every missing and sign case; both specs and the page texts against the brief.

| id | severity | what |
|---|---|---|
| tests | B | No check fixes that a loss larger than equity gives a negative `roe` (not a missing one), that total assets missing or zero at the latest balance sheet gives a missing `lev` even when an older figure exists, and that the two data files keep separate lists of skipped specs at start-up (a spec skipped in either file shows once in the status). |
| R6 | C | For `v_grb` and three rules of `v_blo` the test builds the expected cell and sentence with the module's own functions: wording is not fixed. |
| R4 | C | A spec of `verified_x.json` that fails its hash is reported under the name of `verified.json` (the text sits in the re-used code). |
| R5 | C | `verx.ACCOUNT_KEYS` is read by tests only. |
| R9 | D | The "as built" paragraph of spec 10a does not repeat every missing rule. |
| R7 | lead's ruling | The replay (the frozen rules re-run at the past quarter-ends) is computed and shown for the new screens as for the five earlier says-and-does screens (spec section 10: it decides nothing; lists before the first formation are a check, not the record). The criteria of both screens followed from the rule before any replay figure existed; the rehearsals print counts only. No change. |

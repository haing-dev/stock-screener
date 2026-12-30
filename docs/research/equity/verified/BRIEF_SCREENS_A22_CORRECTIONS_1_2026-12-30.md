# Correction round 1 for the screens v_blo and v_grb (2026-12-30)

Builder: Opus. Branch `agents/screens-a22-1` (head 4e2c3e87), commit and push after every step (`[skip actions]`).
Read first `docs/research/equity/verified/CHECK_SCREENS_A22_2026-12-30.md` (on main) and `desks/figures.py` lines 1 to
45 (read only). Hard rules as in the build brief; `desks/*` stays untouched.

1. **B1, B1b (A): `screens/ver.py` goes back to main's file, byte for byte** (`git checkout origin/main --
   screens/ver.py`; its sha256 must equal `uses["screens/ver.py"]` in `desks/registry.json`). The desk system pins
   that engine (`ver.ENGINE == "ver-live-1.1.0"`, `ver.MEAS` = the eighteen registered forms): it must not change.
   The three new forms (spec section 10a, as you built them, with the same missing-value rules) and whatever the two
   new screens need move into a NEW module of `screens/` that imports `ver` and never copies its code where a call
   will do. Choose the cleanest form and say what you chose and why: for example a subclass of `ver.Screen` with its
   own table of measures and its own engine name. If `ver.load()` would try (and skip with a message) a spec whose
   measure it does not know, the new screens' specs live in a data file of their own, written by `make_spec.py` and
   read by the new module; `criteria.json` by `make_text.py` as before. The fixed screen rule (places inside sectors,
   the pass rule, the match score, the first 20, `spec_hash` under the rule name `ver-live-1.0.0`) is the same code
   for all says-and-does screens: show with a test that a screen of existing measures gives the same list, cells and
   hash through the old class and through the new one.
2. **Tests that would have caught B1**: in `tests/screens_smoke.py`, `desks.figures.check_engine()` does not raise;
   the sha256 of `screens/ver.py` equals the registry's `uses` entry; `python3 tests/desk_engine_smoke.py` gets past
   its figures test (run it once and report its last lines; if it fails elsewhere on main as well, say so with the
   same lines from main).
3. **B6, B7: the gaps of the test.** Zero sales give `sp` = 0 (not missing) and negative sales a negative `sp`; for
   every rule of both new screens the cell and the sentence a user sees (unit: `roe` and `lev` in per cent, `sp` as a
   multiple; the sign of a negative figure; the place rounded, not truncated, and not inverted); `v_blo` through the
   company row like `v_grb`; one record and replay pass of both new screens on the test panel with the real engine;
   the status line's count "with every figure" on an invented output where "any" and "every" differ. For the old
   engine (tests only, no code change): the sector floor's boundary, `LIVE_FROM`, the order of ties, the record's
   cut-off day, a sum of exactly zero in `ey`. At least 12 new planted faults of your own caught; a planted fault
   whose pattern is not found exactly once fails the planted-fault run.
4. **B8**: append an "As built (2026-12-30)" paragraph to spec section 10a: where the three forms live and why (the
   desk system's pin, SYSTEM_REGISTRATION_v1 20.1 and 20.9), the edge cases (net cash gives a negative `lev`; zero
   sales give `sp` 0), nothing else changed in the registered text.
5. **Rebase**: when the lead says the feed branch is merged, rebase on main and run the tests again.
6. Tests pass (`screens_smoke`, your planted-fault run, registry check 0 differences); one rehearsal
   (`screens_dry.yml` from the branch). Report counts only: head, the sha256 of `screens/ver.py`, test counts,
   faults caught and missed, the rehearsal's run id and its counts for the two screens, what you chose in point 1,
   anything not done or done differently.

First formation (B5): no code change. The lead merges before the lists of 2026-12-31 are sealed, so both screens
form their first list on 2026-12-31 (A22 item 6, first clause).

## Round 2 (after the second re-read; tests and notes only, no change of a form)

1. Checks that fix, each with its own planted fault that must be caught: a loss larger than equity gives a negative
   `roe` (equity 500, net income -600: -1.2, not missing); total assets missing, and total assets of exactly zero, at
   the latest balance sheet give a missing `lev` although an older balance sheet has a figure; at start-up
   (`[kan] + ver.load() + verx.load()`) a spec skipped in `verified.json` and a spec skipped in `verified_x.json`
   each show exactly once in the status, and loading one file never clears the other's list (the two lists are
   different objects).
2. R6: for every rule of both screens the expected cell text and sentence are written out in the test as text (one
   invented company each), not built with the module's own `fmt` or `MEAS`.
3. R5: either `verx.ACCOUNT_KEYS` is used by the module (the keys set to missing come from it) or it goes.
4. R4 and R9: the as-built paragraph of spec 10a states every missing rule of the three forms as built, and that a
   skipped spec of `verified_x.json` is reported with the file name of `verified.json` (the text is the engine's).
5. Tests pass (`screens_smoke`, the planted-fault run, the registry check, the three feed tests); push. Report counts
   only: head, the sha256 of `screens/ver.py`, test last lines, faults caught and missed.

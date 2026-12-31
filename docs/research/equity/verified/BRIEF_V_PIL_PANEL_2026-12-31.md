# Brief: switch on Pilecki's screen `v_pil` (V04_REGISTRATION A22 item 5)

Written by the lead on 2026-12-31 for an Opus builder. The registered text wins over this brief; where the two
disagree, or where the registered text cannot be met as written, STOP and report before coding around it.

## 1. The registered lines (quoted)

A22 item 5:

> **Pilecki's screen.** The four criteria of `v_pil` version 2 are frozen (hash in `screens/data/verified.json`).
> Before it runs: its field leaves out health plans (SIC 6324), as the note of 2026-12-23 required, and the site's
> data gets banks, insurers and other financial companies from public sources (SEC company facts as filed, the
> Triage price source), under the same floors ($5 a share, $2m traded a day). Places are ranked inside the
> financial sector; a missing figure fails. One try. No other screen's universe changes.

A22 item 6:

> **First paper list.** A screen forms its first list at the first quarter-end scan after its rules are frozen and
> it runs: 2027-03-31 for a screen that starts after the lists of 2026-12-31 are sealed.

A22 item 10:

> **Not done, on purpose:** no back-test of a new screen (P2); no claim of an edge. Tries under P1 stand at 30
> before this addendum.

The note of 2026-12-23 (A20 run record, "Known and left as it is"):

> The field of `v_pil` (not on the site) includes health plans (SIC 6324), which the sector map classes as health
> care: to be corrected before that screen is ever switched on.

The screen as it stands in `screens/data/verified.json`: key `v_pil`, version 2, frozen 2026-12-23, `live: false`,
criteria `ep +`, `bp +`, `c04q -`, `p03 -`, a `focus` field of two SIC ranges, and its `sha`. Read the values there;
do not take a number from this brief or from memory.

## 2. What to build

1. **The field without health plans.** Through `tools/equity/verified/make_spec.py` only (never by hand). The four
   criteria and their sides do not change. Find out from `make_spec.py` and `ver.spec_hash` whether the field is part
   of the hash, and follow A20's own rule for a screen whose spec changes (version number, the entry under
   `earlier`, the pin in `tests/screens_smoke.py`). Say exactly which hashes changed and why; the `sha` of every
   other screen must be the same before and after.
2. **Financial companies in the data.** The runner reads the Triage workflow's cache. Find out, by reading
   `triage/panel.py`, the `qs` package and the workflows, why the cache holds few banks and insurers, and add them
   for this screen only, from the two registered sources: SEC company facts AS FILED (only what was filed by the
   scan day: the project's own as-filed reader) and the Triage price source. The same floors as every screen: the
   constants `MIN_PRICE` and `MIN_ADV` of `screens/run.py`, used, not copied. Every figure of the four criteria comes
   from `ver`'s own code (called, as `verx.py` does), not from a copy.
3. **The rule.** Places are ranked inside the financial sector (read in `ver.Screen` what a `focus` field does and
   say whether that already is this, with the line numbers). A missing figure fails (VERIFIED_CRITERIA_SPEC_v1
   section 7). The fixed screen rule, the first 20 and every other constant stay.
4. **The ninth screen everywhere it must appear**: the picks, the site, the sealed record, the status, the feed.
   Follow what was done for `v_blo` and `v_grb` (`BRIEF_SCREENS_A22_2026-12-30.md`,
   `CHECK_SCREENS_A22_2026-12-30.md`, the A22 run record), including how a new screen's replay is treated; say what
   that treatment was before you repeat it. The artifact's page is not yours to change.
5. **First list.** Implement item 6 as written and say, from the code, what decides whether the first list of
   `v_pil` is the one of 2026-12-31 or of 2027-03-31, and what the lead must do or avoid for either.

## 3. Hard limits

- `screens/ver.py` does not change by one byte (the desk system pins its sha256 and its eighteen forms:
  `desks/figures.check_engine`; `python3 -m desks.engine_cli registry-check` must print 0 differences). Nothing under
  `desks/`, `triage/`, `qs/`, `gm/`, `macro/`, `tools/gm_live/` changes (a push under `triage/` or `macro/` starts a
  workflow). `screens/kan.py` and `screens/base.py` stay as they are unless you first say in your design why that is
  impossible.
- No other screen's universe, eligible count, picks, marks or record lines change. Prove it on the same cached
  inputs: the outputs of the eight running screens before and after are identical apart from run stamps.
- No back-test: no return of `v_pil` is computed to decide anything, and none is printed, logged or read by you.
  Rehearsals run counts-only (`COUNTS_ONLY`). RULE 24.6 of the desk system: never open or print the replay or record
  lines of `v_zla`, or a status that shows them; read a status with `grep` for the named count lines only.
- Both repositories are public: no company named together with a list or a figure in a commit, a log or a status.
  Statuses hold counts. The SEC user agent and every key live in repository secrets: never print or commit one.
- The nightly run (`screens.yml`, limit 60 minutes) must keep its time: state the extra requests and minutes of a
  cold and of a warm run, use an Actions cache of your own (the Triage cache is restored read-only there and is
  never saved by the screens workflows), and keep within the SEC's fair-access limit with the project's fetcher.
- Tests: single smoke tests only (`python3 tests/screens_smoke.py`, your own new test); never the full suite.

## 4. Order of work

1. Read: `CLAUDE.md`; this brief; A22 in `docs/research/equity/V04_REGISTRATION.md`; sections 7, 9, 10 and 10a of
   `docs/research/equity/verified/VERIFIED_CRITERIA_SPEC_v1.md`; the two A22 documents named above;
   `screens/run.py`, `ver.py`, `verx.py`, `base.py`; `tools/equity/verified/`; `triage/panel.py` and what it calls;
   `.github/workflows/screens.yml`, `screens_dry.yml`, `screens_feed_dry.yml`, `triage.yml`; `tests/screens_smoke.py`.
2. DESIGN FIRST: append a section "Design" (at most 60 lines) to this brief on your branch and commit it before any
   code: where each input comes from, what runs each night and what it costs, the caches, the field and its hash,
   the proof that nothing else moves, the first-list logic, what you will test. If the registered sources cannot
   give a figure for banks or insurers (for instance a concept they do not tag), say so there and stop.
3. Build, with a test of your own on invented companies (the field at each edge with 6324 out; both floors at the
   edge; each of the four figures missing; ranks inside the financial sector only; the other screens untouched; the
   first-list date) and its own list of planted faults (`--mutants`; a pattern found zero times or more than once
   is a test error, not a caught fault).
4. Rehearse: at most three runs of `gh workflow run screens_dry.yml --ref <your branch>` and then one of
   `screens_feed_dry.yml`. Compare, by counts only, each of the eight running screens with the live status of the
   same scan day (`git show origin/screens-status:status.md`): universe, eligible, pass all rules must be equal.
   For `v_pil` report universe, eligible, pass, and how many fail on a missing figure, by criterion.
5. Do NOT merge, push to main, start a live workflow or touch the artifact. The lead merges after an independent
   re-read.

Work in your own clone under `/tmp/v_pil/repo`, on branch `agents/v-pil-1` from origin/main. Commit after every step
as `Claude <noreply@anthropic.com>` with messages that start `[skip actions]`, and push the branch each time.

## 5. Report (your final message)

The design in ten lines; files changed; hashes before and after (every screen's `sha`, `ver.py`, the registry
check); tests and planted faults (caught / total); rehearsal run ids and the counts; the nightly cost; what decides
the first-list date; everything that could not be met as written; what you did not check.

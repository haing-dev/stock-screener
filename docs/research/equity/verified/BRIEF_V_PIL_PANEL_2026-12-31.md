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

## Design (builder, 2026-12-31; written before any code)

**Field and hash.** `tools/equity/verified/sectors.py` rule PIL becomes [6000-6323], [6325-6411], [6710-6726] (label,
text and every other rule unchanged; the desk system reads only rule ZLA from that file: `desks/members.zla_ranges`).
`ver.spec_hash` covers the sector ranges (`"sector": {"mode", "ranges"}`), so the hash of `v_pil` must change. By
spec section 10 ("a screen whose set of criteria (or sector rule) changes becomes [a new] version under its key, with
a new hash") `make_spec.py` writes `v_pil` version 3, frozen 2026-12-31, live, criteria and sides as version 2,
`earlier` = [version 1, version 2] (version 2's hash stays on record). `make_text.py` writes "Third version" in its
label. Only `v_pil`'s `sha` changes: `spec_hash` reads nothing but the spec itself and ver's constants. Pins in
`tests/screens_smoke.py`: PIN_SPEC `v_pil`, a new PIN_V2. `screens/ver.py`, `verx.py`, `kan.py`, `base.py`: untouched.
Reading of A22 item 5 noted: "frozen (hash in verified.json)" is read as the four criteria; the hash itself moves,
because the field it covers moves; the criteria cannot change under the new version (test).

**Why the panel holds few financials.** `qs/backtest.company_pass` marks every company of config `exclude_sic`
(banks 6000-6199, brokers 6211-6221, asset managers 6282, insurers 6300-6399, holding companies and funds 6700-6799)
"not screened" unless another route needs it, so `contexts_at` builds no context and `triage/panel.build` writes no
record. Their SEC facts (`cache/bt/facts`, written by `triage/run.step_prepare` for EVERY company of the Triage
universe), filing profiles and price bars (`cache/prices/massive/bt`) are in the Triage cache already.

**Financial rows (new module `screens/fin.py`, for `v_pil` only).** For a scan day d: the companies of the Triage
universe of d (`triage.panel.load_univ`) that the panel of d does not hold, whose SIC (the panel's own profile as of d,
`qs.backtest.CompanyStore`) falls in ver's broad sector "Financials" (6000-6499, 6700-6799 less 6792/6794/6798, so the
same group the screen ranks in; funds and blank-check companies included, the literal reading of "other financial
companies"). Each gets its record from the panel's own code, called, never copied: `qs.backtest.contexts_at` (price
of d, average traded value, split-adjusted 12-month high, `qs.valuation.value` with its share-count and float checks),
`triage.panel.is_us` (10-K filer, common stock, US dollars) and `triage.panel.record` (px; mc only when the share count
checks out; adv; dd; sic; tk; nm; sym). The only new code is the store that hands `contexts_at` the value inputs, read
from SEC facts as filed before d (`qs.pit.facts_as_of`, `qs.extract.CompanyData`) with the calls `qs.metrics.compute`
makes for them (share counts, public float, cash, debt); `compute` itself refuses most banks (no revenue line). A test
checks that these fields equal `compute`'s on the real samples. No network request at all (SEC or prices).

**The screen.** `run.compute` gets an optional `extra` = {screen key: extra panel records}; for `v_pil` its rows are
`run.base_rows(panel + financial rows)` (the floors MIN_PRICE and MIN_ADV inside `base_rows`, used), then
`run.universe` as for every screen; every other screen gets `base_rows(panel)` exactly as now (same object). `picks()`
and `replay()` pass `fin.extra(d)` for d = the scan day. Every figure comes from `ver.account_measures` / `value_of`
through `ver.Screen` (v_pil stays a `ver.Screen`). Ranking: `ver.Screen.screen` groups every non-house row by
`broad_sector` (ver.py lines 306-315: `groups.setdefault(r["bsec"], ...)`, `pct_rank` per group) and the focus
rule is a separate pass/fail (`sector_fail` line 285, `f["sector"]` line 319); with 6324 out every company of the field is in the broad
sector "Financials", so its places are ranks inside the financial sector: nothing to add. Missing figure: `f[c]` is
False when the place is None (line 323). Replay: computed and shown as for every says-and-does screen (spec section
10 and the lead's ruling R7 of 2026-12-30: decides nothing; lists before the first formation are a check); logs and
statuses counts only.

**First list (A22 item 6).** `record()` today seals every replay list from `FIRST_FORMATION` (2026-12-31) on, the
first time it sees it, however late. New: when a screen key enters the ledger for the first time, its first
formation = the first quarter-end from `FIRST_FORMATION` on that no screen of the ledger had sealed when the run opened
it; it is kept in the ledger entry (`first_formation`) and never moved. Screens already in the ledger: unchanged.
So `v_pil`'s first list is 2026-12-31 if a LIVE run with `v_pil` happens before (or in the same run as) the first live
run that seals the 2026-12-31 lists; else 2027-03-31. Site and feed show the ledger's date.

**Lead's ruling, 2026-12-31 (after the re-read):** the rows `fin.py` adds are only companies whose SIC lies in the
screen's own field (its spec's ranges, read from the screen object); the panel's own companies stay as they are.
**Caches and cost.** `cache/screens/fin/<scan>.json.gz` (records of one scan day; fixed once built: facts filed before
d, bars of d; stamped with the module version) in an Actions cache of its own, `screens-fin-v1-` (restored and saved
by `screens.yml`; the dry workflows restore and save under `screens-fin-dry-v1-`). Cold run: the latest scan and each
quarter-end scan of the replay (about 9 scan days); warm run: only a new scan day. Minutes measured in the rehearsal.

**Proof and tests.** `tests/screens_fin_smoke.py` (invented companies, `--mutants`): the field at 6000, 6323, 6324,
6325, 6411, 6412, 6709, 6710, 6726, 6727; both floors at the edge; each figure missing; places inside "Financials" only;
`compute` with and without financial rows gives the eight other screens identical rows; value inputs equal `compute`'s;
first-list date (fresh ledger, 2026-12-31 sealed before, sealed in the same run, kept later); planted faults. Rehearsal:
universe / eligible / pass of the eight running screens equal to the live status of the same scan day.

## Correction round 2 (builder, 2026-12-31)

**A. Test gaps of `screens/fin.py`** (second re-read; the code was found right). `tests/screens_fin_smoke.py` now checks
the guard constant as shipped (read before any check sets its own) and the failure count at which a day of 20, 100 and
400 candidates fails (6, 6, 21); companies with facts but no currency leave `unread` at 0; one or two unexpected failures
reach the log line of `load_or_build` and the status text ("could not be read: n"); invented companies at the lower edge
of each range (6000, 6325, 6710 added; 5999, 6324, 6709 not) through `build()`; `extra()` takes the field from the screen
object and refuses two screens at once. `field` is now required (keyword-only in `load_or_build`, and `build` refuses an
empty field). Nine planted faults added (55 of 55 caught). No record of the rows changes, so `fin-1.1.0` stays.
**B. The added companies in the descriptive blocks.** `fin.on_file(d)`: read only, the kept file of this version and of
`v_pil`'s field for scan day d, or None. `holders-0.2.1`: the companies known = the newest panel's plus those rows (panel
wins); the status says how many come from the rows, or that none are on file. `filings-1.0.4`: only the block of the
screens of `fin.KEYS` sees those rows; every other block is built from the same panel object as before (test: equal with
and without the rows, and equal to filings-1.0.3's output on the same inputs). The feed's code needs no change (it copies
both blocks). Step order checked: in `screens.yml` and `screens_feed_dry.yml` the picks step writes the file before the
13F, holders and feed steps of the same job; no step or cache path changed. Rehearsal 52944621498: holders block 773
companies (706 before), 67 of them from the financial rows; ledger comparison: screens that differ 0.

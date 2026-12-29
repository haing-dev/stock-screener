# Builder's brief: the biotech part of the time-machine test (tm-1.1.0)

You are the BUILDER (Opus). The registered text is
`docs/research/equity/newsys/timemachine/TIME_MACHINE_BIOTECH_ADDENDUM_v1.md` (read it first, whole: every rule you
code is there), on top of `TIME_MACHINE_TEST_SPEC_v1.md` (sections 3-12) in the same folder. The code you extend is
`tools/equity/timemachine/tm.py` (read it whole), its test `tests/tm_smoke.py`, its workflow `.github/workflows/tm.yml`.
Read CLAUDE.md only for the short sections "Hard rules", "Rules that prevent damage" and "Time-machine test T009".

Your clone: `/tmp/tmbio_build/repo`, branch `agents/tm-bio-1.1.0`. Work only there. Commit after every step (author
`Claude <noreply@anthropic.com>`, message starts with `[skip actions]`) and push the branch after each commit.

## Hard rules
1. The five fixed texts `tools/equity/timemachine/briefs/bio_*.md` and `tm_system_v1.txt` are REGISTERED BY HASH
   (addendum section 12). Do not change a byte of them. If a text cannot work as written, stop and report.
2. Nothing of the chain part changes: its briefs, its rules, its stored replies and reports on branches `tm-store`
   and `tm-status` (never delete or overwrite a chain file there; biotech files get names of their own), and
   `tests/tm_smoke.py` must still pass with its existing checks unchanged (you ADD checks).
3. THE REPOSITORY IS PUBLIC. Company names never appear with a reply, a mark, a list or a return in any committed
   file, log, status, commit message or in your report: counts and pooled figures only. Names go only into the report
   sealed with `tools/equity/timemachine/tm_pub.pem`, as the chain part does. Never print a secret.
4. No window ends after 2026-12-15 (the existing guard). No return of the test's companies is read before arm B1 is
   complete; no arm is scored before its calls are complete (addendum section 10): the code must refuse.
5. Do not change `desks/` (hash-pinned; `python3 -m desks.engine_cli registry-check` must print 0 differences),
   `screens/`, `gm/`, `macro/`, `triage/`. Import what you need.
6. The model calls cost the user's allowance. YOU START ONLY: the count step and the ten test calls (below). Nothing
   else is started by you.
7. Do not run the full suite `tests/run_tests.py`. Run `tests/tm_smoke.py` and the registry check. Keep outputs short.

## Milestone 1 (do this, start the two runner steps, then STOP and report)

- Version `tm-1.1.0`. Whether the biotech code sits in `tm.py` or in a new `tmbio.py` beside it that imports `tm`
  is your choice; the chain part's behaviour must not change.
- Companies (addendum 3): the panel at the stand, SIC 2833, 2834, 2835, 2836, 8731. Step `bio-count`: prints the
  count, how many are still in the panel's newest file, how many have a company file (the pack builder), the count by
  SIC code, how many get at least one sentence in the events block, the median words of the block. Fewer than 60
  companies: say so and stop.
- The events block (addendum 4): fix the two term lists in the code NOW (timing terms such as: expect, anticipate,
  plan to, on track, by the end of, first half, second half, quarter names and years 2025 / 2026, PDUFA, target
  action date; trial or regulatory terms such as: topline, top-line, data, readout, results, phase 2, phase 3,
  pivotal, registrational, NDA, BLA, sNDA, approval, FDA), sentence splitting, the caps of 40 sentences and 700
  words, report order. Print both lists in the as-built note.
- Arms N and B1: calls, validation of replies (the fields and ranges of `bio_name_v1.md` and `bio_doc_v1.md`; the
  quote rule of the chain part for `lead_quote`, `event_quote`, `runway_quote`: a quote that is not found makes that
  quote void, not the reply; an `event` outside the four words is invalid), storage as the chain part stores replies
  (sealed), resumable, the usage-limit stop of tm-1.0.5.
- THINKING OFF for haiku45 (addendum 2): find how the tool switches extended thinking off for one call (an
  environment variable such as MAX_THINKING_TOKENS=0, or a flag; print the tool's own help lines that mention
  thinking or effort in the test step's counts-only status) and use it for haiku45 in the biotech arms only. The
  chain part's calls stay as they were.
- Step `bio-test`: the ten test calls of addendum 2 (five N, five B1, haiku45, the first companies by
  sha256("tm-bio-test|" + SEC number)); status prints per call: tokens in, tokens out, whether the reply stream held
  thinking, seconds, valid or not; then the ESTIMATE of the whole run from the addendum's arms: calls per arm x
  tokens per call (for arms not yet measured use B1's tokens for B2, N's for E, and 6,500 a call for L; V taken as
  45% of the companies until B1 has run), in a small table, per model.
- Workflow `tm.yml`: accept the new steps and the new plan items for `chain` (`bname:<reader>[:sample]`,
  `bdoc:haiku45`, and for milestone 2 `bev:<reader>`, `bdoc2:opus46`, `blabel:sonnet55`, `bscore:<part>`); the
  three-minute live status as now, in a file of its own for biotech.
- Tests in `tests/tm_smoke.py` (added): the five texts' hashes; universe rule; the events block (both term lists,
  caps, order) on invented text; reply validation for N and B1 incl. a void quote; the test-call order; the refusal
  to read returns before B1 is complete; names never in the status. At least 15 planted faults of your own caught.
- Then, from your branch: `gh workflow run tm.yml --ref agents/tm-bio-1.1.0 -f step=bio-count`, read the status
  (`git fetch -q origin tm-status && git show origin/tm-status:<your biotech status file>`), then
  `-f step=bio-test`, read it. If `gh workflow run` answers 404 right after a push, look at `gh run list` first.

### Report for milestone 1 (short)
Branch and commit; test counts; planted faults caught; the count step's lines; the test step's per-call tokens with
thinking off (and how it is switched off); the estimate table; anything that did not work. No company name.

## Milestone 2 (only when the lead says go)
Arms E, B2 and L (addendum 5: the event set V, the cap of 120 by hash, the excerpt rule for L with the SEC reads of
8-K press-release exhibits filed after the stand and on or before 2026-11-30, cached in the sealed store), the lists
of section 7, every statistic of section 8, the two labels of section 9 with the 5% rule of section 6, the sealed
names report (one row per company: identity, flags, B1 fields, event statement, each forecast, the label with its
quote, returns by window and part, list memberships), tests for each rule with at least 25 planted faults caught,
and the as-built note `docs/research/equity/newsys/timemachine/TM_BIOTECH_AS_BUILT.md`.

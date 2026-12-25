# Brief for the builder: the desk engine and its ledger (plan step 5), version engine-1.0.0

You build code from a written rule. Do not clone anything and do not read the long project handoff: your clone is
ready at /tmp/engine_build/repo (branch agents/engine-1.0.0, cut from main at the commit that holds the rule).
Commit there. Do not push. Work alone: no other agents. No web. Nothing on the user's PC.

## The rule
docs/research/equity/newsys/SYSTEM_REGISTRATION_v1.md: sections 2 (desks), 3 (ledger), 4 (registry), 4a and 16
(purchase signals; the weighted form is the count P1n), 5 and 19 (family weights at the start: purchases 40 all on
P1n, figures 40, judgment 10, sector drivers 10; what passes on when a signal cannot be computed), 6 (combiner), 7
(paper portfolio), 17.1, 17.2, 17.4, 17.5 (size groups, size-matched line, plain books, shadow judges' plain books),
18.2, 18.3 (random books, figures book), 20 (figure composites), 21 (sector drivers), 22.13 to 22.16 (which judgment
outputs are in use at a scan), 24 (ledger, months and returns, the random books' numbers; all of it). Where the rule
is silent, choose the plainest reading and write the choice down in docs/research/equity/newsys/ENGINE_AS_BUILT.md
under "Choices". Do not go beyond the rule. If the rule contradicts itself, stop on that point, build the rest, and
report it.

## Your files (another builder works beside you on the judgment round: touch nothing else)
- desks/registry.json: the starting entries of section 4 as fixed by 4a, 16, 19, 20.8, 20.9, 21, 22.14: id, family,
  desks, kind (level, event or count), plain definition, code file and function with sha256, date added, id of its
  opposite, status. Append-only from then on; a test refuses an edited or deleted entry.
- desks/figures.py: the composites of section 20 from screens/ver.py (import it; do not copy or change it).
- desks/drivers.py: the sector drivers of section 21 from the SEC's company-facts file. Keep the fetch (qs.sec
  FACTS_URL through qs.sec.SECClient; user agent from qs.config.load_config), the cut "filed before the scan day" and
  the three-month quarter figures inside this file (see durations, qval, year_before in
  tools/equity/judge/pilot.py; do not import the pilot, and do not create desks/secfacts.py: the other builder does).
- desks/combine.py: section 6 with 16's count kind and 20.7's rule for equal values: x of every signal, family
  scores, standardising, the cut at 3, the combined score, the tie rule, and section 5's passing-on, with what was
  passed on reported.
- desks/book.py: section 7 (N, keep and fill, weights by score over volatility, cap, no cash, the net line), 17.1,
  17.2, 17.4, 17.5, 18.2, 18.3 and 24.1 to 24.4, 24.15 to 24.17: size groups, size-matched line and excess, plain
  books, the figures book, the 1,000 random books with their numbers and their sealed text, months and returns
  with the fill, volatility, traded value and cost. The worked example of 24.15 is a unit test.
- desks/ledger.py: 24.5 to 24.14: what a scan may read, one run, part 1 before part 2, the time limit, 'sealed
  late', a scan that is not made, the folder in two parts, sealed and clear files, manifests with the hash chain,
  restated returns, the password change. Layout: branch desk-record, folder <desk id>/<scan day>/part1/ and part2/,
  each with manifest.json. Sealing as screens/run.py seals its record (read its Sealer; you may import it).
- desks/engine_cli.py: `python -m desks.engine_cli scan|seal|returns|ledger-check ...` (do not touch desks/run.py).
  `scan --dry` writes nothing to the ledger and prints a counts-only status. `ledger-check` verifies the hash chain
  without the password.
- Inputs from the other parts. Purchase signals of a scan: the feed's own output tables (read
  docs/research/equity/newsys/PURCHASE_FEED_AS_BUILT.md and desks/run.py for where they are; do not change the feed).
  Judgment outputs: the other builder provides
  `desks.judge.outputs_in_use(desk, scan) -> {"closed": time or None, "seats": {seat: {SEC number: output}}, "hashes": {...}}`;
  build and test against a stand-in with that shape, and treat a missing module as "no judgment outputs" (section 5
  then passes the weight on).
- .github/workflows/desk_scan_dry.yml: by hand only; restores the Triage work cache read only (as
  .github/workflows/judge_pilot.yml) and the feed's cache (as .github/workflows/desk_feed_dry.yml); runs `scan --dry`
  for a scan day and pushes a counts-only status to branch desk-scan-dry. No ledger write, no schedule.
- tests/desk_engine_smoke.py (add one line for it to tests/run_tests.py): invented companies, accounts, returns and
  purchases only; a check for every paragraph the code carries out, named by its number; planted-fault copies of
  each module (each must make the test fail), among them the faults the ledger's referee lists: a return that ended
  after the scan day changes part 1 (run part 1 twice on returns that differ only after the scan day: every hash
  must be the same); zero in place of the fill; a -30% stand-in sealed as a return; the 16 hex digits read in another
  order; k or the SEC number with leading zeros; the month that ends at the scan used for volatility; part 2 written
  before part 1; a random book's weights computed again instead of read from the sealed text; a second draw or a
  fresh deal of the random books; size thirds in place of groups of 8; a ledger file changed after sealing.
- docs/research/equity/newsys/ENGINE_AS_BUILT.md: files with sha256, how to run, every choice, what is not built
  (the yearly weight rule 17.3 to 17.9 and the reading rule 18.4 to 18.7 run first in January 2028: say what the
  ledger keeps for them and leave their code for a later version).

## Rules of the craft here
- The repository is public. Anything printed, logged or committed in clear holds counts only: no company, ticker,
  score, weight or return. No secret is printed.
- "Before the scan day" is strict: filed < scan day. A scan reads no return that ended after its scan day (24.5).
- The random books' numbers come from the sha256 text of 24.15 and nothing else.
- Invented data only in tests. Do not read the return files of real companies at all.
- `python3 tests/run_tests.py` must end as on main (one known failure: gm_sources_smoke T6).
- At the end reply with: the commit, files with line counts, the number of checks, the planted-fault counts, each
  choice in one line, anything in the rule you found unclear or contradictory, and your token use.

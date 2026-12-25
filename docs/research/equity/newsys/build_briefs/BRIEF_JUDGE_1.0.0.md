# Brief for the builder: the judgment round of the equity desks (plan step 4), version judge-1.0.0

You build code from a written rule. Do not clone anything and do not read the long project handoff: your clone is
ready at /tmp/judge_build/repo (branch agents/judge-1.0.0, cut from main at the commit that holds the rule). Commit
there. Do not push. Work alone: no other agents. No web. Nothing on the user's PC.

## The rule
docs/research/equity/newsys/SYSTEM_REGISTRATION_v1.md: section 22 (judgment in detail) and section 23 (the
clean-window test, T008) are what you build. Context: sections 2, 4, 5, 6, 9, 17.1, 17.2, 17.4, 17.5, and of section
24 (the ledger) paragraphs 24.1 to 24.7. The three texts the models get are desks/briefs/judge_v1.md, name_v1.md and
system_v1.txt: use them as they are, never edit them. Where the rule is silent, choose the plainest reading and write
the choice down in docs/research/equity/newsys/JUDGE_AS_BUILT.md under "Choices". Do not go beyond the rule. If the
rule contradicts itself, stop on that point, build the rest, and report it.

## Your files (another builder works beside you on the desk engine: touch nothing else)
- desks/secfacts.py: one company's SEC company-facts file (qs.sec FACTS_URL through qs.sec.SECClient; user agent from
  qs.config.load_config) and its submissions file, kept in a per-run cache folder; the cut "filed before the scan
  day"; the stored shape of qs.extract.facts_subset so that qs.extract.CompanyData works on it; three-month quarter
  figures (see durations, qval, year_before, quarters, company_data in tools/equity/judge/pilot.py: copy what you
  need, do not import the pilot).
- desks/packs.py: the packs of 22.2 to 22.6 (full, figures, name), the chance lines, the name of the day, the plain
  character table of the quote rule, sha256 identity. The text reader starts from the pilot's (html_text, section,
  first_words, competition). The pilot's reader finds a business section of 800 words for only about 84% of the
  desk: improve it where you can show the failing layout on invented text, and say what you changed. The desk's
  companies at a scan come from the Triage panel by section 2 (see field() in the pilot).
- desks/ai.py: one tool-less run of the Claude command line tool, after macro/forecasts/ai.py (read it, do not
  import it): 22.8 and 22.9. The binary comes from $DESK_CLAUDE_BIN (default 'claude') so that tests use a stub.
- desks/judge.py: a round (22.11 to 22.16, 22.18, 22.19, 22.22): who is called, in which order, carrying, the second
  judge, decoys and their reading at fixed counts, usable outputs, the 80% rule with its size-half test, the drift
  line, the cost guard, the close of a round, and the store of 22.23 (sealed with the site password as screens/run.py
  seals its record: read its Sealer; you may import it). Also this function, which the engine will call:
  `outputs_in_use(desk, scan) -> {"closed": time or None, "seats": {seat: {SEC number: output}}, "hashes": {...}}`.
- desks/judge_score.py: outcomes by script (22.17) and the T008 report (23.5 to 23.9), with the refusal of 23.4: it
  does not score before part 1 of the 2026-12-31 scan is sealed or 2027-01-31 has come. The ledger is built by the
  other builder; its layout is: branch desk-record, folder <desk id>/<scan day>/part1/manifest.json (and part2/).
- desks/judge_cli.py: `python -m desks.judge_cli packs|rehearsal|round|status|score-t008 ...` (do not touch
  desks/run.py). The rehearsal is exactly 22.21.
- .github/workflows/desk_judge_dry.yml: by hand only (inputs: step, scan, budget). It restores the Triage work cache
  read only (as .github/workflows/judge_pilot.yml), keeps its own Actions cache (key desk-judge-v1-), installs the
  pinned command line tool as .github/workflows/forecast_dry.yml does, passes CLAUDE_CODE_OAUTH_TOKEN, SEC_USER_AGENT
  and the site password as .github/workflows/screens.yml does, pushes sealed files to branch desk-judge-store and a
  counts-only status to branch desk-judge-dry. No schedule.
- tests/desk_judge_smoke.py (add one line for it to tests/run_tests.py): invented companies, filings and facts only;
  a stub command line tool that prints canned stream-json; a check for every paragraph of 22 and 23 that code
  carries out, named by its number; planted-fault copies of each module (each must make the test fail).
- docs/research/equity/newsys/JUDGE_AS_BUILT.md: files with sha256, how to run, every choice, what is not built.

## Rules of the craft here
- The repository is public. Anything printed, logged or committed in clear holds counts only: no company, ticker,
  score of a company or quote. No secret is printed; mask e-mail-like strings in any log tail a workflow shows.
- "Before the scan day" is strict: filed < scan day.
- Every draw is a sha256 of a fixed text that the rule gives. No other randomness, except resampling with a seed
  fixed in the code.
- A stopped round continues; a finished (seat, pack) is never called twice.
- Invented data only in tests. Do not read the return files of real companies at all.
- `python3 tests/run_tests.py` must end as on main (one known failure: gm_sources_smoke T6).
- At the end reply with: the commit, files with line counts, the number of checks, the planted-fault counts, each
  choice in one line, anything in the rule you found unclear or contradictory, and your token use.

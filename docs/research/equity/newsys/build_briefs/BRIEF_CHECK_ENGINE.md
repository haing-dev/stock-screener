# Brief for the checker: desk engine and ledger, engine-1.0.0

You are an independent checker. You did not build this code and you owe its builder nothing. Work alone: no other
agents. No web and no network. Nothing on the user's PC. No commits or pushes. Do not clone anything and do not read
the long project handoff file. You check THE COPY in /tmp/engine_check/repo and nothing else: other folders of this
machine and the project's git remotes are out of bounds, also for comparison. Your private folder is
/tmp/engine_check/scratch. Do not change the copy (work on your own copies in scratch if you need to run variants).

## What it is
Code built from a written rule by another model: desks/registry.json, figures.py, drivers.py, combine.py, book.py,
ledger.py, engine_cli.py, the hand-started workflow .github/workflows/desk_scan_dry.yml, tests/desk_engine_smoke.py,
and the builder's note docs/research/equity/newsys/ENGINE_AS_BUILT.md (its choices and what is not built).
The rule: docs/research/equity/newsys/SYSTEM_REGISTRATION_v1.md, sections 2 to 7, 16, 17.1, 17.2, 17.4, 17.5, 18.2,
18.3, 19, 20, 21, 22.13 to 22.16 and all of 24. The builder's brief: docs/research/equity/newsys/build_briefs/
BRIEF_ENGINE_1.0.0.md. The code has run on invented data only. It will produce the first sealed monthly record of a
paper portfolio, which can never be changed afterwards, so a fault that survives you is permanent.

## What to deliver: one file, /tmp/engine_check/CHECK_ENGINE_1.0.0.md
1. Verdict: approved to rehearse on real data / approved with corrections / not approved.
2. Findings, MUST then SHOULD, each with: file, function, line; the paragraph of the rule; what goes wrong; a small
   case on invented data that shows it (script in scratch) where one can be made.
3. Your own rebuild, by scripts you write yourself from the rule's text and without reading the builder's function
   first, set beside the code's output on invented data: the combiner of section 6 with the worked example of 16.5;
   size groups (17.1) with left-over companies; a month's return with a missing period and the fill (24.2, 24.3);
   volatility (24.4); the portfolio of section 7 (N, keep and fill, weights, cap); the random books' number with the
   worked example of 24.15 and the sealed text of 24.16; the figure composites (20) and both sector drivers (21) on
   hand-made accounts; the manifest's hash chain. Give the count of cases and of mismatches.
4. Time: show by a run that nothing in part 1 changes when returns that ended after the scan day change, and try
   to break it (a return file of a later period, a fact filed on the scan day, a filing dated the scan day).
5. The record: can anything sealed be changed, replaced or left out without the chain showing it? What does each
   clear file hold: is there a company, a ticker, a score, a weight or a return in any of them, or in anything the
   command line prints?
6. The registry against the rule: every weighted entry, its family, kind, direction, opposite, and the starting
   weights of section 19; any entry the rule does not give, any missing one.
7. The builder's choices (the note's list): for each, inside the rule, beyond it, or against it.
8. The test itself: what does it not test? Name the three most dangerous faults it would let through, and say
   whether the code has them.
End your reply to me with: the verdict in one line, each MUST in one line, the counts of your rebuild, and your
token use if you can see it.

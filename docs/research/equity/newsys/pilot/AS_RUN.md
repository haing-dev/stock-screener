# Judgment pilot: as run (written before the scoring run; no outcome seen)

Packs: workflow run 51384754101 (2026-12-23), 40 packs, 164,125 words; INTC and TER skipped by the registered rule
(business section not found by the script). Field 175 companies at the 2026-06-30 scan, 149 at 2024-12-31.

Forecasters (agents of the lead's chat; each got one task file naming its inputs and one output path):
- A1/A2 memory probes: one agent per model (Opus, Sonnet, Fable) for both lists.
- B1 text + figures: per model, batch 1 by one agent, batches 2+3 by one agent, batches 4+5 by one agent.
- B2 repeat: Opus, one fresh agent, batches 1+2 (16 companies), as registered.
- B3 figures only: Sonnet and Opus, one agent each for all 40.

Departures from the registration, all made before any outcome was computed:
1. Batches 2+3 and 4+5 were given to one agent each (16 packs) to cut the token cost: every agent of this chat carries
   about 185,000 tokens of standing context before it reads a pack. The registration named five batches of 8 but not
   one agent per batch. The repeat arm therefore compares a 16-pack agent with an 8-pack and a 16-pack agent.
2. Probe A1 asks the model to stand on 2024-12-31 "as in a back-test" (the brief BRIEF_A.md), which is the case a
   back-test of AI judgment would be in.

Rule breaks reported by the agents themselves: one Sonnet agent ran one shell command (byte counts of its 16 input
files). No agent reported using the web or reading another file. Every 'outside' field says "none".

Pack defect found by a forecaster: one pack's quarterly table ends a quarter before its own quarterly-report text
(the report was filed on the as-of day; the table keeps figures filed before it). The scorer uses the table's last
line as the reference, which is what the brief told the forecasters to use.

Quote check by script (tools/equity/judge/pilot.py quotes), before sealing: see QUOTES.txt.
Agreement between arms (no outcome involved): see AGREEMENT.txt.

Sealing: this commit holds every forecast file. The Fable name-only probe (A1_fable, A2_fable) was still running
when the first scoring run was started (its agent sees no outcome and its files are not edited by the lead); if it
arrives it is added in a later commit and the scoring run is repeated unchanged.
Fable forecasters noted in 'outside' (8 companies) that the project notes loaded into every agent state the S&P 500
index fund's return to November 2026; they report not using it. No company-level fact after 30 June 2026 was reported.

Later the same day: the Fable probe finished (it had been running 32 minutes) and its two files were added unchanged;
the scoring run was repeated. Scoring runs: 51391070576 (first), 51391637124 (section C added: descriptive, written
after the first run, forecast files untouched), and the run after this commit (Fable probe included).
Leaks in the pack builder reported by the Fable probe agent: the field lists are in order of market value at the
formation date (as-of information, but more than "name only"), and company names are the current ones, not the names
on the as-of day (one name shows a takeover that closed later). To be fixed in the builder before any further use.

# First runs of the merged desk code on real data (26 December 2026)

Written by the lead. Counts only: nothing here names a company, and no return was read or computed. Nothing was
sealed: no scan, no round and no part 1 exists. The status of every run is copied into `rehearsal_2026-12-26/`.

## In one paragraph

All three pieces of the new system ran on real data for the first time, on the code that is on main: the purchase
feed, the judgment round's technical rehearsal and the engine. No fault was found in any of them. The engine's own
dry run refused the day 2026-11-30, which is the rule of 24.6 at work (a signal counts only when its definition was
on main before the scan day), so it was run once more through a reading aid that sets that one rule aside in memory.
Two things worth knowing came out: the weighted purchase signal ranks the desk's companies largely by size (rank
correlation 0.75), and 17 of 164 companies get no full judgment pack because the reader finds almost nothing under
"Business" in their annual report.

## What ran

| # | What | Run | Result |
|---|---|---|---|
| 1 | Purchase feed, scan 2026-11-30 (feed-1.3.2) | 51910229273 | complete in 0.7 minutes on the cache |
| 2 | Judge's technical rehearsal (22.21), stand 2026-06-30 (judge-1.0.3) | 51910231786 | 50 of 50 calls valid |
| 3 | The feed's EDGAR reader on real filings (probe) | 51910845234 | 80 of 80 filings gave a table |
| 4a | Engine dry scan, 2026-11-30 (engine-1.0.4) | 51910923017 | refused by 24.6, as it must |
| 4b | Engine rehearsal, 2026-11-30, definition dates set aside | 51912262233 | ran to its end in 65 seconds |
| 5 | Judgment packs at 2026-11-30 (no model call) | 51912982530 | 147 of 164 companies get a full pack |

Runs 3, 4b and 5 use reading aids written by the lead on 26 December, outside `desks/`
(`tools/equity/desk_cover/edgar_probe.py`, `engine_rehearsal.py`, `pack_cover.py`, each with a workflow started by
hand). They call the registered code without changing it: `python3 -m desks.engine_cli registry-check` prints 0
and 0 after each commit. No sealing run imports them.

## 1. Purchase feed (feed-1.3.2), read against spec 13.16

| Line of 13.16 | Expected | Found |
|---|---|---|
| Identifiers refused by the look-up service | 0 | 0 |
| Old matches checked from their own cache line, no request | most | 6,848 |
| Old matches asked again | few | 38 (all came back "no company") |
| Name guard: matched stocks that fail on the first filed name | about 7 | 7 = 3 no longer matched (matched stocks 4,150 -> 4,147) + 4 still matched by the two readings of 13.15 |
| Records without a reason word | near 0 | 0 EDGAR records in this run; 0 of 80 in the probe |

The guard refused 38 identifiers in all, 11 of them with a stock security type. The count of matched stocks fell by
3, which fits 3 of the 11 having been matched stocks before; the other 8 have a stock security type but were not on
the feed's list of stocks. Signals at 2026-11-30, now on the right panel (3,194 companies; desk 164): P0 for 141 desk
companies, P1 for 96. Pickers 2,183, specialists 589.

## 2. Judge's technical rehearsal (22.21)

12 companies, 50 calls and the date probe, all valid at the first try.

| Seat | Model | Calls | Valid | Quotes found | Tokens per call, in / out |
|---|---|---|---|---|---|
| Judge | Opus | 12 | 12 | 48 of 48 | 10,488 / 1,102 |
| Second judge | Sonnet | 12 | 12 | 45 of 48 | 10,491 / 374 |
| Figures-only shadow | Sonnet | 12 | 12 | not read | 2,306 / 220 |
| Name-only shadow | Sonnet | 12 | 12 | not read | 1,670 / 267 |
| Decoy | Opus | 2 | 2 | 8 of 8 | 10,612 / 1,108 |

- The date probe answered `{"date": "2026-12-26"}`: the tool tells the model the real date. The clean-window test's
  report repeats this (23.7 a).
- No call was stopped for a wrong model (the comparison of model names works with the tool's real answers).
- No fault of form was found, so no text was corrected. **The three texts are not frozen yet.** The freeze (registry
  `frozen_texts` and a row in CHANGES.md) comes with the next correction round and before the first round and the
  clean-window test's calls, which is the registered order.
- One harmless warning from the page parser (an annual report with an XML first line).

## 3. The feed's EDGAR reader

127 13F-HR filings were filed between 1 and 23 December by 42 filers. A fixed sample of 80 was read with the feed's
own reader: 80 tables read, none without a table, none failed, 0.4 seconds a filing. The feed's limit (more than 25
and more than 2% without a table) is far away. This was the reader's first meeting with real filings; its first use
inside the feed is the run for the scan of 2026-12-31.

## 4. The engine

The dry scan for 2026-11-30 passed every registered check and then refused: "no figure signal can be computed".
Every entry of the registry is defined on 24 or 25 December, so on an earlier scan day nothing counts (24.6). That
is right, and it means that the engine cannot be tried on real data before the panel of 2026-12-31 is on file. The
rehearsal sets the definition dates aside in a copy of the registry in memory and runs the engine's own dry scan.
**It is not a scan and nothing in it may be read as one.**

- Registered checks (24.21): 164 companies against a minimum of 82; accounts read for 164 of 164; company-facts
  files 164 of 164; the feed's complete output read; 24 return files, none missing; a volatility of their own for
  164 of 164.
- Weighted signals with a value (of 164): P1n 164, F1 164, F2 159, F3 164, S1 153, S2 118. No weighted signal was
  empty. Judgment: none (no round for that day, texts not frozen), so its 10 points passed to figures: weights in
  force P 40, F 50, S 10.
- Forms of the three weighted composites: 135 to 164 companies each; the thinnest are s02 (135), s01 (140), roc
  (143), b01 (145).
- Size groups: 20 groups of 8 and one of 4. Book: 40 names, weights add up to 1, none above the 5% cap. 1,000 random
  books dealt.
- **Rank correlation of P1n with market value: 0.75.** 68 desk companies have no running purchase by a specialist,
  29 have one, 11 have two and 56 have three or more. The count mostly orders the desk by size: large companies are
  bought by many funds. This is the lean that 16 and 18 expected and that OPEN-M asked to be printed. The reading
  rule already deals with it (size groups of 8, the size-matched line, random books dealt inside size groups). It
  still means that the 40 points on purchases will pull the book towards the desk's largest companies.
- Time: 65 seconds (31 for the SEC's company-facts files, 26 for the live screens' match scores).

## 5. Judgment packs at 2026-11-30

- 147 of 164 companies get a full pack (90%): 79 of 82 in the larger half, 68 of 82 in the smaller half. Rule 22.15
  needs a value for half of each half, so there is room.
- The other 17 are all "business section under 800 words", and in all 17 the reader found fewer than 200 words. That
  looks like the section not being found (a contents line, or a report that sends the reader elsewhere), not like
  short sections. It is a fault of the reader, not of the rule. To look at in the next correction round, by counts
  on the runner, before the first round.
- A full pack has about 4,200 words. 129 of 147 have a quarterly report after the annual one. Sales chance asked for
  143, margin chance for 135.
- Building all packs took 290 seconds.

## What the January judgment runs will use (measured tokens per call times the calls)

| Run | Calls | Opus | Sonnet | In all |
|---|---|---|---|---|
| First live round (164 companies, 147 full packs, 8 decoys, second judge on a fifth) | about 495 | 1.8M | 1.0M | about 2.8M |
| Clean-window test T008 (175 companies at 2026-06-30, 20 decoys, the judge model's name-only probe) | about 715 | 2.4M | 1.1M | about 3.5M |
| A later monthly round (only companies with a new report are called again; rough) | about a third | | | about 0.9M |

## Seen on 26 December (for the record of what was known when)

The lead has now seen, for the scan day 2026-11-30: the counts above for every weighted signal, form and driver, the
rank correlation of P1n with market value, the split of P1n, the size groups and the books' sizes. No score, weight
or return of a company, and no return of a list. From here, a change to the form of a signal, to a composite, to a
threshold of 24.21 or to the book rule is a change made after these counts and needs a referee's note first.

## Not done

1. The held independent read of main (sealing path, round, clean-window test, round 3 of the merge) and a referee's
   word on the open points: one Fable-high agent, from 30 December; reminder set for 2 January.
2. The correction round after it, with the freeze of the three texts and the business-section reader.
3. From about 5 January (panel of 2026-12-31 on file): the feed for 2026-12-31, the first live round (to be finished
   by 10 January), the engine's dry scan, then the one sealing run before Friday 29 January 00:00 UTC.
4. The clean-window test's calls, after the first round; its scoring only after part 1 is sealed.

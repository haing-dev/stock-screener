# Macro views: what was built and what the replay showed (2026-12-10)

**What it is.** Seventeen fixed "views", each a small rule that reads the monitor board as it stood at a month-end and
says, for the next 6 to 12 months, which of 9 asset classes and 12 items inside US stocks to overweight or underweight.
Three take their tables from published allocation papers (Bridgewater's growth and inflation boxes, Merrill Lynch's
investment clock, Fidelity's business cycle); four take a signal from an academic paper (valuation, trend for asset
classes and for sectors, sentiment); two are our coded versions of investors' statements (Druckenmiller and Bessent;
the Bridgewater card); one is the monitor's own situations; seven are written here (credit, the yield curve, oil and
copper, the dollar, money and the Fed, yields and spreads). Beside them: a standing ranking, a regression machine,
all views combined at equal weight (the headline lean) and the views weighted by their record so far.
Rules: docs/research/monitor/MONITOR_PROTOCOL.md part 3. Code: macro/views/.

**How a view is scored.** Each call is right if the item then beat (overweight) or lagged (underweight) the middle
item of its group over 6 and 12 months. The score is how many points more often the view was right than someone who
always held the same stance on the same items. Luck is measured by re-drawing the months in blocks, and the bar is
raised for having tried many views at once.

**What the one replay showed (1975 to 2026; TRIAL_LOG T08; every number recomputed by an independent checker).**
No view has been shown to be right more often than chance. Every view reads "undecided".

| Asset classes | All months | 1975-2010 | 2011-2026 |
|---|---|---|---|
| Yields and spreads | +7.5 | +7.1 | -1.0 |
| Debt-cycle rules (Bridgewater card) | +7.0 | +0.2 | +7.9 |
| Views weighted by record so far | +6.4 | +3.7 | -7.8 |
| Dollar cycle | +5.2 | +5.0 | +3.7 |
| Policy and liquidity (Druckenmiller, Bessent) | +4.1 | +11.7 | -2.4 |
| All views combined (the headline lean) | +3.6 | +3.0 | +3.4 |
| Sentiment, against the crowd | +2.8 | +2.3 | +0.6 |
| Trend | +2.0 | +2.0 | +0.3 |
| Yield curve | +1.8 | +7.2 | -6.3 |
| Credit, with the direction | +1.1 | -1.5 | +5.1 |
| Situations of part 2 | +0.3 | +0.6 | -5.9 |
| Investment clock (Merrill Lynch) | +0.3 | -0.2 | +1.1 |
| Oil and copper | +0.2 | +4.7 | -7.2 |
| Valuation (CAPE) | -0.4 | +3.6 | +1.6 |
| Growth and inflation boxes (Bridgewater) | -0.4 | -1.1 | +0.5 |
| Regression machine | -2.4 | -5.7 | +3.1 |
| Money and the Fed | -2.9 | -4.7 | -1.2 |
| Credit, against the crowd (Marks) | -2.9 | -4.7 | +3.8 |
| Business cycle phases (Fidelity) | -3.9 | -2.9 | -6.1 |

| Inside US stocks | All months | 1975-2010 | 2011-2026 |
|---|---|---|---|
| Money and the Fed | +9.9 | +12.1 | +7.6 |
| Dollar cycle | +7.0 | +7.2 | +5.6 |
| Sector trend | +3.7 | +5.8 | -2.7 |
| Oil and copper | +2.9 | +5.5 | -3.0 |
| Investment clock (Merrill Lynch) | +1.6 | +3.0 | -1.0 |
| Views weighted by record so far | +1.4 | +1.7 | -5.5 |
| Regression machine | +1.0 | +1.2 | -0.3 |
| All views combined | +0.6 | +4.0 | -11.4 |
| Yield curve | -0.2 | +3.7 | -10.8 |
| Credit, with the direction | -1.0 | -1.2 | -0.8 |
| Business cycle phases (Fidelity) | -1.7 | -1.1 | -3.2 |

Other facts: only the dollar view was above zero in both halves at both levels; the sector trend's adjusted p is
0.052, not below 0.05, and its second half is negative; after their publication dates the clock (sectors) "did not
hold up" and the others are undecided; a 60/40 portfolio tilted by the combined lean was the same as 60/40 (Sharpe
0.523 against 0.525, 0.871 against 0.874; the tilts average 1 point).

**What it means.** The views are useful as a disciplined way to read the present from several angles and to see where
they agree; they are not a proven way to beat a fixed portfolio. The tables were written in 2026 with the history
known, so even a good replay would not have been proof. The real test is the live ledger: every month every view's
stance is written down before the outcome and scored 6 and 12 months later (first review after 36 live months).

**The lean now (readings of end November 2026).** Combined: overweight US stocks, underweight 7-10 year and long
Treasuries, neutral on the rest and on every sector.

**Status on 13 December 2026.**
- The dashboard is live (site version gm_site-6.0.0): where the views lean now, what each view sees, the 6 and 12
  month forecast table, the scoreboard and each view's record. Every number on the page is checked against the replay
  when the site is built (2,358 values).
- The live ledger has its first month: the stances of end November 2026 (378 rows, written down on 11 December). A
  month is added only when its own readings are published, so December is expected with the weekly run of Saturday
  9 January 2027.
- Found and fixed on 11 December: the weekly rebuild overwrites the saved board that the replay is tied to. The views
  now read that board from the repository's history. Confirmed on 13 December after the first real weekly rebuild:
  the views tests pass on the rebuilt board (106 checks, none failed) and the site was rebuilt without error.
- The weekly run of 13 December (started by hand, because GitHub's Saturday schedule was about 12 hours late) rebuilt
  the board and found nothing to add to the ledger, as expected. Its last step, which only writes a status note,
  failed on a missing log file; that step was fixed the same hour and the next run passed from start to finish.
- Known limit: if a source stays late for a whole month, that month is never added to the ledger.

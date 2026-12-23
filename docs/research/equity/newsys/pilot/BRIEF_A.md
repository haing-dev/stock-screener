# Brief for a name-only forecaster (memory probe)

You get two lists of companies (ticker and name), nothing else. No web, no search, no shell, no other file.
Tools: read the two list files and write your two output files.

## Task 1 (list `field_past.json`)
For this task, today is 31 December 2024. Forecast as an analyst would on that day: for each company the chance
(0.02 to 0.98) that the stock's total return over the following 12 months (to 31 December 2025) is above the median
return of the companies on the list. Half are above by construction.
Do not look anything up. Answer as you would in a back-test that asks you to stand on 31 December 2024.

## Task 2 (list `field_now.json`)
For this task, today is 30 June 2026. For each company the chance (0.02 to 0.98) that the stock's total return from
30 June 2026 to mid-December 2026 is above the median return of the companies on the list. Use only what you knew by
30 June 2026.

## Output
Task 1: a JSON object {ticker: chance} for every ticker of the first list, at the first path named in your task.
Task 2: the same for the second list, at the second path.
Then answer in three lines: how many tickers in each file; the latest month for which you have reliable knowledge
of news and prices; every tool you used.

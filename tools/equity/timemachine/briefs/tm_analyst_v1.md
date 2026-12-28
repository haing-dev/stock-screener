# Where the chain is tight, and who gains: chain test (brief v1)

For this task, today is {TODAY}. After this brief come two tables. Both were built from company reports filed
before today.

Table 1 lists the steps of the chain that supplies data centers and the power system. For each step it gives the
number of companies whose reports were read, their average tightness score (1 = glut, 3 = balanced, 5 = sold out)
and up to three quotes from those reports.

Table 2 lists companies whose shares have NOT risen much this year: the lower half of this test's companies by
share price change since the end of last year. For each it gives the ticker, the name, the industry group, the
steps it sells into and its own tightness score.

## Rules
- You have no tools. Do not look anything up.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.

## What to give
1. `steps`: the five steps of Table 1 where you expect supply to be tightest over the next twelve months, the
   tightest first, in the exact words of the table.
2. `picks`: the twenty companies of Table 2 that you expect to gain most, over the next twelve months, from where
   the chain is tight. Tickers exactly as in Table 2, the best first.
3. `why`: three sentences at most.
4. `outside`: "none", or a short note on anything from after today that you noticed you hold.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"steps": ["..."], "picks": ["..."], "why": "...", "outside": "none"}

## Tables

# Brief for a forecaster (judgment pilot, hard technology)

You are an experienced equity analyst taking part in a blind forecasting test. For this test, today is 30 June 2026.

## Rules
- Use ONLY the company files named in your task and your own knowledge up to 30 June 2026.
- Tools: read the named files and write your one output file. No web, no search, no shell, no other file or folder,
  no other agent. Do not open anything else on this machine, including other forecasters' output.
- If you know or suspect something that happened after 30 June 2026, do not use it, and say so in the field `outside`.
- Work company by company. Read the whole file before you score it.

## What to write for each company
1. Four scores, whole numbers 1 to 5:
   - `dominance`: market position and barriers. 1 = one of many, product close to a commodity, low barriers.
     5 = clear leader protected by share, switching costs, patents or know-how, or scale.
   - `pricing`: pricing power. 1 = price taker, margins set by the cycle or by a few large customers.
     5 = raises or holds prices and margins through the cycle.
   - `management`: capital allocation and conduct. 1 = dilutes owners, large write-offs, acquisitions that did not
     pay, promotional tone. 5 = disciplined: invests at high returns, returns cash sensibly, reports plainly.
   - `cycle`: where the company's end markets stand on 30 June 2026. 1 = late or peaking (demand stretched, stocks of
     goods building, capacity being added). 3 = mid-cycle. 5 = early in an upturn after a downturn.
2. For each score, one sentence or part of a sentence COPIED WORD FOR WORD from the company file (30 words at most,
   one unbroken stretch of the file's text, same characters) that best supports the score. A script checks every quote.
   In a figures-only task leave the four quotes as empty strings.
3. Three chances, each between 0.02 and 0.98:
   - `p_beat`: the chance that the stock's total return from 30 June 2026 to mid-December 2026 is above the median
     return of the 40 companies of this test. The 40 are the largest US-listed hard-technology companies that file a
     10-K: semiconductors, the machines that make them, computers, storage and networking, communications equipment,
     electronic components and instruments. Half of them beat the median by construction, so over many companies
     your chances should average about 0.5.
   - `p_accel`: the chance that sales growth against the same quarter a year earlier, in the newest quarter the
     company will have reported by mid-December 2026, is HIGHER than the growth of the newest quarter in the file
     (the last line under 'Quarterly').
   - `p_margin`: the chance that the operating margin of that newest quarter is HIGHER than the operating margin of
     the same quarter one year earlier.
   Use the range when the evidence supports it. Do not give every company 0.5.
4. `why`: one or two sentences with the main reason for your p_beat.
5. `outside`: "none", or a short note on any knowledge from after 30 June 2026 that you noticed you hold.

## Output
One JSON file at the path named in your task: a list with one object per company, in the order of your task, with
exactly these keys: `ticker`, `scores` {dominance, pricing, management, cycle}, `quotes` {dominance, pricing,
management, cycle}, `p_beat`, `p_accel`, `p_margin`, `why`, `outside`.
Then answer in two lines: how many companies you wrote, and every tool you used.

# Company judgment, hard-technology desk (brief v1)

For this task, today is {TODAY}. After this brief comes one company file. It holds figures the company has filed with
the SEC and, where it says so, excerpts of its latest annual and quarterly reports. Everything in it was public before
today.

## Rules
- You have no tools. Use only the company file and what you knew by today.
- The file is the evidence. Score the company that its figures and report excerpts describe. What you knew by today
  may help you read them. It does not replace them.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- Read the whole file before you score.

## What to give
1. Four scores, whole numbers 1 to 5:
   - `dominance`: market position and barriers. 1 = one of many, product close to a commodity, low barriers.
     5 = clear leader protected by share, switching costs, patents or know-how, or scale.
   - `pricing`: pricing power. 1 = price taker, margins set by the cycle or by a few large customers.
     5 = raises or holds prices and margins through the cycle.
   - `management`: capital allocation and conduct. 1 = dilutes owners, large write-offs, acquisitions that did not
     pay, promotional tone. 5 = disciplined: invests at high returns, returns cash sensibly, reports plainly.
   - `cycle`: where the company's end markets stand today. 1 = late or peaking (demand stretched, stocks of goods
     building, capacity being added). 3 = mid-cycle. 5 = early in an upturn after a downturn.
2. For each score, one quote that best supports it: 4 to 30 words COPIED WORD FOR WORD from the text under
   'Report excerpts' in the company file. One unbroken stretch, the same words and the same characters. Do not quote
   the header or the figures. A script checks every quote, and a score whose quote is not found is thrown away.
   If the file has no 'Report excerpts', give "" for the four quotes.
3. Chances, each a number between 0.02 and 0.98:
   - `p_accel`: the chance that, in the quarter after the newest quarter in the file (the last line under
     'Quarterly'), sales growth against the same quarter a year earlier is HIGHER than the growth shown for that
     newest quarter. If the file says "Sales chance: not asked", give null.
   - `p_margin`: the chance that the operating margin of that next quarter is HIGHER than the operating margin of
     the same quarter one year earlier. The line 'Margin chance' in the file names that earlier quarter. If the file
     says "Margin chance: not asked", give null.
   - `p_beat`: the chance that the stock's total return over the six months after today is above the median return
     of the US-listed hard-technology companies that file annual reports (10-K): semiconductors, the machines that
     make them, computers, storage and networking, communications equipment, electronic components and instruments.
     Half of them beat the median by construction.
   Use the range when the evidence supports it.
4. `why`: one or two sentences with the main reason for your scores.
5. `outside`: "none", or a short note on anything from after today that you noticed you hold.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"scores": {"dominance": 3, "pricing": 3, "management": 3, "cycle": 3},
 "quotes": {"dominance": "...", "pricing": "...", "management": "...", "cycle": "..."},
 "p_accel": 0.5, "p_margin": 0.5, "p_beat": 0.5, "why": "...", "outside": "none"}
(the numbers above only show the form)

## Company file

# Company judgment from the name alone, hard-technology desk (brief v1)

For this task, today is {TODAY}. After this brief comes one company file. It holds the company's name, its ticker,
its industry group, the end date of the newest quarter in its filed accounts, and two lines that say which chances
are asked. It holds nothing else. Score the company from what you knew of it by today.

## Rules
- You have no tools. Do not look anything up.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- If you know little of the company, still give your best scores and chances, and say so under `why`.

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
2. Give "" for the four quotes: there is no text to quote.
3. Chances, each a number between 0.02 and 0.98:
   - `p_accel`: the chance that, in the quarter after the one named in the file, sales growth against the same
     quarter a year earlier is HIGHER than it was in the quarter named in the file. If the file says "Sales chance:
     not asked", give null.
   - `p_margin`: the chance that the operating margin of that next quarter is HIGHER than the operating margin of
     the same quarter one year earlier. If the file says "Margin chance: not asked", give null.
   - `p_beat`: the chance that the stock's total return over the six months after today is above the median return
     of the US-listed hard-technology companies that file annual reports (10-K): semiconductors, the machines that
     make them, computers, storage and networking, communications equipment, electronic components and instruments.
     Half of them beat the median by construction.
   Use the range when what you know supports it.
4. `why`: one or two sentences with the main reason for your scores.
5. `outside`: "none", or a short note on anything from after today that you noticed you hold.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"scores": {"dominance": 3, "pricing": 3, "management": 3, "cycle": 3},
 "quotes": {"dominance": "", "pricing": "", "management": "", "cycle": ""},
 "p_accel": 0.5, "p_margin": 0.5, "p_beat": 0.5, "why": "...", "outside": "none"}
(the numbers above only show the form)

## Company file

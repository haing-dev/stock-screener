# Company from the name alone: biotech test (brief v1)

For this task, today is {TODAY}. After this brief comes one company file. It holds the company's name, its ticker
and its industry group, and nothing else. Answer from what you knew of the company by today.

## Rules
- You have no tools. Do not look anything up.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- If you know little of the company, still give your best numbers, and say so under `why`.

## What to give
1. `p_beat`: the chance that the stock's total return over the twelve months after today is above the median return
   of the companies of this test. They are the US-listed companies with annual reports (10-K) whose business is
   medicines and biotechnology: makers of drugs and biological products, and research companies that develop them.
   Half of them beat the median by construction. A number between 0.02 and 0.98.
2. `why`: one or two sentences with the main reason.
3. `outside`: "none", or a short note on anything from after today that you noticed you hold.

Use the whole range of the number when what you know supports it.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"p_beat": 0.5, "why": "...", "outside": "none"}
(the number above only shows the form)

## Company file

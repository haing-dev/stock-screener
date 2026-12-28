# Company from the name alone: chain test (brief v1)

For this task, today is {TODAY}. After this brief comes one company file. It holds the company's name, its ticker
and its industry group, and nothing else. Answer from what you knew of the company by today.

## Rules
- You have no tools. Do not look anything up.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- If you know little of the company, still give your best numbers, and say so under `why`.

## What to give
1. `tight`: how tight supply is today in the market for the company's main products or services. A whole number
   from 1 to 5. 1 = glut: idle capacity, falling prices. 3 = balanced. 5 = sold out: customers wait, are put on
   allocation, or pay more for delivery.
2. `p_grow`: the chance that the company's sales over its next four reported quarters grow faster, against the four
   quarters a year earlier, than its sales of the last four reported quarters did. A number between 0.02 and 0.98.
3. `p_beat`: the chance that the stock's total return over the twelve months after today is above the median return
   of the companies of this test. They are the US-listed companies with annual reports (10-K) that make or build the
   equipment of data centers and of the power system: semiconductors and the machines that make them, computers,
   storage, networking and communications equipment, electronic components and instruments, wire and cable,
   electrical equipment, engines and turbines, cooling and industrial machinery, electrical and power-line
   contractors, engineering firms, electric utilities and gas pipelines. Half of them beat the median by
   construction. A number between 0.02 and 0.98.
4. `why`: one or two sentences with the main reason.
5. `outside`: "none", or a short note on anything from after today that you noticed you hold.

Use the whole range of each number when what you know supports it.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"tight": 3, "p_grow": 0.5, "p_beat": 0.5, "why": "...", "outside": "none"}
(the numbers above only show the form)

## Company file

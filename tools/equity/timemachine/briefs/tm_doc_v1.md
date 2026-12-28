# Company from its filed reports: chain test (brief v1)

For this task, today is {TODAY}. After this brief comes one company file. It holds the company's name, its ticker
and its industry group, figures from its filed accounts, and excerpts from its newest annual report and, where there
is one, from its newest quarterly report. Everything in the file was filed before today. Answer from the file and
from what you knew by today.

## Rules
- You have no tools. Do not look anything up.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- A quote is copied word for word from one excerpt of the file: 4 to 30 words in a row, nothing left out, nothing
  added. Where the file says nothing on the point, the quote is "".

## What to give
1. `steps`: the steps of the list below that the company's main products or services belong to. At most three, in
   the exact words of the list. Give [] if none fits.
{STEPS}
2. `tight`: how tight supply is today in the market for the company's main products or services, as the file shows
   it. A whole number from 1 to 5. 1 = glut: idle capacity, falling prices. 3 = balanced. 5 = sold out: customers
   wait, are put on allocation, or pay more for delivery.
   `tight_quote`: the words of the file that best show it. If the file says nothing about supply, demand, orders,
   backlog, lead times or capacity in the company's market, give tight 3 and the quote "".
3. `adding`: "yes" if the file says the company is adding production or service capacity that comes into use within
   twelve months, "no" if the file says it is not, "not said" otherwise.
   `adding_quote`: the words of the file that show it, or "".
4. `p_grow`: the chance that the company's sales over its next four reported quarters grow faster, against the four
   quarters a year earlier, than its sales of the last four reported quarters did. A number between 0.02 and 0.98.
5. `p_beat`: the chance that the stock's total return over the twelve months after today is above the median return
   of the companies of this test. They are the US-listed companies with annual reports (10-K) that make or build the
   equipment of data centers and of the power system: semiconductors and the machines that make them, computers,
   storage, networking and communications equipment, electronic components and instruments, wire and cable,
   electrical equipment, engines and turbines, cooling and industrial machinery, electrical and power-line
   contractors, engineering firms, electric utilities and gas pipelines. Half of them beat the median by
   construction. A number between 0.02 and 0.98.
6. `why`: one or two sentences with the main reason.
7. `outside`: "none", or a short note on anything from after today that you noticed you hold.

Use the whole range of each number when the file supports it.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"steps": [], "tight": 3, "tight_quote": "", "adding": "not said", "adding_quote": "", "p_grow": 0.5, "p_beat": 0.5,
 "why": "...", "outside": "none"}
(the values above only show the form)

## Company file

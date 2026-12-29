# One expected event, from the company's filed reports: biotech test (brief v1)

For this task, today is {TODAY}. After this brief comes one company file. It holds the company's name, its ticker
and its industry group, figures from its filed accounts, excerpts from its newest annual report and, where there is
one, from its newest quarterly report, and a list of sentences on expected events that a script picked from the same
reports. Everything in the file was filed before today. Answer from the file and from what you knew by today.

## Rules
- You have no tools. Do not look anything up.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- A quote is copied word for word from the file: 4 to 30 words in a row, nothing left out, nothing added. Where the
  file says nothing on the point, the quote is "".

## The event
The file says this event is expected within twelve months after today:
Kind: {EVENT_KIND}
What: {EVENT_WHAT}
Expected: {EVENT_WHEN}

## What to give
1. `p_success`: the chance that this event, when its outcome is made public, is a success: for a trial result, the
   trial meets its main goal (its primary endpoint); for an FDA decision, approval. A number between 0.02 and 0.98.
   `basis_quote`: the words of the file that weigh most in your number, or "".
2. `p_on_time`: the chance that the outcome is made public within twelve months after today. Between 0.02 and 0.98.
3. `p_beat`: the chance that the stock's total return over the twelve months after today is above the median return
   of the companies of this test. They are the US-listed companies with annual reports (10-K) whose business is
   medicines and biotechnology: makers of drugs and biological products, and research companies that develop them.
   Half of them beat the median by construction. A number between 0.02 and 0.98.
4. `why`: one or two sentences with the main reason.
5. `outside`: "none", or a short note on anything from after today that you noticed you hold.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"p_success": 0.5, "basis_quote": "", "p_on_time": 0.5, "p_beat": 0.5, "why": "...", "outside": "none"}
(the numbers above only show the form)

## Company file

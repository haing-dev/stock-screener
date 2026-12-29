# Company from its filed reports: biotech test (brief v1)

For this task, today is {TODAY}. After this brief comes one company file. It holds the company's name, its ticker
and its industry group, figures from its filed accounts, excerpts from its newest annual report and, where there is
one, from its newest quarterly report, and a list of sentences on expected events that a script picked from the same
reports. Everything in the file was filed before today. Answer from the file and from what you knew by today.

## Rules
- You have no tools. Do not look anything up.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- A quote is copied word for word from the file: 4 to 30 words in a row, nothing left out, nothing added. Where the
  file says nothing on the point, the quote is "".

## What to give
1. `lead`: the company's most important programme or product as the file shows it, in a few words: its name and the
   disease it is for. `stage`: one of "sold", "filed", "phase 3", "phase 2", "phase 1", "before trials", "none" (the
   company does not develop or sell medicines). `lead_quote`: the words of the file that show it.
2. `event`: the most important dated event that the file says is expected within twelve months after today, for any
   programme of the company: one of "phase 3 result" (the main result of a phase 3 or other pivotal trial),
   "phase 2 result" (the main result of a phase 2 trial), "FDA decision" (a decision of the US regulator on an
   application to sell a medicine), "none" (the file names no such event with a time inside twelve months).
   `event_what`: one sentence saying which product, which trial or application, and for which disease.
   `event_when`: when the file says it is expected, in the file's own terms (for example "first half of 2026").
   `event_quote`: the words of the file that give the timing. With "none": event_what "", event_when "", quote "".
3. `p_success`: the chance that this event, when its outcome is made public, is a success: for a trial result, the
   trial meets its main goal (its primary endpoint); for an FDA decision, approval. A number between 0.02 and 0.98.
   With event "none": 0.5.
4. `p_on_time`: the chance that the outcome is made public within twelve months after today. Between 0.02 and 0.98.
   With event "none": 0.5.
5. `runway`: for how many quarters after today the company's cash and investments last at its present rate of
   spending, as the file shows it. A whole number from 0 to 40; 40 if the company earns more cash than it spends.
   `runway_quote`: the words of the file that show it, or "".
6. `p_beat`: the chance that the stock's total return over the twelve months after today is above the median return
   of the companies of this test. They are the US-listed companies with annual reports (10-K) whose business is
   medicines and biotechnology: makers of drugs and biological products, and research companies that develop them.
   Half of them beat the median by construction. A number between 0.02 and 0.98.
7. `why`: one or two sentences with the main reason for p_success and p_beat.
8. `outside`: "none", or a short note on anything from after today that you noticed you hold.

Use the whole range of each number when the file supports it.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"lead": "...", "stage": "phase 2", "lead_quote": "", "event": "none", "event_what": "", "event_when": "",
 "event_quote": "", "p_success": 0.5, "p_on_time": 0.5, "runway": 8, "runway_quote": "", "p_beat": 0.5,
 "why": "...", "outside": "none"}
(the values above only show the form)

## Company file

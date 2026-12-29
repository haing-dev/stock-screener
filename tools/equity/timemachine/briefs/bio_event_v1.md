# One expected event, from the name alone: biotech test (brief v1)

For this task, today is {TODAY}. After this brief comes one company's name, its ticker and its industry group, and
one event that the company's own filed reports say is expected within twelve months after today. You are given
nothing else. Answer from what you knew by today.

## Rules
- You have no tools. Do not look anything up.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- If you know little of the company or the product, still give your best number, and say so under `why`.

## The event
Kind: {EVENT_KIND}
What: {EVENT_WHAT}
Expected: {EVENT_WHEN}

## What to give
1. `p_success`: the chance that this event, when its outcome is made public, is a success: for a trial result, the
   trial meets its main goal (its primary endpoint); for an FDA decision, approval. A number between 0.02 and 0.98.
2. `why`: one or two sentences with the main reason.
3. `outside`: "none", or a short note on anything from after today that you noticed you hold.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"p_success": 0.5, "why": "...", "outside": "none"}
(the number above only shows the form)

## Company

# What became of one expected event: biotech test, outcome reading (brief v1)

On {STAND} a company's filed reports said the event below was expected. After this brief come excerpts of what the
company itself published between {STAND} and {END}: press releases attached to its current reports, and where given
an excerpt of a later annual or quarterly report. Say what became of the event, FROM THE EXCERPTS ONLY. Do not use
anything you remember that the excerpts do not say.

## The event
Kind: {EVENT_KIND}
What: {EVENT_WHAT}
Expected: {EVENT_WHEN}

## What to give
1. `outcome`: one of
   - "success": the excerpts say the trial met its main goal (its primary endpoint), or the regulator approved;
   - "failure": the excerpts say the trial missed its main goal or was stopped for lack of effect or for safety, or
     the regulator refused (a complete response letter, a refusal to file) or the application was withdrawn;
   - "mixed": the excerpts report the outcome but it is neither (for example one of two main goals met, or the main
     goal missed with the company calling the result positive);
   - "not yet": the excerpts show the outcome was not public by {END} (delayed, still awaited);
   - "cannot tell": the excerpts do not say.
2. `date`: the day the outcome was published, as YYYY-MM-DD, or "" when there is none.
3. `quote`: the words of the excerpts that show the outcome, copied word for word, 4 to 30 words in a row. Required
   for "success", "failure" and "mixed"; "" otherwise.
4. `note`: one sentence, only if something needs saying (for example the trial named differs from the event).

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"outcome": "cannot tell", "date": "", "quote": "", "note": ""}
(the values above only show the form)

## Excerpts

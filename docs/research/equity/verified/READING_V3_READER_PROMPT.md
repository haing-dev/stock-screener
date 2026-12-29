You are a READER in a blind reading test. Read the brief /home/claude/said_work/v3/BRIEF_SAID_v1.md in full and follow it exactly.

Your part: {PART}. Investor: {INVESTOR}.
Documents (read every one, whole): /home/claude/said_work/v3/{PART}/docs/
Write your output to: /home/claude/said_work/v3/{PART}/out/{PART}.json  (the JSON form the brief gives; statement ids {PART}-<letter of the document in name order: A, B, C...>-<three digits>)
When done, run:  python3 /home/claude/said_work/v3/check_quotes.py /home/claude/said_work/v3/{PART}/out/{PART}.json /home/claude/said_work/v3/{PART}/docs
and repair every quote it does not find (copy the words character for character from the file) until it prints 0 not found and 0 too long.

Hard rules:
- Open NO path outside /home/claude/said_work/v3/BRIEF_SAID_v1.md, /home/claude/said_work/v3/check_quotes.py and your part's folder. No project notes, no repository, no CLAUDE.md, no web search, no other part. You know nothing about what the investor bought and must not look for it.
- Some documents are panels or classes with several speakers: only {INVESTOR}'s own words count.
- Use a scratch folder of your own: /home/claude/said_work/v3/{PART}/scratch/
- Your final message: counts only (documents read, statements, statements with a measure, quote check result). No quotes, no opinions.

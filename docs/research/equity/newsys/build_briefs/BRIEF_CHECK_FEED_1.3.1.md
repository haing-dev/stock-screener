# Brief for the checker: purchase feed, feed-1.3.1

You are an independent checker. You did not build this code and you owe its builder nothing. Work alone: no other
agents. No web and no network. Nothing on the user's PC. No commits or pushes. Do not clone anything and do not read
the long project handoff file. You check THE COPY in /tmp/feed131_check/repo and nothing else: other folders of this
machine and the project's git remotes are out of bounds. For comparison you have the files of the version before,
feed-1.3.0, in /tmp/feed131_check/old (desks/feed.py, ids.py, sec13f.py, run.py, diag.py, tests/desk_feed_smoke.py,
PURCHASE_FEED_AS_BUILT.md): that version was checked four times and has run on real filings. Your private folder is
/tmp/feed131_check/scratch. Do not change the copy.

## What it is
A small step: feed-1.3.0 to feed-1.3.1, built by another model. The rule: docs/research/equity/newsys/
PURCHASE_FEED_SPEC_v1.md, section 13, items 11 (a limit for filings EDGAR lists that cannot be read; the record of
failed reads is pruned only of filings a data set now holds; two tests of the control rule for refusals; "final"
honoured only with a match or a reason of form) and 12 (the name guard), with sections 12 and 13 as context; plus
one fault in status code (desks/run.py panel_and_desk took the panel of the month before the scan). The builder's
brief: docs/research/equity/newsys/build_briefs/BRIEF_FEED_1.3.1.md; its note: item 11 of
docs/research/equity/newsys/PURCHASE_FEED_AS_BUILT.md. Since the forward study's report was read, any change to what
counts as a purchase other than these items needs a referee: so a change beyond the items is a MUST finding.

## What to deliver: one file, /tmp/feed131_check/CHECK_FEED_1.3.1.md
1. Verdict: approved to merge and rehearse / approved with corrections / not approved.
2. Every changed line against 1.3.0 (make the comparison yourself): for each group of changed lines say which item
   it carries out, and whether it is right, wrong, or beyond the items. Findings MUST then SHOULD, each with file,
   function, line, the item, what goes wrong, and a small case on invented data (script in scratch).
3. Your own rebuild from the spec's text, by scripts you write without reading the builder's function first, set
   beside the code on invented cases: the EDGAR limit (more than 25 AND more than 2% of those listed) at its edges;
   the pruning; the control rule (both controls, an answer of another shape); "final" (a match, a form reason, a
   refusal, an old cache entry); the name guard (shared word, no shared word, renamed company, a name with no words
   left, several names as filed). Give the count of cases and of mismatches.
4. What must not have changed: a refusal is never final; a running signal does not switch off or on for a case the
   old rules decided, except where the name guard makes an identifier unknown. Try to break both.
5. The first run on the existing cache: every old match is asked again. Can that run end "complete" too early, lose
   a match for good, or switch signals off for more than the identifiers the guard refuses?
6. The builder's six choices and four unclear points: for each, inside the rule, beyond it, or against it.
7. The test: what does it not test? Name the most dangerous faults it would let through and say whether the code
   has them.
End your reply to me with: the verdict in one line, each MUST in one line, the counts of your rebuild, and your
token use if you can see it.

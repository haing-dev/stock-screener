# Brief for the builder: purchase feed, version feed-1.3.1

You change code to carry out rules that are already written. Do not clone anything and do not read the long project
handoff: your clone is ready at /tmp/feed131_build/repo (branch agents/feed-1.3.1, cut from main). Commit there after
every finished step (a short message ending with "[skip actions]"). Do not push. Work alone: no other agents. No
web. Nothing on the user's PC. Be economical: read only what you need.

## The rule
docs/research/equity/newsys/PURCHASE_FEED_SPEC_v1.md, section 13, items 11 and 12 (read sections 12 and 13 for the
context; nothing else in the spec changes). They were logged before the forward study's report was read. From that
reading on, any OTHER change to what counts as a purchase is a counted change that needs a referee: so change
nothing beyond the items below, and if you think a rule is wrong, report it and leave it.
- 13.11: (a) a limit for filings that EDGAR lists and that cannot be read: more than 25 AND more than 2% of those
  listed makes the scan incomplete; (b) the record of failed reads (`_fails`) is pruned only of filings that a data
  set now holds; (c) two tests of the control rule for refusals; (d) "final" for an identifier is honoured only
  with a match or with a reason of form.
- 13.12: the name guard. An identifier is matched to a company only when the company's SEC name shares a word with
  the issuer name as filed or with OpenFIGI's name; otherwise it is unknown and is read again after 30 days.

## One fault outside the rules, in status code
desks/run.py, panel_and_desk: `yms = [m for m in PN.months() if m <= scan[:7]]` compares the panel's scan days
(full dates such as 2026-11-30; the panel holds two scan days a month, the 15th and the month-end) with a month
text, so the panel of the month BEFORE the scan is taken. Use the newest panel scan day on or before the scan day.
This function feeds only the counts of the status (signals on the panel and on the desk); it is not part of the
purchase rules. Add a test.

## Your files
desks/feed.py, desks/ids.py, desks/sec13f.py, desks/run.py, desks/diag.py only where an item needs it;
tests/desk_feed_smoke.py (new checks named by item; planted-fault copies for each new rule: each must make the test
fail); docs/research/equity/newsys/PURCHASE_FEED_AS_BUILT.md (what changed in 1.3.1, new sha256 of each file, every
choice). Touch nothing else. Another builder has added files under desks/ on other branches (figures.py, book.py,
ledger.py, judge.py and others): they are not on your branch and are not your concern.

## Rules of the craft here
- The repository is public: anything printed, logged or committed in clear holds counts only (no manager, no company).
- A refusal is never final (section 13): keep that intact; your tests must show it still holds.
- A running signal must not switch off or on because of 1.3.1 for any case the old tests cover, except where 13.12
  makes an identifier unknown: say in the as-built note which cases change and why.
- `python3 tests/run_tests.py` must end as on main (one known failure: gm_sources_smoke T6).
- At the end reply with: the commit, files with line counts, the number of checks, the planted-fault counts, each
  choice in one line, anything in the rule you found unclear, and your token use.

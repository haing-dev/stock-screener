# Brief: referee for four open points of the purchase feed

You are the independent referee. You did not write the feed, the spec or the proposal. You rule; you build nothing.

READ (in this order, and little else):
1. /tmp/referee_feed/PROPOSAL_FEED_S1_S4_2026-12-25.md (the lead's proposal and the questions Q1-Q5).
2. /home/claude/stock-screener/docs/research/equity/newsys/CHECK_FEED_1.3.1_2026-12-25.md sections 3, 7, 8, 9.
3. /home/claude/stock-screener/docs/research/equity/newsys/PURCHASE_FEED_SPEC_v1.md sections 13.1, 13.5, 13.11, 13.12
   (grep for the headings; do not read the whole file).
4. /home/claude/stock-screener/docs/research/equity/newsys/SYSTEM_REGISTRATION_v1.md sections 12, 16.9, 18.8 (the
   change rule) and the last rows of newsys/CHANGES.md.
5. The code only where a ruling depends on it: /tmp/feed131_build/repo (read-only), desks/sec13f.py, desks/ids.py,
   desks/run.py. The checker's evidence scripts: /tmp/feed131_check/scratch (read-only; you may copy and run them in
   your own folder).

RULES FOR YOU
- Write only in /tmp/referee_feed (scratch in /tmp/referee_feed/scratch). No network. No push. No edit of any repo.
- Do not read, print or compute any return of a real company (registration 24.6). Nothing here needs one.
- A sentence of the proposal that states something untrue: say so and give the corrected fact; do not rule on it.
- Budget: this is a small ruling. Aim for at most about 30 tool calls. Write your note to the file early and
  extend it as you go, so nothing is lost if you are stopped.

OUTPUT: /tmp/referee_feed/REFEREE_FEED_S1_S4.md, at most about 3 pages:
- one line: APPROVED / APPROVED WITH CORRECTIONS / NOT APPROVED;
- your corrections M1.. to the proposal;
- the text to paste (Q1), paragraph numbers from 13.13;
- Q2-Q5 answered, with the exact row for CHANGES.md;
- "In plain terms": five lines at most.
Then hand back at most 20 lines: the verdict, the count, whether the user's yes is needed, the builder's task list.

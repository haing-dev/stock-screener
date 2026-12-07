# John Galt admission (MONITOR_PROTOCOL.md part 2, 2.14 with 2.22 M3/M5)

Rules: SCORING_RULES v1 (5e058b3). Cache stamps: {"raw": "2026-12-07 04:54 UTC", "research": "2026-12-07 04:56 UTC"}. Statistics only; no forecast row is printed.

Pinned inputs (2.22 M3): ledger sha256 355d5debe127 (2102 rows, 239 Galt rows), score.py 60151341a9b5, scorecard.py bcc1c559aa92, galt_admit.py c870a2e41928, vault HEAD a09a036 (pinned commit a09a036): all as registered.

| item | value |
|---|---|
| ledger rows (who = John Galt, source MT228) | 239 |
| pools A + B | 161 (status {'unscored': 30, 'duplicate': 94, 'excluded': 3, 'open': 28, 'resolved': 6}) |
| resolved A + B with a base rate (n) | 6 |
| distinct start months | 2 |
| start months spanned (needs >= 36) | 2 |
| hit rate [90%] | 33%  |
| hit - base rate, 2.5th percentile (decisive) |  |
| hit - base rate [90%] (reported) | -1.3 pp  |
| hit - trend [90%] (reported) | -16.7 pp  (n 6) |
| pools C, D, E (reported) | {'C': {'unscored': 1, 'duplicate': 3}, 'D': {'unscored': 6, 'open': 16, 'duplicate': 21}, 'E': {'open': 3, 'duplicate': 3, 'excluded': 3}} |

**Decision: NOT COUNTED** (fewer than 20 resolved rows with a base rate (6)).

Consequence (2.14): counted -> S15 and S16 admitted; not counted -> S15 and S16 dropped before the history test (their outcomes are never computed; later admission only by the routes of 2.14).

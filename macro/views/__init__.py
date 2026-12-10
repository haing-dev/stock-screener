"""Market monitor part 3: the view system (MONITOR_PROTOCOL.md part 3, monitor-2.0.0; registered 2026-12-10 before any
code and before any outcome; corrections of CHECK_VIEWS_REGISTRATION written in before the build).

Seventeen fixed views read the board (part 1) as known at a month-end and give every item of a fixed menu a stance for
the next 6 to 12 months. Steps built here: 3.11 steps 2 and 3 (code, tests, regime census). The replay (step 4) runs
only as the logged run T08 (runner --step replay --i-am-the-logged-run T08)."""
VERSION = "monitor-2.0.0"

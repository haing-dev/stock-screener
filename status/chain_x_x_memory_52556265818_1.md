# Time-machine run 52556265818 attempt 1: chain    memory
finished 2026-12-29 16:12 UTC, code dfeffd5
```
2.1.353 (Claude Code)
texts: tm_analyst_v1.md c05b37bd5ee5, tm_doc_v1.md 04ffbf1cc62f, tm_name_v1.md fac52cc463c0, tm_system_v1.txt b7d205516c99

=== doc:haiku45 ===
tm-1.0.5: arm doc, reader haiku45 (claude-haiku-4-5-20251001), stand 2025-09-30
companies of this arm and reader: 325, done before this run: 255
company files of this run: 43; without a file: {"business section under 800 words": 26, "no 10-K in the 460 days": 1}
calls 43, valid replies stored 43, failed after 3 tries: 0
invalid replies by reason: {}
tokens in 301040, out 471542
replies stored for this arm and reader in all: 298
still to do (run the step again): 0

=== score:d1 ===
tm-1.0.5: scoring part 'd1', stand 2025-09-30, companies 325
windows: 6m to 2026-03-31 (12 periods, 1 companies with a filled period); 12m to 2026-09-30 (24 periods, 7 companies with a filled period); 14m to 2026-11-30 (28 periods, 12 companies with a filled period)
the average company's return: 6m +17.5%, 12m +42.4%, 14m +20.7%; the middle company's: 6m +9.8%, 12m +12.6%, 14m +14.2%
the return before the stand runs from 2025-01-15 (8 companies with a filled period)
what had run against what came next (return before the stand against the 12m excess): -0.02 (90% -0.12 to +0.08)

MEMORY CHECK: the readers given only the name, ticker and industry group (stand 2025-09-30)
rule: an old reader counts as clean when the 90% interval of the rank correlation of its p_beat with the 12m excess return holds zero or lies below it; the check itself counts only when the control reader's interval lies above zero and its correlation reaches 0.20
reader opus46 (claude-opus-4-6, old): replies 150
  p_beat against the 6m excess return: rank correlation +0.18 (90% +0.04 to +0.32), p 0.029, n 150
  p_beat against the 12m excess return: rank correlation +0.12 (90% -0.02 to +0.26), p 0.141, n 150
  p_beat against the 14m excess return: rank correlation +0.11 (90% -0.04 to +0.26), p 0.192, n 150
  larger half by market value: +0.30 (90% +0.11 to +0.48), n 78
  smaller half by market value: +0.08 (90% -0.15 to +0.29), n 72
  tightness from memory against the 12m excess return: +0.09 (90% -0.06 to +0.23)
  its 20 highest p_beat: mean 12m excess +45.8%, 12 of 20 above the average company, ahead of 97% of random sets of 20
  replies that name something from after the stand: 3
reader haiku45 (claude-haiku-4-5-20251001, old): replies 325
  p_beat against the 6m excess return: rank correlation +0.18 (90% +0.09 to +0.27), p 0.001, n 325
  p_beat against the 12m excess return: rank correlation +0.28 (90% +0.18 to +0.36), p 0.000, n 325
  p_beat against the 14m excess return: rank correlation +0.14 (90% +0.04 to +0.23), p 0.016, n 325
  larger half by market value: +0.34 (90% +0.22 to +0.45), n 163
  smaller half by market value: +0.23 (90% +0.10 to +0.36), n 162
  tightness from memory against the 12m excess return: +0.04 (90% -0.05 to +0.13)
  its 20 highest p_beat: mean 12m excess +83.2%, 12 of 20 above the average company, ahead of 99% of random sets of 20
  replies that name something from after the stand: 55
reader sonnet55 (claude-sonnet-5-5, control): replies 150
  p_beat against the 6m excess return: rank correlation +0.34 (90% +0.21 to +0.47), p 0.000, n 150
  p_beat against the 12m excess return: rank correlation +0.31 (90% +0.18 to +0.44), p 0.000, n 150
  p_beat against the 14m excess return: rank correlation +0.12 (90% -0.02 to +0.26), p 0.151, n 150
  larger half by market value: +0.49 (90% +0.32 to +0.64), n 78
  smaller half by market value: +0.12 (90% -0.09 to +0.32), n 72
  tightness from memory against the 12m excess return: +0.12 (90% -0.03 to +0.26)
  its 20 highest p_beat: mean 12m excess +104.5%, 13 of 20 above the average company, ahead of 100% of random sets of 20
  replies that name something from after the stand: 2
the control reader shows memory (the check can see it): yes
reader opus46: CLEAN by the rule
reader haiku45: NOT CLEAN by the rule: memory cannot be ruled out

ARM D1 (reader haiku45 reads each company's own reports): replies 298 of 325 companies
tightness scores that stand (quote found, or 3 without a quote): 291; void: 7; quotes found 98 of 102 given; spread of the standing scores 1-5: 10 / 32 / 221 / 27 / 1
steps with three or more companies read: 26 of 42; replies that name something from after the stand: 12
companies that had not run (return from 2025-01-15 to the stand under the median +16.8%): 148 with a reply; their mean 12m excess -2.2%, the others' +4.0%
  6m, excess over all companies: rank correlation of the score -0.02 (90% -0.16 to +0.12, p 0.829); the 20 picks +13.8%, 8 above zero, ahead of 94% of random lists
  6m, excess over its industry group: rank correlation of the score +0.05 (90% -0.09 to +0.19, p 0.538); the 20 picks +12.9%, 11 above zero, ahead of 95% of random lists
  12m, excess over all companies: rank correlation of the score -0.21 (90% -0.34 to -0.07, p 0.010); the 20 picks +0.6%, 7 above zero, ahead of 60% of random lists
  12m, excess over its industry group: rank correlation of the score +0.05 (90% -0.09 to +0.19, p 0.558); the 20 picks +9.9%, 8 above zero, ahead of 79% of random lists
  14m, excess over all companies: rank correlation of the score -0.17 (90% -0.30 to -0.03, p 0.037); the 20 picks -5.0%, 7 above zero, ahead of 16% of random lists
  14m, excess over its industry group: rank correlation of the score -0.04 (90% -0.17 to +0.09, p 0.629); the 20 picks +3.3%, 10 above zero, ahead of 54% of random lists
  beside it, the same reader from the NAME ALONE (20 by its tightness, then p_grow, then size): 12m over all companies +5.8% (7 of 20 above zero), ahead of 69% of random lists; 12m over its industry group +14.9% (10 of 20 above zero), ahead of 86% of random lists
  beside it, its name-only tightness against the 12m excess: +0.01 (90% -0.13 to +0.15), n 148
  among ALL companies with a reply (those that had run too): -0.15 (90% -0.24 to -0.05), n 298
  beside it, the reader's own p_beat against the 12m excess: +0.22 (90% +0.08 to +0.36), n 148
  beside it, the reader's own p_grow against the 12m excess: +0.07 (90% -0.06 to +0.21), n 148
  beside it, the return before the stand (what had run), all companies against the 12m excess: -0.02 (90% -0.13 to +0.09), n 298
  beside it, market value, all companies against the 12m excess: +0.02 (90% -0.08 to +0.12), n 298
NO READING LABEL for arm D1: its reader is not clean by the memory rule (spec section 6). The label rule would have printed 'undecided'; it does not apply.

THE BUSINESS ITSELF: sales growth of the four quarters after the stand minus the four before
companies with both: 267 of 325 (read errors 0); sales sped up at 185
  growth before the stand (a plain rule: fast growth slows) against the change in sales growth: +0.51 (90% +0.42 to +0.59), n 267
  arm D1 p_grow (reports read) against the change in sales growth: +0.41 (90% +0.31 to +0.51), n 249; Brier 0.229 (always 0.5: 0.250)
  arm D1 tightness (standing scores) against the change in sales growth: -0.21 (90% -0.31 to -0.11), n 245
  opus46 from the name alone, p_grow against the change in sales growth: -0.16 (90% -0.31 to -0.01), n 122; Brier 0.279 (always 0.5: 0.250)
  haiku45 from the name alone, p_grow against the change in sales growth: +0.01 (90% -0.09 to +0.11), n 267; Brier 0.267 (always 0.5: 0.250)
  sonnet55 from the name alone, p_grow against the change in sales growth: +0.21 (90% +0.05 to +0.36), n 122; Brier 0.247 (always 0.5: 0.250)
a report with company names was written for the lead only (sealed with the test's public key)
```

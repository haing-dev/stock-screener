# Time-machine run 52375412344 attempt 1: chain    memory
finished 2026-12-28 22:34 UTC, code 7ad6d2c
```
2.1.353 (Claude Code)
texts: tm_analyst_v1.md c05b37bd5ee5, tm_doc_v1.md 04ffbf1cc62f, tm_name_v1.md fac52cc463c0, tm_system_v1.txt b7d205516c99

=== name:opus46:sample ===
tm-1.0.3: arm name, reader opus46 (claude-opus-4-6), stand 2025-09-30
companies of this arm and reader: 150, done before this run: 0
company files of this run: 150; without a file: {}
calls 150, valid replies stored 150, failed after 3 tries: 0
invalid replies by reason: {}
tokens in 152905, out 14855
replies stored for this arm and reader in all: 150
still to do (run the step again): 0

=== name:sonnet55 ===
tm-1.0.3: arm name, reader sonnet55 (claude-sonnet-5-5), stand 2025-09-30
companies of this arm and reader: 150, done before this run: 0
company files of this run: 150; without a file: {}
calls 150, valid replies stored 150, failed after 3 tries: 0
invalid replies by reason: {}
tokens in 188817, out 23442
replies stored for this arm and reader in all: 150
still to do (run the step again): 0

=== score:memory ===
tm-1.0.3: scoring part 'memory', stand 2025-09-30, companies 325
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
a report with company names was written for the lead only (sealed with the test's public key)

=== doc:haiku45 ===
tm-1.0.3: arm doc, reader haiku45 (claude-haiku-4-5-20251001), stand 2025-09-30
companies of this arm and reader: 325, done before this run: 0
company files of this run: 298; without a file: {"business section under 800 words": 26, "no 10-K in the 460 days": 1}
calls 384, valid replies stored 255, failed after 3 tries: 43
invalid replies by reason: {"error": 129}
tokens in 1870400, out 2757118
replies stored for this arm and reader in all: 255
still to do (run the step again): 0
the chain ends here (step not complete or stopped)
```

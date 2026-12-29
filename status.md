# Time-machine run 52561237846 attempt 1: chain    memory
finished 2026-12-29 16:33 UTC, code dfeffd5
```
2.1.353 (Claude Code)
texts: tm_analyst_v1.md c05b37bd5ee5, tm_doc_v1.md 04ffbf1cc62f, tm_name_v1.md fac52cc463c0, tm_system_v1.txt b7d205516c99

=== name:opus46:short ===
tm-1.0.5: arm name, reader opus46 (claude-opus-4-6), stand 2025-09-30
companies of this arm and reader: 100, done before this run: 49
company files of this run: 51; without a file: {}
calls 51, valid replies stored 51, failed after 3 tries: 0
invalid replies by reason: {}
tokens in 52014, out 5411
replies stored for this arm and reader in all: 201
still to do (run the step again): 0

=== doc:opus46 ===
tm-1.0.5: arm doc, reader opus46 (claude-opus-4-6), stand 2025-09-30
companies of this arm and reader: 100, done before this run: 0
company files of this run: 100; without a file: {}
calls 100, valid replies stored 100, failed after 3 tries: 0
invalid replies by reason: {}
tokens in 731280, out 106300
replies stored for this arm and reader in all: 100
still to do (run the step again): 0

=== analyst:opus46 ===
tm-1.0.5: arm analyst, reader opus46 (claude-opus-4-6), stand 2025-09-30
tables: 26 steps, 148 companies; runs still to do 3 of 3
company files of this run: 3; without a file: {}
calls 3, valid replies stored 3, failed after 3 tries: 0
invalid replies by reason: {}
tokens in 21388, out 5846
replies stored for this arm and reader in all: 3
still to do (run the step again): 0

=== score:full ===
tm-1.0.5: scoring part 'full', stand 2025-09-30, companies 325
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

ARM D2 (reader opus46 re-reads the 100 highest D1 scores among those that had not run): replies 100
  its 20 picks against all that had not run: 12m over all companies -5.7% (5 of 20 above zero), ahead of 46% of random lists; 12m over its industry group +20.1% (13 of 20 above zero), ahead of 91% of random lists
  its 20 picks against the shortlist it read: 12m over all companies -5.7% (5 of 20 above zero), ahead of 77% of random lists; 12m over its industry group +20.1% (13 of 20 above zero), ahead of 98% of random lists
  beside it, the same reader from the NAME ALONE on the shortlist (same rule; 100 answered): 12m over all companies +1.2% (6 of 20 above zero), ahead of 88% of random lists; 12m over its industry group +19.0% (11 of 20 above zero), ahead of 97% of random lists
  its tightness against the 12m excess inside the shortlist: -0.00 (90% -0.17 to +0.18), n 100

ARM A (reader opus46 gets the step table and the companies that had not run, and names five tight steps and twenty companies): valid runs 3 of 3
  run 1: 12m over all companies +8.8% (8 of 20 above zero), ahead of 74% of random lists; 12m over its industry group +13.1% (8 of 20 above zero), ahead of 84% of random lists
  run 2: 12m over all companies +34.7% (8 of 20 above zero), ahead of 96% of random lists; 12m over its industry group +38.9% (9 of 20 above zero), ahead of 99% of random lists
  run 3: 12m over all companies +36.9% (9 of 20 above zero), ahead of 97% of random lists; 12m over its industry group +38.3% (9 of 20 above zero), ahead of 98% of random lists
  companies named in two runs or more (20): 12m over all companies +36.9% (9 of 20 above zero), ahead of 97% of random lists; 12m over its industry group +38.3% (9 of 20 above zero), ahead of 98% of random lists
  steps named tightest (runs): AI accelerators (3); Cables and line builders (3); Contractors and builders (3); Liquid cooling (3); Switches and optical systems (2); Nuclear plants, reactors and fuel (1)

THE BUSINESS ITSELF: sales growth of the four quarters after the stand minus the four before
companies with both: 267 of 325 (read errors 0); sales sped up at 185
  growth before the stand (a plain rule: fast growth slows) against the change in sales growth: +0.51 (90% +0.42 to +0.59), n 267
  arm D1 p_grow (reports read) against the change in sales growth: +0.41 (90% +0.31 to +0.51), n 249; Brier 0.229 (always 0.5: 0.250)
  arm D1 tightness (standing scores) against the change in sales growth: -0.21 (90% -0.31 to -0.11), n 245
  opus46 from the name alone, p_grow against the change in sales growth: -0.14 (90% -0.27 to -0.01), n 166; Brier 0.275 (always 0.5: 0.250)
  haiku45 from the name alone, p_grow against the change in sales growth: +0.01 (90% -0.09 to +0.11), n 267; Brier 0.267 (always 0.5: 0.250)
  sonnet55 from the name alone, p_grow against the change in sales growth: +0.21 (90% +0.05 to +0.36), n 122; Brier 0.247 (always 0.5: 0.250)
a report with company names was written for the lead only (sealed with the test's public key)
```
log tail:
```
  beside it, market value, all companies against the 12m excess: +0.02 (90% -0.08 to +0.12), n 298
NO READING LABEL for arm D1: its reader is not clean by the memory rule (spec section 6). The label rule would have printed 'undecided'; it does not apply.

ARM D2 (reader opus46 re-reads the 100 highest D1 scores among those that had not run): replies 100
  its 20 picks against all that had not run: 12m over all companies -5.7% (5 of 20 above zero), ahead of 46% of random lists; 12m over its industry group +20.1% (13 of 20 above zero), ahead of 91% of random lists
  its 20 picks against the shortlist it read: 12m over all companies -5.7% (5 of 20 above zero), ahead of 77% of random lists; 12m over its industry group +20.1% (13 of 20 above zero), ahead of 98% of random lists
  beside it, the same reader from the NAME ALONE on the shortlist (same rule; 100 answered): 12m over all companies +1.2% (6 of 20 above zero), ahead of 88% of random lists; 12m over its industry group +19.0% (11 of 20 above zero), ahead of 97% of random lists
  its tightness against the 12m excess inside the shortlist: -0.00 (90% -0.17 to +0.18), n 100

ARM A (reader opus46 gets the step table and the companies that had not run, and names five tight steps and twenty companies): valid runs 3 of 3
  run 1: 12m over all companies +8.8% (8 of 20 above zero), ahead of 74% of random lists; 12m over its industry group +13.1% (8 of 20 above zero), ahead of 84% of random lists
  run 2: 12m over all companies +34.7% (8 of 20 above zero), ahead of 96% of random lists; 12m over its industry group +38.9% (9 of 20 above zero), ahead of 99% of random lists
  run 3: 12m over all companies +36.9% (9 of 20 above zero), ahead of 97% of random lists; 12m over its industry group +38.3% (9 of 20 above zero), ahead of 98% of random lists
  companies named in two runs or more (20): 12m over all companies +36.9% (9 of 20 above zero), ahead of 97% of random lists; 12m over its industry group +38.3% (9 of 20 above zero), ahead of 98% of random lists
  steps named tightest (runs): AI accelerators (3); Cables and line builders (3); Contractors and builders (3); Liquid cooling (3); Switches and optical systems (2); Nuclear plants, reactors and fuel (1)

THE BUSINESS ITSELF: sales growth of the four quarters after the stand minus the four before
companies with both: 267 of 325 (read errors 0); sales sped up at 185
  growth before the stand (a plain rule: fast growth slows) against the change in sales growth: +0.51 (90% +0.42 to +0.59), n 267
  arm D1 p_grow (reports read) against the change in sales growth: +0.41 (90% +0.31 to +0.51), n 249; Brier 0.229 (always 0.5: 0.250)
  arm D1 tightness (standing scores) against the change in sales growth: -0.21 (90% -0.31 to -0.11), n 245
  opus46 from the name alone, p_grow against the change in sales growth: -0.14 (90% -0.27 to -0.01), n 166; Brier 0.275 (always 0.5: 0.250)
  haiku45 from the name alone, p_grow against the change in sales growth: +0.01 (90% -0.09 to +0.11), n 267; Brier 0.267 (always 0.5: 0.250)
  sonnet55 from the name alone, p_grow against the change in sales growth: +0.21 (90% +0.05 to +0.36), n 122; Brier 0.247 (always 0.5: 0.250)
a report with company names was written for the lead only (sealed with the test's public key)
```

# Time-machine run 52622245230 attempt 1: bio-test    memory
finished 2026-12-29 21:57 UTC, code e132384
```
2.1.353 (Claude Code)
texts: bio_doc2_v1.md 52794da5a25f, bio_doc_v1.md 6a805b0ee5ba, bio_event_v1.md 0a9ec0d74197, bio_label_v1.md dcba9da925b5, bio_name_v1.md 47f6f8f9b6f8, tm_system_v1.txt b7d205516c99
tm-1.1.0: the ten test calls of addendum 2 (stand 2025-09-30; 201 companies)
command line tool: 2.1.353 (Claude Code)
help line: --effort <level> Effort level for the current session
help line: --forward-subagent-text Forward subagent text and thinking
switch names in the tool's program: MAX_THINKING_TOKENS yes, CLAUDE_CODE_DISABLE_THINKING yes
set for haiku45 in the biotech arms: MAX_THINKING_TOKENS=0, CLAUDE_CODE_DISABLE_THINKING=1
test N 1 (called): tokens in 820, out 84, thinking in the stream no, 2.0 s, valid
test N 2 (called): tokens in 820, out 81, thinking in the stream no, 2.2 s, valid
test N 3 (called): tokens in 821, out 85, thinking in the stream no, 2.0 s, valid
test N 4 (called): tokens in 824, out 87, thinking in the stream no, 2.0 s, valid
test N 5 (called): tokens in 820, out 97, thinking in the stream no, 2.5 s, valid
arm N, haiku45: mean tokens a call in 821, out 87
test B1 1 (called): tokens in 8742, out 382, thinking in the stream no, 5.1 s, valid
test B1 2 (called): tokens in 9037, out 382, thinking in the stream no, 4.7 s, valid
test B1 3 (called): tokens in 8952, out 338, thinking in the stream no, 4.5 s, valid
test B1 4 (called): tokens in 9679, out 381, thinking in the stream no, 4.8 s, valid
test B1 5 (called): tokens in 8360, out 317, thinking in the stream no, 4.0 s, valid
arm B1, haiku45: mean tokens a call in 8954, out 360

ESTIMATE of the whole run (calls x tokens a call):
| arm | reader | calls | in a call | out a call | tokens |
|---|---|---|---|---|---|
| N | haiku45 | 201 | 821 | 87 | 182508 |
| N | opus46 | 150 | 821 | 87 | 136200 |
| N | sonnet55 | 150 | 821 | 87 | 136200 |
| B1 | haiku45 | 156 | 8954 | 360 | 1452984 |
| E | haiku45 | 70 | 821 | 87 | 63560 |
| E | opus46 | 70 | 821 | 87 | 63560 |
| B2 | opus46 | 70 | 8954 | 360 | 651980 |
| L | sonnet55 | 70 | 6500 | 0 | 455000 |
by model: haiku45 1.70M; opus46 0.85M; sonnet55 0.59M
total 3.14M tokens; the cap told to the user 4-6M: WITHIN the cap
V taken as 70 (45% of the companies with a file) until B1 has run
E uses N's tokens a call, B2 uses B1's, L 6500 a call (in and out together); opus46 and sonnet55 in arm N use haiku45's N tokens a call (not measured: opus46 runs at effort medium and may think)
no return was opened by this step
```
log tail:
```
test N 5 (called): tokens in 820, out 97, thinking in the stream no, 2.5 s, valid
arm N, haiku45: mean tokens a call in 821, out 87
test B1 1 (called): tokens in 8742, out 382, thinking in the stream no, 5.1 s, valid
test B1 2 (called): tokens in 9037, out 382, thinking in the stream no, 4.7 s, valid
test B1 3 (called): tokens in 8952, out 338, thinking in the stream no, 4.5 s, valid
test B1 4 (called): tokens in 9679, out 381, thinking in the stream no, 4.8 s, valid
test B1 5 (called): tokens in 8360, out 317, thinking in the stream no, 4.0 s, valid
arm B1, haiku45: mean tokens a call in 8954, out 360

ESTIMATE of the whole run (calls x tokens a call):
| arm | reader | calls | in a call | out a call | tokens |
|---|---|---|---|---|---|
| N | haiku45 | 201 | 821 | 87 | 182508 |
| N | opus46 | 150 | 821 | 87 | 136200 |
| N | sonnet55 | 150 | 821 | 87 | 136200 |
| B1 | haiku45 | 156 | 8954 | 360 | 1452984 |
| E | haiku45 | 70 | 821 | 87 | 63560 |
| E | opus46 | 70 | 821 | 87 | 63560 |
| B2 | opus46 | 70 | 8954 | 360 | 651980 |
| L | sonnet55 | 70 | 6500 | 0 | 455000 |
by model: haiku45 1.70M; opus46 0.85M; sonnet55 0.59M
total 3.14M tokens; the cap told to the user 4-6M: WITHIN the cap
V taken as 70 (45% of the companies with a file) until B1 has run
E uses N's tokens a call, B2 uses B1's, L 6500 a call (in and out together); opus46 and sonnet55 in arm N use haiku45's N tokens a call (not measured: opus46 runs at effort medium and may think)
no return was opened by this step
```

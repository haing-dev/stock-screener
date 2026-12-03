# Repair plan for the 37 weaknesses (registered 2026-12-02, TESTING_PROTOCOL 7.14)

Status words: **fixed** (rule or reading changed in 7.14), **re-read** (descriptive figure from committed data, script
tools/gm_repairs/reread.py), **PC job** (needs the engine or locked data on the PC; registered before its code, checked
before it runs), **later** (needs new data, an outside source or the user's yes), **process** (changes how future work
is done; no number), **accepted** (no action: did not bite or not worth the cost).

| item | weakness (short) | status | what is done |
|---|---|---|---|
| R01 | holdout pass ignores holdout Sharpe | fixed + re-read | planning Sharpe = holdout figure with bootstrap range (7.14 item 1); second live band (item 2) |
| R02 | selection discount too small | fixed + re-read | design figures quoted with the holdout/design ratio; AQR decay anchor (item 7) |
| R03 | discount formula switched after results | fixed | one pinned figure; all variants printed beside it |
| R04 | holdout judged an object chosen after Core | re-read (pod level); PC job (sub-legs) | six criteria for each pod and the equal-risk pod mix; rule-5 sub-legs on the PC |
| R05 | tail margins emptied Core | answered (PC job ran) | S3 recomputed without Value in the "with" book; deciding month printed; false-fail simulation of the 3-part form |
| R06 | "adds to the book" never tested | re-read | alpha on the A2-final book and tail change for pods and watch-list rules (design months) |
| R07 | card rules test a translation | process | second blind derivation before any new card rule; no new card rule on history (draft B5) |
| R08 | design tests cannot see hindsight | process | card rules judged live only; decoy-rule test only if a card rule is ever proposed for promotion |
| R09 | revised data, survivors | answered for US CPI (PC job gm_repairs_v2 ran); EM currencies later | first-release US CPI: book 1.435 / 0.3735 against 1.439 / 0.3734 as run; the excluded EM currencies still open |
| R10 | free return levels unchecked | answered (PC job gm_repairs_v2 ran) | free vs LSEG front-contract returns, 15 commodity markets: median correlation 0.98; 8 agricultural / livestock markets and gasoline differ by more than the set limit |
| R11 | investors' edge assumed | later (outside) | public annual fund returns where they exist |
| R12 | holdout bars set knowing 2022 | re-read (outside) | six criteria applied to AQR TSMOM 2011-2026 |
| R13 | one cost table since 1975 | answered (PC job gm_repairs_v2 ran) | era costs: design 1.44 -> 1.16 (our table by era) or 0.86 (published table); holdout 0.37 unchanged on our table, 0.26 on the published one |
| R14 | set-aside markets never run | later (user's yes) | draft B3; opening the 45 markets cannot be undone |
| R15 | falsifiers had no consequence | fixed | a holding falsifier blocks Incubator; card 3 R2, card 4 R5 -> undecided |
| R16 | false-pass rate understated | re-read | worst fall and worst quarter restated at 10% volatility |
| R17 | holdout Sharpe vs sleeves | answered (PC job ran) | pod correlations and the share-weighted pod mix beside the book |
| R18 | missing commodity months | answered (PC jobs gm_repairs_v1, v2 ran) | missing months listed; filled from daily files: 358 -> 45 and 238 -> 18 missing market-months; book 1.446 / 0.3781 |
| R19 | F0 bars always-on rules | PC job (later) | episodes recounted at each rule's own window level |
| R20 | rule-5 reading | process | any new dating read by a reader blind to results |
| R21 | A2 test tilted to the incumbent | answered (PC job ran) | A2 challenger's 2011-2026 Sharpe beside the incumbent's (descriptive) |
| R22 | hindsight in the menu | PC job | 2011-2026 Sharpe of each rebuildable design variant against its design rank |
| R23 | checks not independent | process | different-family or human reader for one build per quarter; run ids per agent in commits |
| R24 | consequences replaced after results | fixed | rule-change procedure and running count (7.14 item 6) |
| R25 | checker test narrow, unit error passed | process | hand-worked check for every printed figure (draft C5); unit/scale plants in the next checker test |
| R26 | one-day-late figure, month-end | later (live) | paper-trade the first days after month end in the live record |
| R27 | inputs break inside holdout | answered (PC job ran) | holdout Sharpe without markets whose inputs end or switch |
| R28 | Shelved permanent | fixed | undecided Shelved items stay on the live watch list |
| R29 | forecast ledger coded knowing outcomes | later | re-code 100 rows masked |
| R30 | only outside yardstick a backtest | re-read (outside) | AQR TSMOM post-publication record |
| R31 | claim packs' completeness | process | recall check before any new card |
| R32 | card knobs and Compass windows | process | counted as seen in any new card |
| R33 | rebuild test fails near zero | answered (PC job ran) | S4 on an absolute footing |
| R34 | D5 holdout reading wrong | fixed | reading withdrawn |
| R35 | thesis register dating | later (outside) | open primary sources if a dating decides anything again |
| R36 | placebo blocks standing premia | accepted | did not bite |
| R37 | X1 gate unadjusted | accepted | did not bite (0.564 vs chance 0.18) |

Running count of rule changes made after a result (7.14 item 6): 5.

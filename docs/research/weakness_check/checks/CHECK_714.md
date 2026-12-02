# CHECK 7.14: independent check of tools/gm_repairs/reread.py, reread_v1.txt, repairs.json, site Checks section

Checked at branch repairs-714 (9d187fd; HEAD 7d95e1c merges 7a1f118). Own script, which does not import reread.py or gm:
checker_714/check.py and r06.py, with its own stationary bootstrap and its own OLS.

## VERDICT: APPROVED WITH CORRECTIONS

Every figure in reread_v1.txt reproduces from the committed data. The corrections below are about how readings are
assigned and labelled, and one test-coverage gap. Corrections 1-5 must be fixed before the site is published.

### Reproduced (own code)
- Book Sharpe: design 1.4394 (432 months), holdout 0.3734 (189 months).
- Bootstrap range: own run 0.03 to 0.72 (3,000 resamples); printed 0.03 to 0.74. The method matches the registration
  (gm.stats._stationary_idx: Politis-Romano, mean block 12, 10,000 resamples, seed 20261101, 5th/95th percentiles).
- band36: the first 36 columns of the same stationary index give a correct 36-month draw.
- Standard errors 0.171 / 0.253 and the precision-weighted figure 0.926. Variants 1.18 / 0.90 / 0.06 / 0.00 / 0.36.
  Ratio 0.259.
- R04: all eight rows match to the printed digit (book 6/6, BASE 6/6, trend 4, carry 4, value 3, econ 3, equal-risk
  3, 45/25/15/15 4). The 63 quarters are complete.
- R16: volatility 7.2%, scale 1.385, -22.3% / -9.9% (an exact rescale gives -21.9%, so the linear approximation is
  fine).
- R17: all six correlations, average +0.01, mix Sharpes 0.05 and -0.04.
- R06: alpha and beta match exactly. p matches with my own block-6 bootstrap (0.706 vs 0.723, 0.016, 0.761, 0.614,
  0.570, 0.024, 0.002, 0.013). The units are right: monthly alpha x 1200 = %/yr. The add-to-book deltas match.
- AQR: date parsing is right (TSMOM datetimes; Century "%m/%d/%Y" strings, no rows lost). Counts 312 / 185 and
  432 / 182. Sharpes 1.40->0.36, 0.91->0.06, 0.87->0.23, 1.36->0.33. Readings are right under the 0.25 rule.
  TSMOM 2011-01..2026-05: 5 of 6 (61 complete quarters).
- Item 4: the B2 report prints FALSIFIER "holds" for card 3 R2 (line 201) and card 4 R5 (line 271), and "does not
  hold" for card 2 R1 and card 4 R1. The strategies.json status changes are right.
- Item 8, R06 block: the code uses gm.stats.alpha_boot, block 6. This is the registered E10 wording ("whole months,
  mean block 6, 10,000 resamples, seed 20261101"), so there is no mismatch with 7.14 item 8, which only says "whole-month
  resamples".
- "Still open" counts against REPAIR_PLAN: fixed 7 (R01, R02, R03, R15, R24, R28, R34); re-read 6 (R04, R06, R12, R16,
  R17, R30); PC job 7 (R05, R18, R19, R21, R22, R27, R33), of which 5 are in gm_repairs_v1 (7a1f118: R05, R18, R21,
  R27, R33); later 8; process 7; accepted 2. Total 37. All correct.

### Corrections
1. **tools/gm_repairs/reread.py lines 41-46 (item 3). The label rule is applied inconsistently.**
   - The code reads "registered label rule passes" as "holds the best label open to it". On that reading, c2r1 and
     c4r1 pass because they hold Incubator.
   - Economic trend is a shadow pod under rule 5, so Core is closed to it and Incubator is the best label open. It
     holds Incubator, so by the code's own rule it should pass on design months. Its range is 0.29 to 0.78, so its
     design reading should be "shown"; the code prints "undecided".
   - The interpretation itself is not in the 7.14 text. The alternative (Incubator counts as a pass for trend, carry
     and econ) turns all three design readings into "shown". The 7.14 preamble requires every alternative to be printed
     beside the chosen one.
   - Fix: state the interpretation in the report, fix econ, and print the alternative line.
2. **reread.py lines 214-217 and index.html line 595. Readings on the period that was not judged are misleading.**
   - Book design (range 1.14 to 1.77) and c4r1 holdout (0.40 to 1.05) print "undecided" only because their label test
     belongs to the other period. On the site this shows as an amber "undecided" next to a range far above 0.2.
   - 7.14 item 3 defines the reading "over the item's judged months".
   - Fix: on the period that was not judged, print "– (not the judged period)", or a word based on the range alone that
     is labelled as such.
3. **gm_site/web/index.html line 595. The "Registered label" column is wrong for two rules.** It takes the holdout
   label first, so c2r1 and c4r1 show "label test on the other period" instead of "B2 Incubator". Use the design label
   whenever the holdout label is that placeholder.
4. **reread.py line 297 and index.html line 587. The window label "AQR 1975-2010" is wrong for TSMOM.**
   - TSMOM data start at 1985-01 (312 months), so its "design" window is 1985-2010.
   - Fix: print the real first month. Print our trend over the same window beside it: 1.04 -> 0.09, ratio 0.09, still
     "shared". This does not change the reading.
   - The same applies to our value pod, which starts in 1982-04.
5. **tests/gm_repairs_reread_smoke.py. Not every printed figure has a hand-worked check, as 7.14 item 8 requires.**
   - The test covers only the basic functions: Sharpe, worst fall, quarters, reading, se and the pass bars.
   - Missing: the bootstrap range and band36, the precision-weighted figure (hand value: 0.926 from se 0.171 / 0.253),
     the correlation and 2022 criteria, the R06 alpha and add-to-book deltas, the R16 scale, the R17 mix and its
     scaling, and the AQR parsing (counts 312 / 432 / 182, first months).
   - Fix: add hand checks, on small synthetic inputs where needed, or record the departure.
6. **reread.py line 261. The R06 report line does not name its bootstrap block.** Print "mean block 6 (E10)". 7.14
   item 1 uses block 12, and a reader will otherwise assume 12 here too.
7. **reread.py lines 256-259 (R06 add-to-book deltas). The deltas measure one month.**
   - The book's design max fall (-19.0%) is a single month, 1987-10. So both deltas only measure October 1987.
   - The zero deltas for c3r2, c4r1 and c4r5 mean "flat or not yet running in 10/1987", not "no tail effect".
   - For the pods, the code adds a whole pod that is already inside the book.
   - Fix: add a note line.
8. **R04 econ row and the equal-risk mix row. One month drives both.**
   - Economic trend alone loses 37.4% in 2020-03, which is about 13 standard deviations at its design volatility of
     9.6%. The book made +6.0% that month.
   - That month gives econ its -47.2% worst fall and -46.1% worst quarter, and drives the equal-risk mix's -28.2% worst
     quarter.
   - Fix: flag it on the report line and on the site. Have the PC job confirm that the pod-alone series for that month
     is not an artefact of its scaler or caps before anyone reads econ's marks.
9. **index.html line 605 ("parts don't add up"). The claim is supported but needs context.**
   - Holdout: mix 0.05 vs book 0.37. Without 2020-03: 0.10 vs 0.33.
   - On design months the same mix gives 1.42 vs the book's 1.44 (correlation 0.96). Print this beside the holdout
     figure, because the design match is what makes the holdout gap meaningful.
   - "Something inside the book ... accounts for the gap" is a hypothesis until the R17 PC job runs. Change it to "may
     account for".
10. **reread.py lines 229-236. The volatility scaling of the R04 mixes was chosen after the fact.**
    - The mixes are rescaled to the book's design volatility. This choice is not registered.
    - It changes the worst-fall and worst-quarter levels (the pass marks), though not Sharpe, correlation or signs.
    - Fix: label it as a choice made in sight of the data and print the 10%-volatility alternative.
11. **Site TSMOM row. The volatility basis differs from the book's.**
    - The row shows TSMOM at its own 13.1% volatility. At 10% its worst fall is about -21%, which would give 6 of 6.
    - R16 restates our book at 10%, so add a note for a like-for-like comparison. This also supports the "easy marks"
      text.
12. **repairs.json. Nothing ties it to the series it was computed from.** It carries no sha256 of series.csv. Add the
    hash, and make gm_site/build.py refuse a repairs.json that does not match.
13. **7.14 item 1 wording. The se formula is ambiguous.**
    - "sqrt((1 + SR^2/2)/n) x sqrt(12) on monthly n" does not say whether SR is the monthly or the annual figure.
    - The code uses monthly SR, the correct form, giving 0.93. Using annual SR gives 0.85.
    - Fix: state the monthly form in the report line.

The other plain-language claims are supported by the printed figures:
- The 26% share and the "not credible" wording for 1.18 (3.1 standard errors).
- "The parts are weak part by part."
- The 7.2% volatility vs the 10% target (config book_vol 0.10).
- "AQR's trend factor gained in 2022" (+24.7%).
- The two steepener rules downgraded.
- The rule-change count of 5.
- The "Still open" counts.

### In plain terms
The numbers are right; I got the same figures with my own code. The problems are in how a few results are labelled:
- One part (Economic trend) is marked "undecided" when the script's own rule says "shown".
- Two results look "undecided" only because they were read on the period they were not judged on.
- AQR's trend factor starts in 1985, not 1975.
- One month (March 2020) makes the Economic trend part look much worse than it otherwise would.

Fix these labels before the site goes up. No verdict changes.

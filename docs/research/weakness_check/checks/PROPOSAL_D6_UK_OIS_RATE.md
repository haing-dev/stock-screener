# Proposal (session lead): UK 3-month rate from the Bank of England's SONIA swap (OIS) curve, fifth attempt for D2

Date 2026-12-22. Proposed by the session lead; NOT approved by the lead. A referee that did not propose it rules
(TESTING_PROTOCOL 7.14 item 6). Nothing below has been read, run or changed.

## 1. The user's word
On 2026-12-21 the lead asked, in these words, three times: "Want me to put the Bank of England's 3-month SONIA swap
rate to a referee as the UK 3-month rate, so the three UK markets stay in the book after February?" The user answered
on 2026-12-22: "sure, please pull what's needed,". The lead reads this as her yes to adopting that rate IF a referee
approves and the registered check passes. The referee rules whether that reading is enough for 7.14 item 6's "user's
yes", or whether she must be asked again with the check's printed numbers in front of her.

## 2. Where D2 stands (gm/CHANGES.md, entries "UK 3-month rate, third attempt" and "fourth attempt")
- The registered UK rate IR3TIB01GBM156N (OECD) ends 2026-01; the engine carries it 12 months, to 2027-01.
- Four attempts found no replacement that meets 7.10 item 2's definition (a 3-month sterling interbank or bill rate):
  BoE IUMAJNB ended 2017-06; the OECD's own service ended 2026-02; Bank Rate missed the 0.25 bar (0.315); the DMO bill
  report cannot be read by a runner (bot protection).
- Third attempt, candidate (c), BoE OIS 3 months: read by run 48496324476 (132 months 2016-01..2026-12, last month
  available), LISTED and not accepted: it DEPARTS from the definition (a swap on the overnight rate, month-end level),
  and the check's overlap window (months up to 2010-12) held no month, because the "2009 to 2015" workbook has no
  "spot, short end" sheet. No value was printed.
- The fallback is in force: from the 2027-02 decision fx_gbp, bd_gb_10y and st_gb_5y hold no position.
- A web search on 2026-12-21 found no further free, still-published 3-month sterling interbank or bill series (FRED
  IR3TIB01GBM156N ended 2026-01, IR3TTS01GBM156N stale since 2018, Eurostat and the ECB no longer carry the UK).

## 3. What is proposed
1. Candidate: exactly the third attempt's candidate (c): same archive, same latest file, same sheet rule, same maturity
   (0.25 year), month-end level; no new source and no new parsing rule.
2. Check, registered before the data is read again. The third attempt's check could not judge (c) because its overlap
   window ended at 2010-12. The holdout years are spent (2026-11-29), so the overlap may now lie in them, for a
   comparison of two interest-rate series only (no return, position or statistic of any strategy):
   - overlap = every month 2016-01..2026-01 in which both (c) and IR3TIB01GBM156N have a value (121 expected);
   - PASS = available as before (observations after 2026-01, the last within 3 months of the run) AND mean absolute
     difference over the overlap at most 0.25 percentage point (the bar of attempts 1-4, unchanged);
   - printed: overlap months, first and last, mean and largest absolute difference, the mean signed difference, the
     last observation's month; the same three figures for 2016-2019, 2020-2021 and 2022-2026-01 (reported, not gating).
   - one run in GitHub Actions by the existing hand-started workflow; a second only on a code fault.
3. Use on a PASS (with the user's yes as ruled in section 1): in tools/gm_live only (gm/ untouched), rates.ADOPTED GB
   = True; gm.panel.rate3m("GB") takes (c)'s month-end value for months from M on, with no level adjustment; the live
   workflows fetch the two BoE files each run into the raw store (continue-on-error); a missing file keeps the carried
   rate and the health flag, and the registered fallback applies again at any decision month whose rate is missing.
   Open point for the referee: M. Option A: M = 2026-10, as E1 (euro) and as (d) would have been: the recorded
   2026-10 and 2026-11 rows of the lines that hold UK markets would be restated once. Option B: M = the first month
   whose rows are not yet official (2026-12), so no official row changes. The lead prefers B (no restatement; the
   months before it keep the carried value they were recorded with).
4. On a FAIL or "not available": nothing changes; the fallback stays; no further candidate is tried on this entry.
5. Departure, stated: an OIS rate is not an interbank or bill rate. Sterling LIBOR ended in 2021 and the OECD's UK
   interbank series stopped in 2026; a 3-month SONIA swap rate is what sterling markets now quote for the 3-month
   horizon. The departure changes 7.10 item 2's definition for the UK from the adoption month on, so it is a rule
   change made after a result: the running count would rise by one (13 -> 14, or 14 -> 15 if another counted entry is
   registered first), and gm_site/web/record.html states the new count.
6. What does NOT change: the frozen record, every month before M, the euro entry E1, the fallback rule itself, the
   pass mark 0.25, any verdict.

## 4. Questions for the referee
- Is the overlap window 2016-01..2026-01 acceptable (holdout spent; comparison of rate series only)? Should the bar
  apply to the whole window or also to each sub-period?
- Month-end level against the OECD's monthly average: accept as registered in the third attempt, or require a
  monthly average of the daily OIS file (the daily archive would be a new source)?
- M: option A or B.
- Is the user's answer of 2026-12-22 the yes that 7.14 item 6 needs?
- The count.

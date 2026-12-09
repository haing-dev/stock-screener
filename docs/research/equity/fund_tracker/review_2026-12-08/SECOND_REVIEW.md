# Fund Tracker: second review (2026-12-08)

Asked: review the foundational logic, the metric calculations and the code of the whole Fund Tracker, and say what a
top hedge fund manager would track about other funds differently.

Scope: crash-triage `pipeline/funds.py`, `common.py` (prices), `build_fundsite.py`, `fundsite/` (page and Worker),
`funds.yml`, `fundsite.yml`; stock-screener `tools/equity/wrds/eq_shf.py`; the seven tabs as built 2026-12-08
04:17-04:21 UTC (crash-triage cde51cd15). Public data only. NOTHING on the site or in the code was changed.

Relation to the review of 2026-12-07 (`../review_2026-12-07/REVIEW.md`): the checks here were written and run before
that file was read. Section 2 says where the two agree, section 3 holds what is new, sections 4-5 answer the manager
question and adjust the order of work. Its findings on peer groups (4.4) and on the accumulation table (4.5) were not
re-run here.

Files: `scan.py`, `recalc.py`, `implied.py`, `follower.py` (run from the crash-triage pipeline folder:
`python3 <script> <book>`), `output.txt` (their output for the seven tabs), `null_sim.py` (synthetic numbers only).

## 1. Verdict

| Part | Verdict |
|---|---|
| Logic | A list of past winners. The label "consistent" goes to about 4 in 10 funds that have no skill at all (3.1). No table has been tested on later data. |
| Metrics | The arithmetic is right where prices exist. Prices are missing or wrong often enough to change who is shown: three tabs have a wrong number one, and 29 of the 60 shown funds have a quarter with under 80% of the top 20 priced. |
| Code | Runs daily, unattended, and resumes after failures. No tests, no check before publishing, one 849-line file. |
| A top manager | Does not rank funds. Watches a few specialists' large new positions, reads faster filings than the 13F, maps crowding in the own book, and reads non-US and short-side disclosures that the tracker does not touch (section 4). |

## 2. Agreement with the 2026-12-07 review (recomputed independently)

| Finding | 2026-12-07 | Here (data of 2026-12-08) |
|---|---|---|
| Glendon, number 1 of Special situations | 161.9 -> 21.5% a year | same; 5th of 12 without the bad price |
| L1 Capital, number 1 of Mining & materials | 39.6 -> 26.3% a year | same; 3rd of 4 |
| Top-20 rows whose return starts from a price more than 7 days old | 57 | 57 |
| Shown funds with a quarter under 80% priced | 33 of 61 | 29 of 60 (prices kept loading) |
| Cause | `close_on()` has no age limit; vendor files join two securities under one ticker | confirmed (funds.py lines 394, 404, 526) |

New since then: Prescott Group is number 1 of Generalists at 145.7% a year, from the same Diebold Nixdorf price file
as Glendon (old shares at $0.08 on 2023-07-28, next row $40.25 on 2024-08-26, read as +55,725% in Q3 2024). Without
that row: 16.5% a year, 18th of 24. Three tabs now show a wrong number one, from two price files (Diebold; Solaris
Resources for L1).

## 3. New findings

### 3.1 The "consistent" label is close to what luck gives
`null_sim.py`: 400,000 simulated funds per case with no skill (quarterly return against the sector fund: average
zero, normal). Share that passes the page's rule (ahead of the sector fund over 5 years, ahead in 3 of 5 four-quarter
blocks, ahead of SPY):

| Sector fund against SPY over the 5 years | Tracking error 10% a year | 15% | 20% | 30% |
|---|---|---|---|---|
| Level with SPY or ahead (Tech, Energy, Mining, Generalists) | 41% | 41% | 41% | 41% |
| 5 points a year behind (Financials) | 13% | 22% | 27% | 32% |
| 7.5 points a year behind (Biotech, Special situations) | 5% | 13% | 20% | 27% |

- "Ahead in 3 of 5 years" adds little: 82% of no-skill funds that are ahead over 5 years also pass it.
- Luck alone fills a table. Of 34 no-skill funds, the best 9 lead the sector fund by 5 to 11 points a year on
  average; of 653, the best 25 lead by 10 to 19 (tracking error 10 to 20% a year).
- The Generalists screen has that shape: 653 screened, 151 ahead of SPY, 124 "consistent" (82% of those ahead). A
  no-skill population centred 4 to 7 points a year below SPY gives the same 23% ahead, and 76 to 77% of those pass
  3 of 5.

This does not show that no fund has skill. It shows that the label cannot tell skill from luck, which fits the
project's own scorecard of 2026-11-18 (rank in one 5-year block against the next: +0.14 and -0.05).

### 3.2 The page's return is not what a follower gets
The page counts each quarter from the quarter end. The holdings become public about 45 days later (median 45 days
in every tab). `follower.py` buys the same weights at the first close after the filing and holds to the first close
after the next filing; same priced rows both ways; lead = points a year over the sector fund on the same dates.
"Ahead" = ahead of the sector fund over 5 years and in 3 of 5 blocks.

| Tab | Funds ahead on the page's basis | Lead, quarter-end basis | Lead, bought after filing | Still ahead |
|---|---|---|---|---|
| Biotech | 18 | +9.2 | +7.4 | 17 |
| Tech & AI | 9 | +12.3 | +7.5 | 7 |
| Generalists | 24 | +9.4 | +6.7 | 22 |
| Financials | 5 | +7.1 | +6.2 | 5 |
| Special situations | 23 | +8.7 | +8.2 | 22 |
| Mining & materials | 4 | +8.6 | +8.9 | 4 |
| Energy | 0 | | | |

Single funds move far more than the averages: FengHe 62.5 -> 38.9% a year, Tontine 43.0 -> 23.1, NWI 27.7 -> 13.8,
Castle Hook 24.5 -> 10.8, Octagon 13.3 -> 3.5; Slate Path rises, 28.9 -> 33.1. Part of the average fall is selection
(the funds were picked on the first measure). Same five years, descriptive, not a test.

### 3.3 The filings can price what the vendors cannot
Every 13F row carries value and shares, so value / shares is a quarter-end price for that CUSIP, including CUSIPs
that no longer map to a ticker. `implied.py` takes the median over all stored filings (8,842 filings, 14,114 CUSIPs)
and reads splits from holders' share counts.

- Accuracy: on 81,052 top-20 rows that also have a vendor price, the implied quarter return is within 2 points of
  the vendor's in 97 to 100% of rows per tab (median gap 0.00). Spot check on Frontier, Activision and Pioneer: the
  implied prices are the quarter-end closes.
- Fill: 76 to 94% of the unpriced weight gets a return.

| Tab | Top-20 weight without a price today | Filled from the filings | Funds with every quarter 90%+ priced, before -> after |
|---|---|---|---|
| Biotech | 3% | 90% | 18 -> 33 of 34 |
| Tech & AI | 5% | 88% | 34 -> 53 of 64 |
| Generalists | 10% | 94% | 11 -> 32 of 38 |
| Financials | 12% | 94% | 7 -> 20 of 24 |
| Mining & materials | 12% | 90% | 1 -> 4 of 9 |
| Energy | 13% | 92% | 2 -> 15 of 22 |
| Special situations | 24% | 76% | 2 -> 17 of 39 |
| All | | | 75 -> 174 of 230 |

- Effect on who is shown (stale prices refused in both): 13 changes. Energy gets its first two funds (Merewether,
  Chickasaw). Generalists lose five (Maple Rock, Prescott, Cartenna, Hill City, Junto) and gain two (Portolan,
  WindAcre). Special situations lose two (King Street, Owl Creek) and gain one (Engine Capital). Biotech gains one
  (Affinity). Mining, Financials and Tech keep their lists.
- Merger funds move most, because takeover targets were the dropped rows: Pentwater +16.0 points a year, TIG +13.5,
  Water Island +11.3.
- Limits: no price for the quarter in which a stock disappears (deal closing, bankruptcy); a CUSIP change breaks the
  chain for one quarter; a price from a single filer needs a sanity bound (single filers do report wrong units);
  tested on quarter-end returns only.
- The SEC's bulk Form 13F data sets hold the same value and share rows for all filers, so one quarter-end price
  list for every 13(f) security can be built from public data.

### 3.4 Why half the CUSIPs have no ticker (tested live)
`figi.json`: 8,842 of 16,814 CUSIPs have no ticker; all but 115 have been looked up twice. Asked directly on
2026-12-08, OpenFIGI answers "No identifier found" under the US composite code for Frontier (35909D109), Masimo
(574795100), Warner Bros. Discovery (934423104), Electronic Arts (285512109) and Service Properties (81761L102);
General Motors still maps. Asked without an exchange, Frontier comes back as FYBR on venue codes UB and UX, which
`US_EXCH` (funds.py line 65) filters out, so the second lookup cannot recover it. The unpriced list is mostly
companies that were bought, merged or re-registered. A ticker alone would not help: the price vendor has no history
for delisted tickers (Hess, Civitas: "ticker known, no price").

### 3.5 Smaller points on the calculation
- "Years ahead" are five rolling four-quarter blocks ending at the last quarter, not calendar years. They shift
  every quarter and differ from the calendar years used in the WRDS screens.
- "Holdings priced" shows the median quarter. The worst quarter matters: Polar Capital shows 98% and has a quarter
  at 53%.
- Price return only, for stocks and benchmarks. Spin-offs are handled (the vendor rescales the history; General
  Electric and 3M checked).
- Option rows are dropped at parsing (`parse_table`, line 150). Right for the return, but a top 20 with large puts
  against it is a hedged book and reads as a plain long book.
- "Est. P&L on current holdings" covers only what is still held; positions sold at a loss are gone. It is not a
  performance figure.
- `LAST_Q` for every tab hangs on the XBI price file (line 713): if that file stops updating, all seven tabs freeze
  without an error.

## 4. What a top manager tracks about other funds

| What they want to know | Where they read it | How fresh | In the tracker |
|---|---|---|---|
| Who else holds my names and how fast they could leave (crowding, exit risk) | 13F of all holders: share of the company held by fast money, days of trading volume to exit | quarterly | no; the "also owned by" column is a start |
| A specialist's large new bet | Schedule 13D / 13G; Form 4 once above 10%; named buyers in offering and private-placement announcements | 2 to 5 business days (institutions on 13G: 45 days after the quarter) | no; 13F only, 6 to 19 weeks old |
| Stakes in non-US companies (most of Mining, much of Energy) | Canada: early warning report at 10% and each further 2%; Australia: substantial holder notice at 5% and each 1 point | 2 days | no; a 13F lists only US-listed securities |
| Who is short | EU: named net short positions from 0.5% of a company. UK: totals per company only since 13 July 2026. US: managers' shorts are not public; reports to the SEC on Form SHO start in February 2028 | daily (EU) | no |
| The whole book of long-only managers (Oakmark, Polar, Sanders) | Form N-PORT per fund: every position, non-US included | quarterly, 60 days late | no |
| Is the 13F the fund | 13F value against firm assets (Form ADV), share of the book gone by the next 13F, option rows | yearly / quarterly | no |
| Is a holder under pressure | 13F value shrinking faster than prices, fund closures | quarterly | no |
| Why they own it | 13D "purpose" text, letters, interviews | as published | the transcript library exists, not linked |
| Is this manager worth following | record of the large new positions from the filing date (hit rate, size of wins against losses), slow and concentrated funds first | | no; trailing 5-year rank |

Out of reach without paying: prime-broker crowding reports, borrow cost, swaps, private holdings.

Published work behind two of these choices: managers who hold concentrated positions for years outperform, fast
traders do not (Cremers and Pareek 2016); stocks crowded with hedge funds fall harder in stress (Brown, Howard and
Lundblad 2022). Listings checked, papers not re-read here.

## 5. Changes to the order of work in the 2026-12-07 review

Its Part 1 (make today's page correct) stands. Four changes:

1. Price from the filings first (3.3): free, tested here, closes most holes at once. Add the missing venue codes to
   the ticker lookup. A vendor with delisted history and dividends becomes a later step.
2. Show two returns per fund: what they held (from the quarter end) and what a follower gets (from the filing).
3. Take the rank tags and the word "consistent" off the page until the registered test (its Part 4) has run; print
   the luck odds of 3.1 beside the table instead.
4. For Mining and Energy, read the Canadian and Australian holder notices before more 13F work: that is where those
   funds' large stakes are disclosed.

## 6. Limits of this review

- Same five years and funds already picked as winners: every figure here describes, none tests.
- The simulation assumes normal quarterly returns with a fixed tracking error. Real top-20 books have fatter tails,
  which makes lucky outliers larger, not smaller.
- Not re-run from the first review: peer groups (4.4), accumulation counts (4.5).
- Which unpriced companies were bought and which re-registered was not checked name by name.

## 7. In plain terms

The tracker adds up correctly, but it measures the wrong thing with holes in the data. It lists funds that did well
over the last five years; about four in ten funds with no skill would earn the same label by luck. Two bad price
files put the wrong fund at number one in three tabs, and half of the shown funds are ranked with part of their
portfolio missing. Most of the missing prices can be filled for free from the filings themselves. The best investors
do not rank each other on past returns: they watch what a few trusted specialists buy in size, use filings that
arrive in days, check who is crowded into the same stocks, and read the foreign and short-selling disclosures that
this tracker does not use.

## Sources opened for this review

- SEC, Schedule 13D / 13G deadlines (2023 amendments): https://www.sec.gov/files/33-11253-fact-sheet.pdf
- SEC, Form 13F data sets: https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets
- Form SHO, first filings February 2028 (Morgan Lewis, 2025-12):
  https://www.morganlewis.com/pubs/2025/12/short-sale-reporting-on-form-sho-compliance-date-further-extended-to-2028
- Form N-PORT, proposed rule of 2026-02-23 (public: third month of each quarter, 60 days later):
  https://www.govinfo.gov/content/pkg/FR-2026-02-23/pdf/2026-03460.pdf
- UK short selling, totals per company from 13 July 2026 (FCA; Linklaters):
  https://www.fca.org.uk/news/press-releases/fca-introduces-clearer-and-simpler-short-selling-rules ,
  https://financialregulation.linklaters.com/post/102mrj0/fca-changes-uk-short-selling-rules
- EU short selling thresholds (ESMA): https://www.esma.europa.eu/esmas-activities/markets-and-infrastructure/short-selling
- Canada, early warning reports (Davies): https://publications.dwpv.com/shareholder-activism-guide-2023/8/
- Australia, substantial holdings (Allens):
  https://www.allens.com.au/insights-news/explore/2026/the-allens-handbook-on-takeovers-in-australia/shareholding-thresholds/
- OpenFIGI mapping API, queried 2026-12-08: https://www.openfigi.com/api/documentation
- Cremers and Pareek, "Patient capital outperformance", Journal of Financial Economics 122 (2016), listing only:
  https://econpapers.repec.org/RePEc:eee:jfinec:v:122:y:2016:i:2:p:288-306
- Brown, Howard and Lundblad, "Crowded Trades and Tail Risk", Review of Financial Studies 35 (2022), listing only:
  https://ideas.repec.org/a/oup/rfinst/v35y2022i7p3231-3271..html

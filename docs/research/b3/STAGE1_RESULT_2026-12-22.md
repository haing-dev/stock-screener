# B3 stage 1: data check of the 45 set-aside markets, result (2026-12-22)

Job `tools/bbgq/jobs/b3_datacheck_v2.py` (b3_datacheck-2.0.0, sha256 a8474fdb...607228; design STAGE1_DATA_CHECK.md; check and
recheck CHECK_B3_DATACHECK_V1.md, approved to queue) ran on the PC on 2026-12-22 10:37 PC time. It read only the two
readers' inventory lists (names, months, counts); no table was opened and no value was read, computed or printed
(guard: 9 opens, 8 files, 0 refused; self-check PASS over 10,534 cells; sealed-access log unchanged). Both locks AS
REGISTERED (Bloomberg d85a46cb..., LSEG 90322681...). The full report (646 lines, 487 series rows) stays on the PC and
in private notes; its sha256 is a5f0e46b792ec73062cb276869dd10483df493c506810f7678e21c0bf82eec7a.
This file is the public summary: market names, rule words, counts and the replacement list. Stage 1 only: nothing
here is a result of any rule on these markets, and the run itself (stage 3) still needs the user's yes.

## Words
`yes` = a licensed series with confirmed identity and at least 120 months serves the input. `new code` = served only by
currency forwards, which the engine does not read (it reads local 3-month rates). `open` = a missing input that free
data might supply (not checked at this stage). `guess` = only a guessed ticker. `no licensed` = no usable licensed
series. `n/a` = the book never uses that rule on that type of market (Value on commodities).

## By market
| Market | Type | Trend | Carry | Value | Economic trend | Inputs |
|---|---|---|---|---|---|---|
| cocoa | commodity | yes | yes | n/a | yes | served return_index front far; not served none |
| lean hogs | commodity | yes | yes | n/a | yes | served return_index front far; not served none |
| feeder cattle | commodity | yes | yes | n/a | yes | served return_index front far; not served none |
| KC wheat | commodity | yes | yes | n/a | yes | served return_index front far; not served none |
| soybean meal | commodity | no licensed | yes | n/a | no licensed | served front far; not served return_index |
| soybean oil | commodity | no licensed | yes | n/a | no licensed | served front far; not served return_index |
| aluminium | commodity | yes | yes | n/a | yes | served return_index front far; not served none; LME carry as cash vs 3-month possible only if registered in stage 3 |
| zinc | commodity | yes | yes | n/a | yes | served return_index front far; not served none; LME carry as cash vs 3-month possible only if registered in stage 3 |
| nickel | commodity | yes | yes | n/a | yes | served return_index front far; not served none; LME carry as cash vs 3-month possible only if registered in stage 3 |
| lead | commodity | yes | yes | n/a | yes | served return_index front far; not served none; LME carry as cash vs 3-month possible only if registered in stage 3 |
| gasoil | commodity | yes | yes | n/a | yes | served return_index front far; not served none |
| CNY | currency | new code | new code | guess | open | served spot forward; not served none |
| TWD | currency | new code | new code | open | open | served spot forward; not served none |
| INR | currency | new code | new code | yes | open | served spot forward; not served none |
| IDR | currency | new code | new code | yes | open | served spot forward; not served none |
| MYR | currency | new code | new code | open | open | served spot forward; not served none |
| THB | currency | new code | new code | open | open | served spot forward; not served none |
| PHP | currency | new code | new code | open | open | served spot forward; not served none |
| CLP | currency | new code | new code | open | open | served spot forward; not served none |
| COP | currency | new code | new code | open | open | served spot forward; not served none |
| PEN | currency | new code | new code | open | open | served spot forward; not served none |
| TRY | currency | new code | new code | yes | open | served spot forward; not served none |
| PLN | currency | new code | new code | yes | open | served spot forward; not served none |
| HUF | currency | new code | new code | open | open | served spot forward; not served none |
| CZK | currency | new code | new code | open | open | served spot forward; not served none |
| RUB | currency | guess | guess | guess | open | served none; not served spot forward |
| Korea | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| China | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| India | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Indonesia | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Thailand | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Malaysia | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Taiwan | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Philippines | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Brazil | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Mexico | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Colombia | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Chile | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Peru | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| South Africa | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Poland | bond | open | open | yes | open | served yield_long; not served none |
| Hungary | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Czech Republic | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Turkey | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |
| Russia | bond | no licensed | no licensed | no licensed | no licensed | served none; not served yield_long |

## Totals
```
TOTAL | rows | BBG | set-aside | status copy | identity copy | 134
TOTAL | rows | BBG | set-aside | status empty | identity no data | 2
TOTAL | rows | BBG | set-aside | status invalid | identity no data | 2
TOTAL | rows | BBG | set-aside | status ok | identity confirmed | 120
TOTAL | rows | BBG | set-aside | status ok | identity guess | 28
TOTAL | rows | BBG | set-aside | status requesting | identity no data | 74
TOTAL | rows | BBG | support | status invalid | identity no data | 1
TOTAL | rows | BBG | support | status ok | identity confirmed | 5
TOTAL | rows | BBG | support | status ok | identity guess | 6
TOTAL | rows | LSEG | set-aside | status ok | identity confirmed | 110
TOTAL | rows | LSEG | support | status ok | identity confirmed | 4
TOTAL | rows | LSEG | support | status ok | identity guess | 1
TOTAL | markets | commodity | trend | no licensed 2 | guess 0 | open 0 | new code 0 | yes 9 | n/a 0
TOTAL | markets | commodity | carry | no licensed 0 | guess 0 | open 0 | new code 0 | yes 11 | n/a 0
TOTAL | markets | commodity | value | no licensed 0 | guess 0 | open 0 | new code 0 | yes 0 | n/a 11
TOTAL | markets | commodity | econ | no licensed 2 | guess 0 | open 0 | new code 0 | yes 9 | n/a 0
TOTAL | markets | currency | trend | no licensed 0 | guess 1 | open 0 | new code 14 | yes 0 | n/a 0
TOTAL | markets | currency | carry | no licensed 0 | guess 1 | open 0 | new code 14 | yes 0 | n/a 0
TOTAL | markets | currency | value | no licensed 0 | guess 2 | open 9 | new code 0 | yes 4 | n/a 0
TOTAL | markets | currency | econ | no licensed 0 | guess 0 | open 15 | new code 0 | yes 0 | n/a 0
TOTAL | markets | bond | trend | no licensed 18 | guess 0 | open 1 | new code 0 | yes 0 | n/a 0
TOTAL | markets | bond | carry | no licensed 18 | guess 0 | open 1 | new code 0 | yes 0 | n/a 0
TOTAL | markets | bond | value | no licensed 18 | guess 0 | open 0 | new code 0 | yes 1 | n/a 0
TOTAL | markets | bond | econ | no licensed 18 | guess 0 | open 1 | new code 0 | yes 0 | n/a 0
TOTAL | replace lines | 22
```

## What would have to be replaced (22 inputs)
| Market | Type | Input | Bloomberg series: status / identity / months | LSEG | Proposed LSEG code (a guess, not pulled) |
|---|---|---|---|---|---|
| soybean meal | commodity | return_index | BCOMSM Index copy/copy/0 months | none pulled | none |
| soybean oil | commodity | return_index | BCOMBO Index copy/copy/0 months | none pulled | none |
| RUB | currency | spot | USDRUB Curncy copy/copy/0 months | none pulled | RUB= |
| RUB | currency | forward | RUB1M Curncy ok/guess/303 months; RUB3M Curncy ok/guess/303 months; RUB12M Curncy ok/guess/303 months | none pulled | RUB1M= RUB3M= |
| Korea | bond | yield_long | GVSK10YR Index copy/copy/0 months | none pulled | KR10YT=RR |
| China | bond | yield_long | GCNY10YR Index copy/copy/0 months | none pulled | CN10YT=RR |
| India | bond | yield_long | GIND10YR Index copy/copy/0 months | none pulled | IN10YT=RR |
| Indonesia | bond | yield_long | GIDN10YR Index copy/copy/0 months | none pulled | ID10YT=RR |
| Thailand | bond | yield_long | GVTL10YR Index copy/copy/0 months | none pulled | TH10YT=RR |
| Malaysia | bond | yield_long | MGIY10Y Index copy/copy/0 months | none pulled | MY10YT=RR |
| Taiwan | bond | yield_long | GTWN10Y Index copy/copy/0 months | none pulled | TW10YT=RR |
| Philippines | bond | yield_long | PDSF10YR Index copy/copy/0 months | none pulled | PH10YT=RR |
| Brazil | bond | yield_long | GEBR10Y Index copy/copy/0 months | none pulled | BR10YT=RR |
| Mexico | bond | yield_long | GMXN10YR Index copy/copy/0 months | none pulled | MX10YT=RR |
| Colombia | bond | yield_long | GCOL10Y Index copy/copy/0 months | none pulled | CO10YT=RR |
| Chile | bond | yield_long | CLGB10Y Index copy/copy/0 months | none pulled | CL10YT=RR |
| Peru | bond | yield_long | GRPE10Y Index copy/copy/0 months | none pulled | PE10YT=RR |
| South Africa | bond | yield_long | GSAB10YR Index copy/copy/0 months | none pulled | ZA10YT=RR |
| Hungary | bond | yield_long | GHGB10YR Index copy/copy/0 months | none pulled | HU10YT=RR |
| Czech Republic | bond | yield_long | CZGB10YR Index copy/copy/0 months | none pulled | CZ10YT=RR |
| Turkey | bond | yield_long | IECM10Y Index copy/copy/0 months | none pulled | TR10YT=RR |
| Russia | bond | yield_long | RUGE10Y Index copy/copy/0 months | none pulled | RU10YT=RR |

## Seal warnings printed by the job (names only)
```
META | seal_warning | Korea bond future BBG KE1 Comdty in catalog status ok held-back flag no
META | seal_warning | Korea bond future BBG KAA1 Comdty in catalog status ok held-back flag no
META | seal_warning | Korea bond future LSEG HP:KTBC1 in catalog status ok held-back flag no
META | seal_warning | Korea bond future LSEG HP:10TBC1 in catalog status ok held-back flag no
META | seal_warning | Korea bond future LSEG HP:LKTBC1 in catalog status empty held-back flag no
META | seal_warning | lseg_untouched pattern check RUB= NOT covered: a pull would arrive visible
META | seal_warning | lseg_untouched pattern check RUB3M= NOT covered: a pull would arrive visible
META | seal_warning | lseg_untouched pattern check KR10YT=RR NOT covered: a pull would arrive visible
META | seal_warning | lseg_untouched pattern check ZA10YT=RR NOT covered: a pull would arrive visible
META | seal_warning | lseg_untouched pattern check KTBC1 NOT covered: a pull would arrive visible
META | seal_warning | lseg_untouched pattern check 10TBC1 NOT covered: a pull would arrive visible
```
These are the subject of docs/research/b3/SEAL_GAP_KOREA_2026-12-21.md and of the proposal
PROPOSAL_SEAL_KOREA_RUB_EM.md (with a referee).

## Reading
- Commodities (11): nine have everything Trend, Carry and Economic trend need; soybean meal and soybean oil have
  futures prices (Carry) but their return index in the Bloomberg store is a pasted copy.
- Currencies (15): fourteen have spot and forwards, but the engine earns currency returns from local 3-month rates,
  which were not pulled; running them from forwards would be new code, to be registered at stage 3, or the local
  rates must come from free data (not checked yet). The rouble has only guessed forward tickers and a copied spot.
- Government bonds (19): eighteen have no usable 10-year yield: every Bloomberg series is a pasted copy of another
  series (the add-in fault of the first pull) and none was pulled from LSEG. Only Poland has one.
- So today a run could cover the commodities only. The bonds need 18 yields from LSEG (proposed codes above, guesses)
  or from free data; the currencies need local rates from free data or a registered forwards path.

## Next (inside stage 1; no value of a set-aside market is read)
1. A dates-and-counts check of the free sources named in the job's NOTE line (month-end EM 10-year yields, local
   3-month rates and CPI, exchange-rate indexes, free spot rates, front futures), run in a workflow that prints
   counts and keeps no file.
2. The seal change for the Korea futures, rouble and EM-yield codes (referee first), before any LSEG pull.
3. When LSEG access is back: one small file of 18 ten-year yields + the rouble codes + two commodity indexes.

## In plain terms
We looked only at the lists of what data exists for the 45 held-back markets, not at the data. The commodities are
ready. The emerging-market bonds are not: the files pulled at the terminal in November hold copies of another series
for 18 of the 19 countries, so those yields have to be pulled again from LSEG or found in free sources. The
currencies have prices, but not the local interest rates the engine uses. Nothing has been run on these markets.

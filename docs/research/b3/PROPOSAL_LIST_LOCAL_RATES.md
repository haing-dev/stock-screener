# Proposal (draft for a referee): local 3-month and other local-rate codes of the 19 set-aside bond markets on the set-aside lists

Status: DRAFT by the builder of the seal follow-up (2026-12-28). A PROPOSAL ONLY: no list, lock, reader or job is changed
by it. Needs a referee's ruling (and, per TESTING_PROTOCOL 7.14 item 6 (b), a ruling on whether the user's word is
needed) before any list line is written. Source of the need: check M2 of docs/research/b3/CHECK_SEAL_CODE.md (section
5 and 9) and the referee's line in docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md section 2 ("for a bond market: the
same government's local-currency rates, at any tenor, including bond futures and local swap rates").

## 1. What

Hold back, on BOTH registered lists, the local short-rate and swap codes of the 19 set-aside bond markets (Korea, China,
India, Indonesia, Thailand, Malaysia, Taiwan, Philippines, Brazil, Mexico, Colombia, Chile, Peru, South Africa, Poland,
Hungary, Czech Republic, Turkey, Russia), in the forms a request file for B3's next step (local 3-month rates for 14
currencies) is likely to use:

| store | form | examples (by form, not a request) |
|---|---|---|
| LSEG Datastream | deposit / interbank `EC<code><tenor>` | `ECTRY3M`, `ECPLN3M`; codes may be ISO (`TRY`) or Datastream country forms (`KOR`, `TKL` ...) |
| LSEG Workspace | money market and fixings | `KRWCD3M=`, `JIBAR3M=`, `TIIE28=`, `KOFR=`, `MOSPRIME3M=`, `WIBOR3M=` |
| LSEG Workspace | swaps / OIS / NDS / CCS of the 19 currencies | `KRWIRS5Y=` (already recognised by the coverage script since 1.0.0) |
| Bloomberg | swaps / OIS | `PZSWO5`, `KWSWO5`, `IRSWNI5`, `CCSWNI5`, `HFSW5 Curncy`, with a pricing source (`BGN`, `CMPN`) |
| Bloomberg | money market | `WIBR3M Index`, `TRLIB3M Index`, `SHIF3M Index`, `KWCDC Curncy`, `JIBA3M Index`, `BUBOR03M Index`, `PRIB03M Index` |

Possible LSEG lines (patterns match the upper-case code without `< >` and spaces, as lsegdata does):

```
^EC(KRW|CNY|INR|IDR|THB|MYR|TWD|PHP|BRL|MXN|COP|CLP|PEN|ZAR|PLN|HUF|CZK|TRY|RUB|<Datastream country codes, to be listed from a probe>)(\d{1,2}[DWMY]|SN|ON|TN)$,...
^(KRW|BRL|MXN|ZAR)[A-Z0-9]*(CD|DI|TIIE|JIBAR|KOFR|IBOR|BOR|DEPO|FRA|OIS|IRS|SW|CCS|NDS|REPO)[A-Z0-9]*=?[A-Z]*$,...
^(KRW|...|RUB)[A-Z0-9]*(IRS|OIS|SW|NDS|CCS)[A-Z0-9]*=?[A-Z]*$,...
^(JIBAR|TIIE|KOFR|MOSPRIME|WIBOR|BUBOR|PRIBOR|SHIBOR|MIBOR|KLIBOR|TAIBOR)[0-9A-Z]*=?[A-Z]*$,...
```

The 15 currencies' own codes ending in `=` (e.g. `TRY3M=`, `PLNWIBOR3M=`) are already held back by the currency pattern.

## 2. Why

- The referee's line puts local-currency rates "at any tenor, including ... local swap rates" inside the set-aside.
  A short local rate is the same government's local-currency rate curve at its front.
- Neither list holds any such code today (lock v3 / v6). So a request file for local 3-month rates would bring the
  series in VISIBLE, and every check job (which skips only flagged rows) would print value-derived counts of
  set-aside markets, as happened with the Korea futures.
- seal_coverage 1.1.0 now recognises these forms and prints them NOT covered (fail closed), so such a file cannot be
  given out; this proposal is what would let it be given out.

## 3. Open points for the referee (not decided here)

1. Where the line falls between a LOCAL MONEY-MARKET rate (interbank, deposit, CD, fixing: proposed IN) and a POLICY
   rate (ruling section 2 kind 1, "country statistics ... policy rates": OUT, and STAGE1 support inputs). Repo rates
   and overnight rates sit between the two.
2. Bloomberg's list is exact tickers (bbgdata has no patterns): each Bloomberg local-rate ticker must be listed by
   name BEFORE its request, or bbgdata needs a pattern feature (a reader code change = new reader hash, every lock
   pin changes). LSEG takes patterns.
3. Datastream country codes for the 19 in `EC...` codes are not known without a probe (the repo holds only developed
   forms such as `ECJAP3M`, `ECUKP3M`, `ECWGM3M`); a names-only probe would have to be covered first.
4. The engine READS local 3-month rates for currency returns and carry, so B3 needs them at stage 3. Being on the list
   hides them until B3's registered run (`allow_untouched`), which is the intended use; the free OECD 3-month rates
   (IR3TIB...) are outside the locks and outside this proposal.

## 4. What it would change in the locks

- A list change changes the list's sha256, so the next build of a store under the new list gives a NEW lock (Bloomberg
  v4 and / or LSEG v7), built beside v3 / v6 the same way as the seal rebuild (gates G1-G11 with the expected changed
  rows). The stores of lock v3 / v6 hold no such code (the coverage script finds none of these forms in the 65 request
  templates that built them), so the expected changed-row set would be EMPTY and only the list hash and lock id move;
  the referee may instead rule that the new list applies only to stores built after a new pull (no rebuild of v3 / v6).
- Every job written after such an entry would pin the new lock; reproduction jobs keep their old pins.
- Not counted as a rule change (no rule, measure, pass mark, verdict or recorded number changes), as with the seal
  entry; the referee confirms.

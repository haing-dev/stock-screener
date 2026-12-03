# Biotech hedge fund leaderboard: registration (2026-12-02, before any run)

## Request
User, 2026-12-02: an extra page on the biotech screener site (haing-dev/crash-triage, owner login) ranking the top 20
US biotech investors that have consistently beaten the market on a 5-year manager-weighted return, computed like
hedgefollow.com; per investor the current top holdings by share of the portfolio with an estimated P&L; at the top an
intelligence section: stocks accumulated by these investors this quarter, especially those that have not run up yet.
Descriptive ranking, not evidence for any strategy. Handoff: BIOTECH_HF_TRACKER_HANDOFF.md (2026-12-02).

## Method (unchanged from eq_hf 1.1.0, HF_LEADERBOARD_REGISTRATION.md and its correction)
START weights: each quarter q, the filer's 20 largest CRSP-matched 13F holdings by value at the end of q-1 (first
versions of tfn.s34), price return over q (CRSP msf_v2 mthretx compounded; delisting month coalesce(mthretx, mthret)),
manager-weighted (MW) and equal-weighted (EW), chained. 5 years = Q1 2021-Q4 2025 (20 quarters), 3 years = Q1
2023-Q4 2025.

## Changes for biotech (handoff section 6)
1. Biotech holding = CRSP SIC 2833, 2834, 2835, 2836, 8731 at the quarter-end month. Biotech share of a filer at a
   quarter-end = biotech value / all CRSP-matched value. Biotech fund = MEDIAN share over the window's quarter-ends
   >= 50%. Counts at 40% / 60% printed as sensitivity only.
2. Size floor: 13F value >= $500m at 2025-12 (counts >= $1bn and $250-500m printed).
3. Region: US filers only (s34names country United States). User: "this should only be for US market".
4. Windows: 5-year table (all 21 quarter-ends 2020-12..2025-12, >= 5 CRSP holdings each); 3-year table (13
   quarter-ends 2022-12..2025-12).
5. Benchmarks: SPY, XBI, IBB price return, same quarters; permnos found in SQL (one permno, 63 months each).
6. CONSISTENT (added for this request; fixed here before any result): 5-year START MW annualised above XBI AND above
   SPY over the same quarters, AND ahead of XBI in at least 3 of the 5 calendar years 2021-2025 (each year = its four
   START quarters chained). The report prints each fund's five calendar-year returns, the counts of years ahead of
   XBI and SPY, and the flag.
7. Seed list (32 patterns, handoff 6.7) printed to check the filter; never used to add or drop a fund.
8. Validation funds: COMMODORE, BAKER BROS, RA CAPITAL, FAIRMOUNT, RTW (START MW/EW quarters Q4 2023-Q4 2025), compared
   with hedgefollow.com fund pages. Pass: median absolute difference < 1 percentage point; gaps explained case by case.
9. Removals by name after the run, with a reason column: ETF/index sponsors, mutual-fund-only advisers, banks,
   corporate/strategic holders (e.g. Novo Holdings); pure venture firms whose 13F is mostly post-IPO stakes of their
   own deals listed separately.

## What the site shows (public data only; licence)
Both GitHub repositories are public. WRDS figures are therefore NOT written to the site or to git in a readable form.
- WRDS decides the CANDIDATE SET (US biotech funds passing rules 1-4, after removals) and checks the method.
- The site computes the same START MW / EW returns from PUBLIC data in crash-triage `pipeline/funds.py`: SEC 13F
  information tables (original 13F-HR per period, options left out), CUSIP -> ticker by OpenFIGI, prices = the
  screener's stored split-adjusted closes (biotech universe, Twelve Data / Tiingo / Massive) and Twelve Data for other
  holdings. Its window rolls to the latest quarter with full prices (now Q4 2021-Q3 2026), and the consistent rule
  (6) is applied to that window with four-quarter blocks in place of calendar years. The page shows the 20 consistent
  candidates with the highest 5-year MW return (fewer if fewer pass; the rule is not relaxed).
- Check between the two: the report's validation quarters vs the public pipeline's quarters for the same funds;
  pass bar as in 8.
- Holdings, activity, estimated cost (shares added each quarter priced at that quarter-end's 13F price; splits
  re-based) and accumulation (stocks opened or added by 2+ of the 20 funds in the latest 13F quarter; "not run up" =
  latest close at most 20% above the quarter-end price) come from the same public data.

## Jobs and code
Module tools/equity/wrds/eq_bhf.py (eq_bhf 1.0.0; code hash in seal_exempt.json entry `biotech_hf_leaderboard`),
smoke test tests/eq_bhf_smoke.py. Metadata job bhf_meta_v1 (confirm siccd in msf_v2) first. Jobs eq_bhf_pull_v1
(resumable; re-run as v1b... until ALL PULLS COMPLETE) and eq_bhf_v1 (report, 3 parts). Seal: descriptive job reading
US 2021-25 13F/CRSP, logged in SEAL_LOG.md. Reports go to docs/research/equity/biotech_hf/ (statistics only).

Limits (in every output): 13F filed up to 45 days after the quarter (not investable), no shorts, cash, options or
intra-quarter trading, confidential positions appear late; descriptive only.

## Run record (2026-12-02/03)
- bhf_meta_v1: siccd confirmed in crsp.msf_v2; stksecurityinfohist has ticker/securitytype (ETF_SQL unchanged).
- eq_bhf_pull_v1: ALL PULLS COMPLETE (2,917 s); ETF check 3 x 63 months.
- eq_bhf_v1 (report, 3 parts): kept ON THE PC ONLY (WRDS results\results\eq_bhf_v1.txt) because this repository is
  public; only counts are written here. 5y universe 36 US biotech filers >= $500M (40/50/60% share: 45/36/29), 5
  consistent under rule 6 (calendar years 2021-25); 3y universe 51. Seed patterns BAKER BROS / BIOTECHNOLOGY VALUE did
  not match WRDS names (filed as BAKER BROTHERS ADVR / BVF PTNR, both in the universe); Deerfield, Rock Springs,
  Suvretta, Armistice fail the 50% share; Boxer, Great Point, Foresite below $500M; Sphera not US.
- Removals by name (rule 9): Johnson & Johnson Innovation (corporate), JTC Employer Solutions Trustee (trustee),
  Bellevue Asset Management (fund company). Venture firms listed, not ranked: NEA, ARCH, Atlas Venture, SR One, Venrock
  (VR Adviser). Candidate set = 49 filers -> crash-triage data/funds/candidates.csv (SEC CIKs; Invus CIK 1802978 and
  Braidwell 1920938 from EDGAR filing index pages).
- Validation public pipeline vs WRDS, START MW quarters 2023-12..2025-12: Fairmount median abs diff 0.03 pt (pass);
  Commodore 3.9 pt (fail): three top-20 holdings had no ticker mapping in the public pipeline (Merus N5749R100 ~15-19%,
  MindMed, Pharvaris). Fix: crash-triage funds.py CINS retry + issuer-name fallback (biotech universe, SEC ticker list);
  re-check after the next funds run.
- Re-check after the funds run of 2026-12-03 (name fallback live): median abs diff Fairmount 0.03, RTW 0.86, RA Capital
  0.92, Commodore 1.01 pt (MindMed still unmapped; 1 pt bar met by 3 of 4, Commodore at the bar). Public page: 9 of 32
  funds with a 5-year record are consistent (rolling Q4 2021-Q3 2026 window).

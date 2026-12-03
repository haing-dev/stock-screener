# Natural-resources fund leaderboard: registration (2026-12-03, before any run)

## Request
User, 2026-12-03: move the biotech fund page to its own password-protected website and add a tab, "in the same logic",
for funds that invest in natural resources: mining, commodities, rare earths (example: Helikon Investments,
hedgefollow.com/funds/Helikon+Investments). Descriptive ranking, not evidence for any strategy.

## Method: identical to the biotech leaderboard (BIOTECH_HF_LEADERBOARD_REGISTRATION.md), with these changes
1. Sector holding = CRSP SIC at the quarter-end month in: 1000-1499 (metal mining incl. gold, silver, uranium, rare
   earths; coal; crude oil and gas incl. services; non-metal minerals incl. lithium), 2870-2879 (fertilisers), 2911
   (refining), 3310-3399 (primary metals: steel, aluminium, smelting), 6221 (commodity trusts such as physical gold /
   silver trusts), 6795 (mineral royalties). Resource fund = MEDIAN sector share over the window >= 50% (40/60% printed).
2. Region: ANY country (sector specialists are often in London or Toronto; Helikon is in London). Holdings are US-listed
   by construction (13F).
3. Size floor $250m of 13F value at 2025-12 ($500m / $1bn / $100-250m counts printed).
4. Benchmarks: SPY, XME (S&P metals and mining), GDX (gold miners), price return, same quarters.
5. CONSISTENT: 5-year START MW annualised above XME AND above SPY, ahead of XME in >= 3 of the 5 calendar years 2021-25.
6. Seed list (32 patterns) printed only; validation funds HELIKON, SPROTT, KOPERNIK, PAULSON, TOCQUEVILLE.
7. Removals by name after the run (reason column): ETF sponsors and mutual-fund-only advisers (e.g. Van Eck, U.S. Global,
   Sprott Asset Management if its 13F is mostly its own funds), banks, corporate holders; pure private-equity holders
   listed separately.

## Site (public data only; both repositories are public)
WRDS decides the CANDIDATE SET only. The page computes START MW / EW returns, holdings, estimated cost (HedgeFollow
quarter-average method, crash-triage pipeline/funds.py) from SEC 13F, OpenFIGI, Twelve Data and Massive prices, rolling
5-year window, consistent rule with XME and SPY, four-quarter blocks. Report statistics stay on the PC (WRDS results).

## Jobs
Module tools/equity/wrds/eq_rhf.py (eq_rhf 1.0.0; seal entry `resources_hf_leaderboard`), smoke test
tests/eq_rhf_smoke.py; jobs eq_rhf_pull_v1 (resumable) then eq_rhf_v1 (3 parts). siccd confirmed by bhf_meta_v1.
Limits as for biotech: 13F up to 45 days late, long US-listed positions only, no shorts, cash or options.

## Run record
- 2026-12-03: eq_rhf_pull_v1 complete (one retry; WRDS interactive nodes busy -> batch), eq_rhf_v1 ran (report on the PC
  only). Candidate set = 5y table (17) + 3y table (26) = 26 filers; removed by rule 7: Merk Investments (ETF sponsor),
  Petroleum & Resources (single closed-end fund), Folketrygdfondet (state fund), Hartree Partners (commodity merchant).
  Sprott Inc. kept: own securities are about a quarter of its 13F, not most of it. Not in the set (fail the share or
  history rule): Paulson, Tocqueville, Kayne Anderson, Tortoise, Orion, Electrum. 22 filers -> crash-triage
  data/funds_resources/candidates.csv (SEC CIKs from EDGAR); the page applies the rolling 5-year rule on public data.

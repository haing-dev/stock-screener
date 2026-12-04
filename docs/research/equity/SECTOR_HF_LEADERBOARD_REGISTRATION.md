# Sector fund leaderboards (Fund Tracker tabs): registration

Registered 2026-12-04 at the user's request ("why only 5 funds for energy/mining; add oil and gas exploration, services
and energy infrastructure; add tabs for banks / financial services / fintech, tech incl. AI, and special situations").
Descriptive: the tabs show records; nothing is tested or adopted. Same method as the biotech and resources leaderboards
(BIOTECH_HF_LEADERBOARD_REGISTRATION.md, RESOURCES_HF_LEADERBOARD_REGISTRATION.md).

## Why the resources tab showed so few funds (finding behind this registration)
The rule shows a fund only when its 5-year return beats its sector ETF and SPY, and it beat the ETF in 3 of 5 years.
With one ETF for all resources (XME, +25%/yr 2021-25, +83% in 2025) almost no energy fund passes: energy funds are
judged against metal miners. Change: energy gets its own tab judged against the energy ETF (XLE).

## Tabs and sectors (CRSP header SIC; module tools/equity/wrds/eq_shf.py, constant SECTORS)
1. Energy (XLE): uranium 1094, coal 1220-1241, oil and gas exploration and production and oilfield services 1300-1389,
   biofuels 2860-2869, refining and petroleum products 2900-2999, oilfield machinery 3533, pipelines 4610-4619,
   power and gas utilities incl. nuclear 4910-4939, cogeneration 4991, petroleum trading 5171-5172, oil royalties 6792.
2. Mining and materials (XME; replaces the 'resources' sector of eq_rhf 1.1.0): farming/forestry 0100-0999, metal
   mining incl. uranium 1000-1099, non-metal minerals 1400-1499, wood 2400-2499, pulp and paper 2610-2631, chemicals
   2800-2829, fertilisers 2870-2879, cement 3241, primary metals 3300-3399, mining machinery 3532, metals and farm
   trading 5050-5052 / 5150-5159, commodity trusts 6221, mineral royalties 6795.
3. Financials and fintech (XLF): 6000-6411 without 6370-6399, 6700-6799 without royalties (6792, 6795), REITs (6798)
   and closed-end funds (6720-6726); plus fintech names coded elsewhere (ticker list FIN_TICKERS: payments, processors,
   online lenders and brokers, exchanges' data businesses).
4. Tech incl. AI (XLK): computers 3570-3579, electronics and semiconductors 3600-3699 without household appliances,
   lighting and audio (3630-3652), instruments 3820-3829, communications services 4899, software and IT services
   7370-7379; plus names coded elsewhere (ticker list TECH_TICKERS: chip equipment, internet platforms, data centres,
   AI power and cooling).
5. Special situations (IWM): not a sector, so no SIC screen. Candidates = a named list of 13F filers known for
   activism, distressed and post-reorganisation equity, merger arbitrage, spin-offs, recapitalisations and capital
   structure trades (crash-triage data/funds_special/candidates.csv, with a 'style' column). Benchmark IWM (small and
   mid caps, where most special situations sit) plus SPY.

A filer joins a sector tab when its median share of 13F value in that sector is at least 50% over 2020-12..2025-12 (5y
table) or 2022-12..2025-12 (3y table), 13F value at least $250m (any country). A filer can appear in more than one tab
only if it passes both shares (not possible above 50% each). Removals by name as in the resources registration rule 7
(ETF sponsors, single funds, state funds, banks' own books, corporate and private-equity holders, commodity merchants).

## Site rule (public data only; crash-triage pipeline/funds.py, one book per tab)
Unchanged: START MW returns of the 13F top 20 (weights at the previous quarter end), rolling 5-year window, shown when
the 5y return beats the tab's ETF and SPY and the ETF in 3 of 5 four-quarter blocks; 3y returns shown too.
WRDS decides the candidate set only; WRDS reports stay on the PC (the repositories are public).

## Jobs
eq_shf 1.0.0 (seal entry sector_hf_leaderboard): eq_shf_pull_v1 (one pull, four sector shares per filer-quarter;
re-run as v1b until ALL PULLS COMPLETE), eq_shf_v1 (9 parts: overview, then 5y and 3y tables per sector).
Smoke test tests/eq_shf_smoke.py.

## Run record

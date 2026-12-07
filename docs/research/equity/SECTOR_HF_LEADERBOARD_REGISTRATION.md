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

## Addendum 1.1 (2026-12-07, user request): Generalists tab
"A ranking for generalist investors: any US-equity fund except the specialists covered so far." eq_shf 1.1.0 adds report
part 10 on the SAME pulled data (no new pull): filers below 50% (median share 2020-12..2025-12) in each of energy,
materials, financials and tech, and in biotech (eq_bhf 1.0.0 quarter data sets; if they are gone the report says so and
biotech specialists are removed by name), 13F value >= $1bn at 2025-12, 10-300 holdings, top 20 >= 40% of 13F value
(keeps out broad index-like and wealth-manager books), all 21 quarter-ends present. Listed: those beating SPY over 5y,
ranked on the 5y START return; consistent = beat SPY over 5y and in >= 3 of 5 calendar years. Benchmark SPY only (no
sector ETF). Removals by name as in rule 7 above (wealth managers, banks, pensions, charities, corporates, private
equity, ETF sponsors, trading firms, index/quant books). Job eq_shf_v2. Site tab "Generalists" (crash-triage book
'generalist', benchmark SPY). Decided with sight of the sector tables (descriptive page).

## Run record
- 2026-12-04: eq_shf_pull_v1 complete (WRDS connection reset twice while waiting for a batch node; the resumable pull
  kept every data set; v1b found ALL PULLS COMPLETE), eq_shf_v1 ran (report on the PC only). Universe at 50%: energy 29
  (5y) / 36 (3y), materials 4 / 5, financials 60 / 77, tech 172 / 235; consistent vs own ETF and SPY: energy 8,
  materials 0, financials 13, tech 16. Candidate lists written to crash-triage:
  * Energy (27): union of the 5y and 3y tables minus Petroleum & Resources (single fund), ALPS (ETF sponsor),
    Blackstone, Brookfield (private equity / corporate), Folketrygdfondet (state), Hartree (merchant); Harvest (inside
    Blackstone's 13F), RARE (inside ClearBridge's), Redding K G (no SEC filer) not mappable; Sprott = Sprott Inc.
  * Mining & materials (14): the materials screen finds only 4-5 filers (mining funds also hold energy, so few clear
    50% on mining alone) -> the eq_rhf 1.1.0 resources list minus the energy specialists that now have their own tab.
  * Financials (27): specialists and concentrated holders; removed by name wealth managers whose clients mainly hold
    Berkshire Hathaway (insurance SIC), banks' and insurers' own books (Santander, SMFG, Credit Suisse Hedging-Griffo,
    Loews, Fidelity National Financial), corporates and family offices (Graham Holdings, Amazon, Hikari Tsushin,
    Hillman, Biglari, George Kaiser), private equity and venture (TCV, General Atlantic, Fortress), SPAC arbitrage
    funds (Shaolin, Radcliffe, Periscope, HGC, Tenor, Linden, Heights, Meteora, Wealthspring), state funds (Temasek),
    ETF sponsors (Krane). Davis Capital Partners: SEC filer ends 2022 (skipped).
  * Tech (68): 5y table rows with 5y return >= 10%/yr plus well-known tech funds below that (Coatue, Tiger Global,
    Lone Pine, Sands, Altimeter, Dragoneer, Light Street, Steadview, Cadian, Polen); removed by name wealth managers,
    banks' asset arms (BNP Paribas AM, DnB, J.P. Morgan Suisse, Nomura), pension funds and charities (Alecta, Schwab
    Charitable, Harvard, Wellcome), ETF sponsors (ProFunds), trading firms (Belvedere), individuals; not found as SEC
    filers: Alkeon, Twin Oaks, Noked, Mondrian, Greenbriar, Trivest, Night Owl, Cypress, Quilter, Avalon, Milestone,
    Altshuler Shaham, Abacus.
  The site applies its own rolling 5-year rule on public data.
- 2026-12-07: eq_shf_v2 ran (generalists, report part 10, eq_shf 1.1.0; report on the PC only). 3,722 filers with a
  5-year record; 802 at >= $1bn with 10-300 holdings and top 20 >= 40%; 149 sector specialists out; 653 generalists;
  151 beat SPY over 5 years, 124 also ahead of SPY in >= 3 of 5 years. User rule: show the top 25, no quant funds, no
  ETF funds. Generalists candidate list written to crash-triage (41, the consistent rows only):
  * Kept: hedge funds and concentrated stock pickers (incl. Sanders, Harris/Oakmark, Eagle Capital, Independent
    Franchise, Lyrical, Donald Smith, Greenhaven as concentrated long-only pickers).
  * Removed by name: quant / systematic (Systematic Alpha), ETF and fund sponsors (Motley Fool Asset Mgmt, Parnassus,
    Saturna), closed-end funds (General American Investors, Central Securities, Adams Funds), wealth managers and trust
    companies (Greenwich Wealth, Adell Harriman & Carpenter, Kinneret, Philadelphia Trust, ZWJ, Woodstock, Private
    Advisory Group, Moody Lynn & Lieberson, Edgemoor, KLCM, Navis, Heritage, Cornerstone x2, Community Trust, Maple
    Capital, Arnhold, United Asset Strategies, Marco, Franklin Street, Weatherly, KMG, Howard, Narwhal, Alpha Cubed,
    Quilter Cheviot, Golub Group, Southeast Asset, NS Partners, Connors, Timucuan, Trust Asset Mgmt, Smith Salley,
    Private Capital Mgmt, R. M. Davis, Beck Mack & Oliver, Levin, Asset Mgmt Investors, Bollard, Waycross, Blackhill
    (unclear, likely private wealth)), diversified institutional managers (Hood River, Aristotle Atlantic, Atalanta
    Sosnoff, Montrusco Bolton, Lee Munder, Kempen, Ninety One, Capital International x2, Eagle Global), banks
    (Scotia Fondos), insurers (Achmea, Fairfax, Menora, Taiyo Life, Zurich, Nippon Life, Factory Mutual), pensions
    (AMF, AustralianSuper), holding companies (Exor), private equity / venture (Apollo, KKR, Greenoaks), funds on other
    tabs (Kopernik and L1 on Mining & materials; Glendon, Sessa, Elliott, Appaloosa, ValueAct, Glenview, Abrams Capital
    on Special situations), energy specialist (Electron). Duquesne kept (generalist; Biotech tab shows only its biotech part).
  * Changed 13F filer: Greenlight (Greenlight Capital Inc to 2023 -> DME Capital Management from 2024) and Contrarius
    (Contrarius Investment Management to 2024-09 -> Contrarius Group Holdings from 2024-12): crash-triage funds.py now
    reads a prev_cik column and takes earlier quarters from the previous filer.

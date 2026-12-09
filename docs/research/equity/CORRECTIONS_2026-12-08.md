# Corrections to the investor-screen test (2026-12-08)

User request 2026-12-08: "correct all the fallacies and weakness before proceeding with other investors materials".
Written before the A16 run (job `eq_score_v3`); results are added in section 5 after the run.

Scope: the two paper screens (T003 Kantesaria v2, T004 Nygren/Fitch v1), the way their history was read in the
five-year replay (A15), and the workflow that produced them (plan v0.5). Each weakness has one of three fates:
**re-read** (fixed now on the stored runs, A16), **rule** (cannot be undone for the two screens; binding for every
later investor), **live** (only a forward record can settle it).

## 1. Weaknesses in how the result was read

| # | Weakness | Why it misleads | Correction | Fate |
|---|---|---|---|---|
| R1 | Best window shown alone (2021-2025) | Any strategy has a best five years; the full run added 2.9% a year (T003) and 0.6% (T004) | The whole 2010-2025 record is the headline. All 133 rolling five-year windows are reported with the place of 2021-2025 among them | re-read |
| R2 | The window used to judge the screens is the window used to choose the investors | Roster rule v3 (A12 b) admitted investors who beat the S&P 500 in 2021-2025. Their style did well in those years by construction | 2010-2020 and 2021-2025 are reported apart. Only 2010-2020 is free of the selection | re-read |
| R3 | Style read as skill | A margin over the market can be a plain tilt (profitable, steady, cheap) that an index fund sells for a few basis points | Return left after six Fama-French factors is reported; the site compares against sector peers and the plain quant portfolio first, the market second | re-read |
| R4 | Survivors only | Nine investors were read; two reached a return test. Showing the two overstates the method | Every p-value is shown beside the bar for nine tries (0.025 / 9 = 0.0028). None clears it (best: T003 portfolio 0.0136, T004 winners 0.020) | re-read |
| R5 | Noise read as a result | "4% a year ahead of the market" had a standard error of 3.4-4.9% | Every margin is shown with its uncertainty and the words "cannot tell" when the interval includes zero | re-read |
| R6 | Luck check inside the chosen window | "Ahead of 100% of random portfolios" was computed on 2021-2025 only | Kept, but read beside R1 and R2; the whole-period random-portfolio test (C1 test 4) is the reference | re-read |

## 2. Weaknesses in how the screens were made

| # | Weakness | Why it misleads | Correction | Fate |
|---|---|---|---|---|
| M1 | Hindsight in the rules | Both recipes were written in 2026-11 from words spoken in 2021-2025. Every month of history is a backcast | Both recipes are **frozen today** (hashes below). History is labelled backcast everywhere. The verdict comes from the live record, first formation 2026-12-31 | live |
| M2 | Revision fitted to his purchases | Kantesaria v2 was revised after seeing which of his 2010-2025 purchases v1 missed; the same purchases then "confirmed" v2 | The label "revised, not independent" stays on T003. Future revisions use rule P4 | rule |
| M3 | A screen is not the investor | Recipes cover 25-60% of each investor's buy rules; all four held-out tests failed; the uncomputable parts are the ones they call decisive | Screens are named by what they do ("from his stated rules"), never as his portfolio. Rule P5 makes the held-out test a gate | rule |
| M4 | Restated accounts | History used Compustat as restated with a reporting lag: a small look-ahead | The live engine reads filings as filed (SEC). History keeps the stated limit; any new history run uses first-reported figures (rule P6) | rule + live |
| M5 | Concentrated form | The 10-stock form earned most but fell 38%; for T004 ranked picks were no better than random picks from the list | The list is the product. The concentrated form is shown as higher risk, not as the result | re-read |
| M6 | v1 never tested | The unrevised Kantesaria recipe was never run on returns | Not run now: with v2's result known it would be a second look at the same history. Stated as a limit | none |
| M7 | Stop rule fired, work continues | The registered kill rule (2 of 3 pilot investors must pass recall) fired: "no more recipes" | Continuing with other investors is the user's decision of 2026-12-08, logged here as a rule change. Later screens form a new batch under section 3, and every investor read so far counts against it (R4) | rule |

## 3. Protocol for every later investor (binding from 2026-12-08)

- **P1 Count every try.** Each investor read counts, whether or not a screen comes out. The bar for any history test
  is 0.025 divided by the number read to date (nine today).
- **P2 History can only reject.** Investors are chosen on records that overlap the test years, so a pass on history
  earns nothing above "paper screen". A fail shelves the screen. Promotion comes from the live record only.
- **P3 Time split when writing.** A recipe is written only from documents dated on or before a cut date T, by agents
  that are given nothing later. Months after T are the only ones called out-of-sample; earlier months are backcast.
  Documents after T are the held-out set. No material before 2021: backcast and live record only.
- **P4 Split-sample revision.** Recall feedback for a revision comes from purchases in odd years only; the revised
  recipe is judged on even years. One revision, as before.
- **P5 Held-out test is a gate.** A failed held-out test stops the recipe (analyst-led work only). In the pilot it
  was a label.
- **P6 Figures as first reported.** History runs use first-reported accounts (LSEG first-reported, or SEC as filed);
  restated figures only with the limit printed on the result.
- **P7 Report format.** Whole record, every rolling five-year window, the years before and inside the selection
  window, return after factors, uncertainty beside every margin. No single-window headline.
- **P8 Freeze and ledger.** A recipe accepted for paper trading is frozen (hash, date) and its picks are recorded
  at every review from that day. The site shows the live record apart from the backcast.

## 4. Freeze (M1)

| Screen | Recipe file | SHA-256 | Frozen |
|---|---|---|---|
| T003 Kantesaria v2 | `pilot/recipe/RECIPE_v2.md` | `e6c4256da087640d4e766a4541292fe0434e93d938b1ca0d185e4da0f19fda23` | 2026-12-08 |
| T004 Nygren/Fitch v1 | `pilot/batch2/NYG/recipe/RECIPE_v1.md` | `d151db119048d8a66ec5b6713cb7e3216c93e5a5ffb9aeab2184ddfc6ff30d4a` | 2026-12-08 |

Live record: quarterly formations at the quarter-end close, first on 2026-12-31; picks before that date are shown as
a preview and are not part of the record. Checkpoint for a first reading: 12 quarterly formations (three years).
T003 runs on public filings and prices (engine `screens/`); T004 needs analysts' estimates and starts when that feed
is connected (its record starts at its first live formation, not before).

## 5. Results of the re-reading (A16)

Job `eq_score_v3` ran 2026-12-08 20:01 PC time (eq_score 1.2.0; report `scorecard_v1/eq_score_v3_report.txt`; the
numbers for the site are in `screens/data/history.json`). The broad form is the stored registered run, unchanged.

| 2010-2025, all passers held equally | Kantesaria screen | Nygren/Fitch screen | Market |
|---|---|---|---|
| Return a year | 15.2% | 13.1% | 14.1% |
| 100 became | 964 | 718 | 821 |
| Worst fall | -23.0% | -40.1% | -24.8% |
| Similar stocks (same sectors), a year | 12.7% | 12.4% | |
| Plain quant portfolio, a year | 13.3% | 13.3% | |
| Calendar years ahead of the market | 10 of 16 | 8 of 16 | |
| Five-year windows ahead of the market (133 windows) | 56%, median gap +0.2% a year | 36%, median gap -1.1% a year | |
| Place of 2021-2025 among the 133 windows, against the market | 37th | 8th | |
| Place of 2021-2025, against similar stocks | 14th | 1st (the best of all) | |
| 2010-2020 against the market, a year | +0.5% (s.e. 1.4%) | -1.7% (s.e. 2.6%) | |
| 2010-2020 against similar stocks, a year | -0.6% (s.e. 1.1%) | -1.6% (s.e. 1.6%) | |
| 2021-2025 against the market, a year | +4.0% (s.e. 3.4%) | +3.7% (s.e. 4.9%) | |
| 2021-2025 against similar stocks, a year | +8.0% (s.e. 2.1%) | +6.6% (s.e. 3.2%) | |
| Left after six style factors, whole period, a year | +1.0% (t 0.6) | +0.1% (t 0.0) | |
| Left after six style factors, 2010-2020 | -0.1% (t -0.1) | -0.1% (t -0.1) | |
| Main style tilt | profitable companies (0.30), smaller size (0.51) | cheap companies (0.57) | |

Concentrated forms: Kantesaria 10 stocks 15.9% a year, worst fall -34.9%, ahead of the market in 40% of five-year
windows, -1.8% a year after factors in 2010-2020; Nygren/Fitch 50 stocks 13.0% a year, worst fall -39.5%.

Reading, by weakness:
- **R1 best window.** The five years shown in A15 were among the best five the screens ever had: 37th and 8th of
  133 against the market, 14th and 1st against similar stocks. Over the whole record the Kantesaria screen is about
  one point a year ahead of the market and the Nygren/Fitch screen one point behind, with far deeper falls.
- **R2 selection window.** Before the years the investors were chosen on, neither screen beat the market or
  similar stocks (all four differences inside one standard error of zero, three of them negative). The whole
  advantage sits in 2021-2025.
- **R3 style.** After the six factors nothing is left that can be told from zero (t 0.6 and 0.0). The Kantesaria
  screen is a profitable-company list held at equal weight; the Nygren/Fitch screen is a cheap-company list.
- **R4 survivors.** Bar for nine tries 0.0028. T003: portfolio test 0.0136, winners 0.097. T004: winners 0.020,
  portfolio 0.372. None clears it.
- **R5 noise.** Only one margin in the table is more than two standard errors from zero outside 2021-2025: none.

What the history supports: the Kantesaria screen is a sensible quality list that kept up with the market with a
similar worst fall; the Nygren/Fitch screen lagged. What it does not support: an edge for either. Both stay paper
screens; the live record from 2026-12-31 decides.

Plain-terms summary: read properly, the history shows no proven advantage. The strong five years were the best
stretch, they were the years the investors were picked on, and what is left after ordinary style effects is too
small to tell from luck. The screens are frozen and will be judged on what they pick from here.

# Verified criteria: what the investors say against what they bought, and the screens built from it (result, 2026-12-22)

Registered before any reading: `V04_REGISTRATION.md` A20, `VERIFIED_CRITERIA_SPEC_v1.md`, trial T006. This repository is
public: this note holds pooled counts and the screens' criteria in plain words. The per-investor tables (statements with
quotes, purchase figures, industry tables) are private (project doc `claude/equity_verified_criteria_2026-12-22.md`
and the user's drive).

## 1. What was done

1. **Said.** Reader agents that knew nothing about purchases read 121 documents of nine roster investors (interviews,
   letters, talks; the user's collection of December 2026) and wrote down 1,476 dated statements, each with an exact
   quote that a script found in the document. 371 statements name a property one of the purchase study's 37 measures
   captures, with the side asked for (high or low) and the kind of mapping (he names the figure / a property with one
   standard figure / our interpretation). A second, stronger reader, equally blind, checked every one of the 371:
   keep 274, change 80, drop 17; after the fixed rule 346 mapped statements remain. For the ten investors read
   earlier, the existing rule table (`purchases/said_profile_v1.csv`) was used as it stands, for three of them beside
   the new reading.
2. **Done.** The registered purchase study (`eq_rev_v1`): where each investor's purchases of 2010-2025 sat inside
   their sector at the quarter-end before the purchase, against stocks of the same sector and size, in all years and
   from 2018 on. One more descriptive step (`eq_ind_v1`): shares of the purchases by industry, quartiles of the
   purchases' figures.
3. **Verdict per criterion**, by the rule fixed beforehand: verified (he says it and the purchases show it), against,
   not shown, not measured, said both ways.
4. **Screens** for investors with at least three verified criteria that have a clear mapping and can be computed
   from public data.

## 2. Counts

| | |
|---|---|
| Investors with at least one measurable criterion | 13 (6 of the 9 read now; 7 from the earlier tables only; 3 of the 6 are in both sources) |
| Criteria (investor x measure) | 104 |
| Verified | 52 (13 said by 2016 and shown from 2018 on; 39 says and does) |
| Against (the purchases go the other way) | 17 |
| Not shown either way | 17 |
| Not measured (fewer than 20 purchases with the figure) | 14 |
| Said both ways, or mixed evidence | 4 |
| Verified, clear mapping, computable from public data | 36 |
| Stated sector field confirmed (at least 80% of the purchases inside) | 2 |
| Stated sector exclusions confirmed (at most 5% inside) | 0 |

Three investors' documents hold almost no measurable rule (mostly examples, or no stock-picking criteria at all).
What investors say about the type of business (dominance, pricing power, management, the point in a cycle) has no
figure in the study and is not judged here.

## 3. The screens

Rule for all (spec section 7): the companies of the site's public data with a share price of $5 or more and $2m or
more traded a day (the 3,000 largest at most; about 1,750 today, few banks and insurers); every figure is ranked
inside the company's sector (eleven sectors from SIC codes); a company must sit on the investor's side of the sector
middle on every criterion; a missing figure fails; the list is ordered by how far on his side it sits; the paper
portfolio is the first 20 at equal weight, formed again each quarter-end; first list 2026-12-31.

| Screen | Criteria (side asked for; A = said by 2016 and shown from 2018, B = says and does) | Sector rule |
|---|---|---|
| Nygren and Fitch | operating earnings against the whole company's value high (B), free cash flow against market value high (B), return on capital high (A), free cash flow against sales high (B), share count against three years ago low (A), price against its 12-month high low (A), size high (A) | none |
| Robotti | free cash flow against market value high (B), profit against market value high (A), book value against market value high (A), return on capital high (B), price against its 12-month high low (B) | none |
| Zlatev | free cash flow against sales high (B), change in operating margin high (B), net debt against cash earnings low (B), share count low (B), size high (B) | semiconductors and technology hardware (stated field, confirmed) |
| Kantesaria | loss years low (B), margin swings low (B), sales growth high (B), growth of earnings per share high (B), change in operating margin high (B), share count low (B), capital spending against sales low (B), size high (B) | none (his stated exclusions could not be confirmed from the tables) |
| Pilecki (defined, not switched on) | profit against market value high (B), share count low (A), price against its 12-month high low (A) | financial companies (stated field, confirmed); the public data holds few banks |

Frozen by hash in `screens/data/verified.json`. Engine `screens/ver.py`; tests `tests/screens_smoke.py` section 4b.
The earlier Kantesaria screen (his stated rules, frozen 2026-12-08) is unchanged and stays beside the new one.

Rehearsal on the real data before switching on (`screens_dry.yml`, counts only, no return printed or read): 1,756
companies in the stock set; companies meeting every rule: Nygren and Fitch 38, Robotti 83, Kantesaria 17, Zlatev 7
(of 164 in his field); at the eight past quarter-ends the paper portfolios would have held 20, 20, 14 to 20 and 7 to
9 names. Figures that cannot be measured fail the rule: growth of earnings per share is missing for about 45% of
companies (a loss five years ago), ten-year figures for about 30%, return on capital for about 25%. An independent
code check came before switching on (`CHECK_VER_CODE_2026-12-22.md`: approved with corrections, applied).

## 4. What this is and is not

- No return was computed in this step. The screens are paper screens with **no edge shown**. The purchase study found
  that stocks which merely resemble an investor's purchases on such figures did not beat similar stocks (-1.3 to
  +2.5 points over 12 months, none clear of chance), while the purchases themselves did (+6.5 points).
- The investors were chosen on 2011-2025 returns and the purchases come from the same years: "verified" means that
  words and purchases agree, not that the rule predicts returns.
- A screen keeps the side of the sector middle, not the investor's own number.
- Counting (P1): the four screens switched on add four tries to the 22 counted after the purchase study (26).
- Limits of the reading (v1) are listed in the spec; a fuller reading is a new version.

## 5. In plain terms

We wrote down what each investor says he looks for and checked every checkable point against the stocks he really
bought. About half of the points hold up, mostly the plain ones: a low price, cash generation, a good return on
capital, a falling share count, a stock that is out of favour. Four investors have enough confirmed points for a
screen; those screens now run on the private site and start their record with the list of 31 December 2026. They
show which companies look like what an investor both describes and buys. They have not been shown to pick winners.

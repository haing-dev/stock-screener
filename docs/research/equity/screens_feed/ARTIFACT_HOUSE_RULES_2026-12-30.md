# The artifact's page, built to the user's dashboard house rules (2026-12-30)

The user gave her dashboard house rules on 2026-12-30 ("use this md as guide for dashboard design"). The rules file is
private: project doc `claude/dashboard_house_rules_2026-12-30.md` (written for a P&L dashboard; its section 10 says to
add each new rule after a round of her feedback and save it again). This note says how each rule is applied to the
private artifact "Investor screens" (`screens/artifact/`). No figure of the feed changed; the site (`screens/web`) is
untouched and no longer shares code with the artifact.

| House rule | On this page |
|---|---|
| One tab, one role | Overview, Picks, Criteria, Track Record, Filings, Held By. The screen is picked from a list, not a tab a screen. |
| Total first, parts behind a chevron, biggest first | Every table opens with a total row. Screens by passers; held companies in three groups (held at 1% or more, under 1% only, by none), each company opening into its holders; new positions by quarter; the latest quarter's changes by kind; a rule opens into its reason; a company opens into its rules. First level open, deeper levels folded. |
| Fold buttons in the table's own top strip | `Hide Years` / `Show Years` on the back-test table, right above the year columns; folded, no stub column. Rows fold by chevron only. |
| A control in a table is sized like the table | Strip buttons and input boxes take the header labels' type size and one height. |
| One scale a table | Market and book values in USD billions. |
| Negatives in parentheses; thousands separators | All figures, the engine's cell text included (`cellText`). No plus signs. |
| Colour a difference by its meaning | Yearly gaps green or red; pass green, fail red; plain returns uncoloured. |
| One look for every input box | The screen list, the Show and Order lists and the Find box: pale yellow, blue text, one size, centred. |
| Not confirmed or not available yet: red with a mark | Tables from code that has not passed its independent check carry the red mark `Not Confirmed` (build option). A screen that does not run, an investor whose filing was not read and a held-back return (desk rule 24.6) are dashes with a red mark. |
| No text under labels, tables or sections; a unit only | No paragraph, list or heading on any tab. Units in brackets, small, italic. One source line beside the screen list and one at the foot. |
| What had been text | Facts (dates, counts) are a `Basis` table at the end of a tab. Limits and method are a `Notes` table at the end, folded. |
| Missing is a dash | `–` everywhere; a cell that does not apply to its row is blank. |
| Title Case; words in full | Labels, headings, buttons, tabs, list entries (`tc`). Cell values and notes keep the feed's words. |
| The page fills the window; light and dark | Fluid width, type scales with the window, each table scrolls inside its frame. |
| Source in four parts | page (`index.html`, `style.css`), data (the feed payload, private), engine (`engine.js`, pure functions), app (`app.js`). The build still writes separate files, not one `index.html` (the payload is about 11 MB). |
| Build and verify | `node screens/artifact/check.js` (invented payload) and `node screens/artifact/check.js OUT_DIR` (a build): formats; the engine against the feed's own lines (passers, purchases counted, weights in the holders block against the filings block); every tab on a stand-in page with one check a house rule. Then a look in the viewer. |

Figures the page derives and the feed does not give: the counts by group, the distinct passers over all screens, and
the replay's whole period (the quarters compounded). The check recomputes each by a second route.

Not built, on purpose: no new figure, no new view. The paper lists B and O and the holdings table wait for
correction round 1 of the feed.

## Round 3 (2026-12-30, her seven points; registration A23 item 5)

| Her request | How it is built |
|---|---|
| Picks with all the picks, up to two criteria missed | One table: `All Picks`, then `Pass All N Rules`, `Miss One Rule`, `Miss Two Rules` behind chevrons; the rules a company misses are named in `Rules Missed`. A search still reaches every company (two more groups appear then). The `Show` list is gone. |
| Criteria like now, but collapsible | The rule columns are one group; `Hide Criteria` sits in the top strip right above them; folded, no stub column stays and `Show Criteria` moves beside the table's name. |
| A second collapsible part: a matrix of held by top funds | One column a fund that holds at least one listed company; `Hide Top Funds` in the strip above them. A cell = the share of that fund's filed book; the total and group rows add the weights up. |
| Rank the columns by conviction | The fund with the largest share of its book in any one listed company comes first, whatever its place among the funds; ties by the sum. |
| The add of the quarter beside the weight | Not in the feed yet (A23 item 4): a red mark in the strip says so. |
| Remove the column Match (to his criteria) | Column, order entry and label removed; the quality score of the first screen stays. |
| Track Record simple, all screens, annual returns of three years in replay | One table, one line a screen, one column a year; a year that is not over says the day it runs to; the year the price history does not reach is a dash with a red mark in its heading. No back-test, chart or gap tables. |
| No Filings, Held By or Overview tab | Removed with their code; old links land on Picks. |

The company column stays in view while the column groups scroll; the fold buttons stay at the left edge of their
group. Figures the page derives now: the counts by group, each fund's weights added up over a group, each replay
year (its quarters compounded). The check recomputes each by a second route.

## Round 4 (2026-12-30, her three points on the matrix; registration A23 item 9)

| Her request | How it is built |
|---|---|
| Rank the stocks by which top-performing fund holds them; the matrix crowded at the top rows | The funds stand in order of their own performance, the best first. `Top Funds` is the first entry of the `Order` list: in each group the first fund's companies come first, its largest position on top, then the next fund's; a company no fund holds follows. `List Rank` and `Market Value` stay in the list. |
| No % on `All Picks` or `Pass All N Rules` | Total and group rows are blank under the fund columns (a share of one book does not add up over companies). Round 3's sums are gone from the engine too. |
| Top 25 funds by four-year performance, manager weighted | Registered (A23 item 9) and due from a WRDS job. Until then the 18 funds on file stand in the order of their own 2022 to 2025 return, with a red mark `Top 25 Funds: Not Available Yet`. A fund's heading tells its rank and return on hover. |

The ranking is a private file given to the build (`build.py --funds FILE`); it is not in the repository.

## Round 5 (2026-12-30, the Summary tab; registration A23 item 10)

| Her request | How it is built |
|---|---|
| A summary tab of the stocks in all the screens, by the high-conviction top investors holding them, and recently buying more | `Summary` is the first tab and the page's opening view. One table `Stocks in the Screens`: `All Stocks`, then one row a company that passes at least one screen, ranked by `High-Conviction Funds` (2% of a book or more), then `Funds Adding` (latest quarter), then the largest share. The funds matrix of Picks stands beside it and folds the same way. A row opens into the company's standing in every screen. |
| Remove quant funds, private equity and systematic macro funds from the ranking | An investor the private ranking file names under `out` has no column and is not counted. Today that is the one quantitative fund on file; the rule for the top 25 is A23 item 10 (i). |

`Funds Adding` and the brackets `20% (+5% Q3/26)` are built and tested on invented data; they fill when the feed
carries the fifth figure of a holding. A share of 2% or more is bold on both tabs (one meaning, one look).

## Round 6 (2026-12-30, tags and short names on the Summary)

| Her request | How it is built |
|---|---|
| Instead of `Screens Passed (of 8)`, the screen's name as a tag | Column `Screens`: one tag for each screen the stock passes. The count is gone. |
| Short names for the screens | One word each, in `engine.js` (`SHORT`): Compounders, Nygren, Robotti, Zlatev, Kantesaria, Hohn, Bloomstran, Greenblatt (and for the two not running yet: Pilecki, Discounted). Used in the tags, the screen list, the track record's lines and a stock's opened rows. The line beside the screen list keeps the investor's full name. A screen without a short name keeps its label. |
| Tags to filter by screen on the Summary | A row of tags in the table's top strip: `All`, then one a running screen, in the input colours, the chosen one filled. Choosing one shows that screen's stocks alone (`Hohn: 237 of 370`); the order and the fund columns do not move. |

## Round 7 (2026-12-31, the screens' names; the top 25 funds and the additions arrive)

| Her request | How it is built |
|---|---|
| "not investor name for the rule, but something sensible like \"compounders\" that everyone can understand, but short and snappy" | `SHORT` in `engine.js` now names what each screen looks for: Compounders, Cash Cows, Small Value, Quality Tech, Quality Growth, Moats, Deep Value, Good and Cheap (not running yet: Big Discounts, Cheap Financials). The investor stays in the tag's tooltip and in the line beside the screen list. |
| "please run the top 25 fund + added in quarter screen now" | The Top Funds group now holds the 25 funds of `screens/data/top_filers.json` in rank order (A23 items 9 and 10 i) and each fund cell carries what the fund added in the latest quarter, `20.0% (+5.0% Q3/26)`, from the feed's fifth figure (A23 item 4). The two red marks are gone. No page code changed: the build's private ranking file and the payload did. |

New rule for the house rules (section 5): a short name says what the thing is, not whose it is.


# Verified criteria: what the investors say, checked against what they bought, and the screens built from it (spec v1)

2026-12-22. Registration: `V04_REGISTRATION.md` addendum A20; trial T006. Written and pushed BEFORE any document of
this step was read by a reader, before any said-profile of this step existed and before any list of companies was
computed. The author had seen the purchase study's tables (A19 item 12) when writing this, so every rule below is a
fixed convention; none was tried on the tables first.

User request (2026-12-22): "compare what they said on each of their transcripts about their philosophy and type of
business they like, and use that, to go through their records, and reconcile that with what they said, then create
a screener for futures stocks that matches those verified criteria".

## 1. Status under the earlier rules

- This overrides the registered stop rule once more (A13 item 26, M7 of `CORRECTIONS_2026-12-08.md`) on the user's
  word. The held-out document gate (P5) is replaced, for the screens of this step only, by the check against the
  purchase record (section 6): a criterion enters a screen only if the investor says it AND his purchases show it.
- Unchanged: P1 (every try counts), P2 (history can only reject; nothing here promotes a screen), P6 (live figures
  as filed), P8 (freeze and ledger). P3 is kept as a date tag (section 4).
- No return is computed in this step. The nearest history is the purchase study (A19 item 12): stocks that looked
  like these investors' purchases did not beat their peers (look-alike excess -1.3 to +3.1 points, largest t 1.0).
  The screens of this step are paper screens, judged on the live record only, and say so on the page.

## 2. Investors

The 16 roster investors. A reconciliation is made for an investor with (a) at least one document in the library and
(b) a measured profile in `eq_rev_v1`: at least 20 purchases of his profile set with measures. Investors below (b)
are listed with "no record to check against" and are not read in this step.

## 3. The said side

**Sources** (the user's library on 2026-12-22): the cards and verified claims of the reading pilot for the ten
investors read so far (as they stand), and the folder "Investor Materials 2026-12 - Transcripts" (collected by the
user after 2026-12-10: 311 written documents with `INDEX.md`, plus interview transcripts).

**What is read in full.** Every interview, talk, essay and article. Of periodic letters and commentaries: every one
dated on or before 2012-12-31, and after that the year-end (fourth-quarter) one of each year; where a manager writes
both a market commentary and fund commentaries, every market commentary and the fourth-quarter fund commentaries.
A full publication that holds other people's content (a newsletter issue, a fund family's report) is read only in the
investor's own part. What is left unread is listed by file in the outputs; nothing is described as read that was not.

**Limits of this first version (v1), fixed before any reading (2026-12-22, same day).** The full rule above would
take about twenty reader runs; v1 reads less for three investors and says so:
- *Investors with a card* (Kantesaria, Druckenmiller, Stahl, Hohn, Zlatev, Pilecki, Nygren and Fitch, Sosin): their
  said side from the earlier documents is `purchases/SAID_PROFILE_v1.md` as it stands (written 2026-12-10 from the
  cards and recipes, before the purchase study ran), with its "Sectors they name" list. Rows marked stand-in count
  as proxy mappings, the others as direct. All of those documents are dated after 2016.
- *Pilecki* (financials only; the public panel holds few banks, so no screen can run for him yet): the ten letters
  for 2010-2012 and nine interviews (2014 x2, 2021 x2, 2022, 2023, 2024 TIP669, 2026 x2). Unread in v1: the letters
  for 2013-2025 and seven other interviews.
- *Nygren and Fitch*: every market commentary 2011-2016, the 2015 AAII interview, his own letters in the 2002, 2003
  and 2008 reports; six long interviews (2017, 2020, 2022, 2024, 2025 x2); the fourth-quarter market commentaries
  2017-2025 and the fourth-quarter Oakmark Fund commentaries 2011-2025. Unread in v1: the other market commentaries
  after 2016, the other fund commentaries, eight shorter interviews.
- *Robotti*: ten documents 2011-2025 (the 2011 and 2013 ones, letters, talks) and four long interviews (2024-2026).
  Unread in v1: seven transcripts (two annual meetings, one single-stock talk, four 2025-2026 interviews).
- Greenberg, Sacerdote, Singer, August, Harnisch and Zlatev's two new documents: everything.
The unread files are listed in the private outputs. A later version that reads them is a new version of the said
side and of any screen it changes.

**Readers.** Agents that are given the brief `BRIEF_SAID_v1.md`, the measure dictionary and the documents, and nothing
about purchases: not the study's report, not the earlier said-and-did table, not any note with results. One reader per
part; an investor's material is divided by date where it is long. Every statement carries an exact quote of at most
40 words, which a script checks against the document text (a quote that is not found is dropped with its statement).

**Statements.** Kinds: philosophy, business type, criterion, price, avoid, sector, size, holding, sell, sizing,
process. A statement may name one of the study's 37 measures and a direction (+ = he asks for a high value, - = a
low one). The mapping kind is recorded: `explicit` (he names the figure), `direct` (he names a property with one
standard figure: "little debt", "no loss years"), `proxy` (the figure is an interpretation: "pricing power" read as
a high gross margin). Only explicit and direct mappings can become screen criteria; proxies are reported.

**Second reader.** One agent of a stronger model, also without anything about purchases, checks every mapped
statement (does the quote say it; is the measure and the direction right; is it a rule or preference, or only an
example) and answers keep / change / drop. A mapping the two readers disagree on is dropped unless the quote names
the figure itself.

*How the second reader's answers are applied (fixed 2026-12-22, after the first readers finished and before the
second reader ran; brief `BRIEF_SECOND_v1.md`).* keep = the mapping stands. drop = the mapping is removed, unless the
second reader marks that the quote itself names the figure of the first reader's measure, in which case the mapping
stands as an example only. change: if the quote itself names the figure of the second reader's measure, his measure
and direction are taken; otherwise the mapping is removed. Mapping kind: where the two differ, the weaker kind holds
(proxy below direct below explicit). Status: where the two differ, the weaker holds (past, example, preference,
rule in rising order), so a statement one reader calls an example cannot carry a criterion by itself. The second
reader runs as three agents of one model and one brief, split by investor; every mapped statement is checked once.

**Criteria.** Per investor, mapped statements with the same measure and direction form one criterion, with the
number of statements and documents and the earliest and latest date. A criterion needs at least one statement that
is a rule or a preference. Statements in both directions on one measure make it "says both ways" (not used), unless
the later ones say the view changed, in which case the later direction is taken and the change is recorded.

## 4. Dates (P3 as a tag)

A statement dated on or before 2016-12-31 is **early**. The purchase study's check years start 2018-03. A criterion
with an early statement and a confirming record in the check years is "said before, done after": the only reading
here in which the words precede the purchases. The roster was still chosen on 2011-2025 returns (P2).

## 5. The did side

The registered purchase study `eq_rev_v1` (2026-12-21), table T2 of each investor's profile set: `buys` (median place
of his purchases inside their sector, 0 to 1), `peers` (the same for stocks of the same sector and size), `gap`
(place against those peers), and the gap in the fit years (purchases to 2016-12) and the check years (from 2018-03).
Sector shares and size shares from T1.

One more descriptive WRDS step, job `eq_ind_v1` (function `industries` of module `eq_rev` 1.1.0; amended 2026-12-22
before the job ran: the seal rule lets a registered module import no other project module, so the step sits inside
`eq_rev`, whose `pull`, `report` and `positions` are unchanged; no return, statistics only; investors with at least 20
purchases; cells of fewer than 3 purchases are not printed): the share of purchases by GICS industry group and
industry beside the stock set's own shares, early and late; and for each measure the quartiles of the purchases'
raw values and of their places. It is the evidence for "type of business" and for rules stated as a number.

## 6. Verdict per criterion (fixed)

With d = +1 for "high" and -1 for "low", level = d x (buys - 0.50), apart = d x gap, later = d x gap in the check
years:

| Verdict | Rule |
|---|---|
| not measured | no measure, or the measure has fewer than 20 of his purchases |
| against | apart <= -0.05 or level <= -0.10, and neither verified bar below is met |
| mixed | one against bar and one verified bar are both met (not used) |
| verified | apart >= +0.05 (it sets him apart from stocks of his size) or level >= +0.10 (he does it, as stocks of his size do), and later > -0.05 where the check years exist |
| not shown | everything else |

A verified criterion is class **A** (said before, done after) when it has an early statement and later >= +0.05;
otherwise class **B** (says and does). 0.05 is the bar the purchase study's write-up used; 0.10 is its weight floor.

Sector and business-type statements are checked against the industry shares of `eq_ind_v1`: a stated focus is
confirmed when at least 80% of his purchases lie inside it; a stated exclusion when at most 5% lie in it. Rules
stated as a number are checked against the quartiles: confirmed when at least three quarters of his purchases meet
the number, against when fewer than half do. These three checks are reported; of them only a confirmed focus or
exclusion enters a screen (as a sector rule).

## 7. The screen (fixed)

An investor gets a screen when he has at least three verified criteria (class A or B) whose mapping is explicit or
direct and whose measure can be computed from public data (SEC filings as filed and the price panel). Measures that
need analysts' estimates, holder counts or more than two years of prices have no public form yet and are left out
of a screen, and named on its page.

- **Stock set**: the 3,000 largest US companies of the triage panel with a share price of $5 or more and $2m or more
  traded a day. Places are taken inside eleven broad sectors read from SIC codes (the study used GICS sectors).
- **Sector rule**: a confirmed stated focus or exclusion (section 6), translated to SIC ranges.
- **Each criterion**: the company's place inside its sector must be on the stated side of the middle (above 0.50
  for "high", below for "low"). A missing figure fails the criterion.
- **List**: the companies that meet every criterion, ordered by the match score = mean over the criteria of
  d x (place - 0.50). The paper portfolio is the first 20 (all of them if fewer), equal weight, formed again at each
  quarter-end. First formation 2026-12-31, as for the two earlier screens.
- **Freeze**: the criteria of each screen are frozen by hash when first deployed. Any change is a new version, logged
  and counted. The existing Kantesaria screen (frozen recipe) is not changed by this step.
- **Name and label**: "From what <investor> says and does". Status "paper screen, no edge shown"; the page states
  the purchase study's look-alike result.

## 8. Counting (P1)

After `eq_rev_v1` the bar for any reading of the ten investors read so far is 0.025 / 22. Every screen put live by
this step adds one try. Investors read here for the first time count as read whether or not a screen comes out.

## 9. What is public and what is not

This repository is public. It holds the method, the code, and per screen the criteria in plain words (measure,
direction, class). The statements with their quotes, the per-investor verdict tables with the study's figures and
the industry tables stay in the private project and on the user's drive.

## 10. Version 2 of the reading (registered 2026-12-23, before any of its documents was read)

On the user's word of 2026-12-23 ("continue") the reading is completed. Nothing else changes: the same reader brief
(`BRIEF_SAID_v1.md`), the same quote check by script, the same second-reader brief and application rule, the same
verdict rule (section 6) on the same purchase tables (`eq_rev_v1`, `eq_ind_v1`; no new WRDS run), the same screen
rule (section 7).

**What is read now.**
- (A) The documents the earlier rule tables were built from, read afresh by readers that know nothing of the
  purchases: Hohn (2 documents), Stahl (3), Druckenmiller (6), Sosin (3), Kantesaria (5) and the two older Zlatev
  interviews; 21 library documents, all dated 2018 or later.
- (B) Every file of the user's materials folder for Pilecki, Nygren and Fitch, and Robotti that version 1 left unread
  (section 3, limits of version 1).
- Not read: Li Lu and Vinall (fewer than 20 purchases with measures, nothing can be verified).

**Said side of version 2** = every statement of version 1, plus the new statements after the second reader. The rows
of `purchases/said_profile_v1.csv` stay in as in version 1.

**Consequences, fixed now.**
- The verdict of every criterion is recomputed by the rule; nothing is chosen.
- A screen whose set of criteria (or sector rule) changes becomes version 2 under its key, with a new hash, and
  replaces version 1 before the first formation of 2026-12-31. Version 1's hash and the fact that it formed no list
  stay on record. An investor who now reaches three verified criteria with a clear mapping and a public form gets a
  screen; a screen that falls below three is switched off.
- Counting (P1): every new or changed screen adds one try.
- No return decides anything. The re-run of the last two years shown on the site for version 1 has been seen (the
  figures are in A20 item 10); the version 2 criteria follow from the rule alone, and the rehearsal before switching on
  prints counts only.
- Limit, as before: the project's handoff file is loaded into every agent. It now holds the pooled result of version
  1 and how many criteria each screen has, not which criteria and no purchase figure of any investor.

### 10a. Public forms of the measures the live engine does not compute yet (registered 2026-12-23)

Registered after the first readers of version 2 had finished and before any second-reader answer was applied to a
verdict: no verdict of version 2 was known. Version 1 built a public form only for the sixteen measures its screens
use. Version 2 can verify criteria on other measures, so the form of each remaining measure is fixed here, following
the purchase study's definition as closely as SEC filings as filed and the price panel allow. A form is built into
the engine only when a screen needs it. The sixteen existing forms do not change.

| measure | in the purchase study | public form |
|---|---|---|
| sg | sales of the last four quarters against the four before | sales of the last fiscal year / the fiscal year before - 1 |
| opm | operating margin | operating income of the last 12 months / sales of the last 12 months (operating income as in `ey`, with its fall-back) |
| gm | gross margin | gross profit of the last 12 months / sales of the last 12 months; gross profit as reported, else sales - cost of revenue, else missing |
| roe | net income / average common equity | net income of the last 12 months / shareholders' equity at the latest balance sheet; missing when equity is not positive |
| lev | net debt / assets | net debt (as in `ey`) / total assets at the latest balance sheet |
| ag | asset growth over four quarters | total assets at the last fiscal year-end / the year before - 1 |
| acc | (net income - cash from operations) / average assets | the same over the last 12 months, against total assets at the latest balance sheet |
| sp | sales / enterprise value | sales of the last 12 months / (market value + net debt); missing when that sum is not positive |
| dgm | change in gross margin over four quarters | gross margin of the last fiscal year - the fiscal year before |
| dy | dividends per share of four quarters / price | dividends paid in the last fiscal year / market value; a company with a cash-flow statement and no dividend line counts as paying none |
| mom, p02 | return of months t-11..t-1, t-5..t-1 | from the panel's month-end closes if the panel carries the months needed; else no public form in this version |
| pio | Piotroski score (nine signals) | no public form in this version (not built) |

No public form, as in section 7: fep, e04, ltg, rev (analysts' estimates), n1, nown (counts), r36, vol (price history).

As built (2026-12-23, `ver-live-1.1.0`; noted by the independent check): `sg` goes through the same helper as the
three-year growth figure, so it is missing when the earlier year's sales are zero or below, and -100% when the
last year's sales are. `opm` is missing when the sales of the last 12 months are zero or below, or when no
operating income can be read.

**Engine version and hashes.** The hash of a screen covers what decides its list: its criteria, its sector rule and
the rule constants, under the rule name `ver-live-1.0.0`. Adding forms for measures that a screen does not use
changes none of these, so the rule name stays, the hash of a screen with unchanged criteria stays, and the code
version shown in every snapshot becomes `ver-live-1.1.0` (the test pin of the engine file is updated and the change
logged). Before the new code is used, the sixteen existing figures are compared, old code against new, on the test
companies: they must be identical.

As built (2026-12-30, reading round 3, A22): the forms of `roe`, `lev` and `sp`, needed by the screens `v_blo` and
`v_grb`, are NOT in `screens/ver.py`. The desk system pins that file as the engine `ver-live-1.1.0` with exactly its
eighteen forms (SYSTEM_REGISTRATION_v1 20.1 and 20.9; `desks/figures.py` `check_engine` and the sha256 under "uses" in
`desks/registry.json`), so it stays byte for byte as it was. The three forms live in `screens/verx.py` (engine
`verx-live-1.0.0`), which calls `ver.account_measures` and `ver.value_of` for every other figure and runs `ver.Screen`'s
own code for the screen rule, so places, the pass rule, the match score, the first 20 and the hash under the rule name
`ver-live-1.0.0` are the same for every says-and-does screen; the specs of the two screens are in
`screens/data/verified_x.json`. Total assets is the concept `assets` of the company store, as filed at the latest
balance sheet; no older balance sheet stands in for it. Every missing rule as built (a missing figure fails the
criterion, section 7): all three are missing when the accounts are stale or cannot be read (as every form of
`ver.py`); `roe` is missing without net income of the last 12 months or without equity above zero at the latest
balance sheet (a loss, even one larger than equity, gives a negative `roe`); `lev` is missing without net debt (as in
`ey`: no cash and no debt tag) or when total assets at the latest balance sheet are missing, zero or below (net cash
gives a negative `lev`); `sp` is missing without sales of the last 12 months, without net debt, without a market
value, or when market value plus net debt is zero or below (sales of zero give an `sp` of 0, negative sales a negative
`sp`). A spec of `verified_x.json` that fails its frozen hash is skipped and reported, in the status, with the file
name `screens/data/verified.json`: that text belongs to the engine's code, which `verx.py` re-uses unchanged.

# Verified criteria, version 2: the full reading (result, 2026-12-23)

Registered before any of its documents was read: `V04_REGISTRATION.md` A20 items 11 and 11a,
`VERIFIED_CRITERIA_SPEC_v1.md` sections 10 and 10a, trial T006b. It completes the reading of
`VERIFIED_CRITERIA_RESULT_2026-12-22.md` (version 1) and replaces its counts and three of its screens. This repository
is public: pooled counts and the screens' criteria in plain words only. The per-investor tables are private (project
doc `claude/equity_verified_criteria_v2_2026-12-23.md` and the user's drive).

## 1. What was done

1. **Read.** Version 1 had left most of three investors' folders unread and had used the earlier rule table for five
   investors. Version 2 read the other 206 files of those three folders (letters, fund commentaries, interviews,
   2011-2026) and read afresh the 21 library interviews behind the earlier tables of six investors. Same brief, readers
   that knew nothing about purchases, 17 reader runs: 1,960 dated statements, every quote found in its document by
   the script; 594 name a measurable property.
2. **Second reader**, equally blind, six runs, every one of the 594: keep 456, change 94, drop 44. After the fixed
   rule 539 mapped statements remain. Both versions together: 348 documents, 3,436 statements, 965 mapped by the
   first readers, 885 after the second reader.
3. **Public forms first.** Before any second-reader answer was applied, the public-data form of every measure the
   live engine did not compute yet was fixed (spec 10a).
4. **Verdicts** recomputed by the unchanged rule (spec 6) on the unchanged purchase tables. No new WRDS run, no
   return computed.
5. **Screens** by the unchanged rule (spec 7) and the consequences fixed beforehand (spec 10).

## 2. Counts (version 1 in brackets)

| | |
|---|---|
| Investors with at least one measurable criterion | 13 (13) |
| Criteria (investor x measure) | 128 (104) |
| Verified | 59 (52); 14 said by 2016 and shown from 2018 on (13), 45 says and does (39) |
| Against (the purchases go the other way) | 25 (17) |
| Not shown either way | 24 (17) |
| Not measured (fewer than 20 purchases with the figure) | 14 (14) |
| Said both ways, or mixed evidence | 6 (4) |
| Verified, clear mapping, computable from public data | 40 (36) |
| Stated sector field confirmed (at least 80% of the purchases inside) | 2 (2) |
| Stated sector exclusions confirmed (at most 5% inside) | 7, all of one investor (0) |

The share that holds up is the same: a little under half of the criteria, and again the plain ones (price paid, cash,
return on capital, margins, share count, size). The fuller reading added more contradictions than confirmations: 8
more criteria where the purchases go the other way, 7 more verified.

## 3. The screens after version 2

| Screen | Version | Criteria (side asked for; A = said by 2016 and shown from 2018, B = says and does) | Sector rule | What changed |
|---|---|---|---|---|
| Nygren and Fitch | 2 | operating earnings against the whole company's value high (B), free cash flow against market value high (B), return on capital high (A), free cash flow against sales high (B), share count against three years ago low (A), price against its 12-month high low (A) | none (they state that no industry is off limits) | size left out: in the fuller reading it is said both ways (only big businesses; rarely the very largest), and a point said both ways is not used |
| Robotti | 2 | free cash flow against market value high (B), profit against market value high (A), book value against market value high (A), return on capital high (B), price against its 12-month high low (B), size low (B) | none | a smaller company added: stated in a talk version 1 had not read |
| Zlatev | 1 | free cash flow against sales high (B), change in operating margin high (B), net debt against cash earnings low (B), share count low (B), size high (B) | semiconductors and technology hardware (stated field, confirmed) | nothing; same hash as on 2026-12-22 |
| Kantesaria | 2 | operating margin high (B), loss years low (B), margin swings low (B), sales growth of the last year high (B), sales growth over three years high (B), growth of earnings per share high (B), change in operating margin high (B), share count low (B), capital spending against sales low (B), size high (B) | none (his stated exclusions cannot be confirmed from the tables) | a high operating margin and sales growth of the last year added: stated in the interviews read afresh |
| Hohn (new) | 1 | return on capital high (B), loss years low (B), size high (B) | not in banking, insurance, the car industry, retail, airlines, telephone carriers, electric and gas utilities (stated exclusions, each confirmed; where the industry codes draw the line is on the screen's page) | reaches three verified criteria: size from the fresh reading, the other two from the earlier rule table |
| Pilecki (defined, not switched on) | 2 | profit against market value high (B), book value against market value high (A), share count low (A), price against its 12-month high low (A) | financial companies (stated field, confirmed); the public data holds few banks | cheap on book value added: he names the figure in his letters |

Frozen by hash in `screens/data/verified.json`; each version 2 entry names the version 1 it replaces (hash, date,
criteria). Version 1 was on the site for one day and formed no list: the first formation is 2026-12-31. Still no
screen (fewer than three verified, computable criteria): Greenberg 2, Stahl 2, Sacerdote 1, Druckenmiller 1, Sosin 0.

**Engine.** `screens/ver.py` is `ver-live-1.1.0`: it adds the two forms the new Kantesaria criteria need (sales growth
of the last fiscal year, operating margin of the last 12 months; spec 10a). The rule name hashed into every screen
stays `ver-live-1.0.0`, so an unchanged screen keeps its hash. On the 114 test cases the sixteen existing figures are
identical before and after. `screens/run.py` is `screens-1.2.1`: when a screen's rules change, the snapshots of the
earlier rules stay in the ledger under their own name and are never compared with, or shown as, the new rules.

**Rehearsal** on the real data before the new versions ran on the site (`screens_dry.yml` runs 51250973391 and 51252642884, counts
only, no return printed or read): 1,756 companies in the stock set; companies meeting every rule: Nygren and Fitch
63, Robotti 49, Kantesaria 11, Hohn 238 (1,568 companies lie outside his excluded industries), Zlatev 7 of the 164 in
his field. Every rule that did not change passes the same number of companies as in the rehearsal of version 1, up
to one day's data. An independent code check came
before the new versions ran on the site (`CHECK_VER_CODE_V2_2026-12-23.md`: approved with corrections, all applied:
the industry codes and the text of the Hohn exclusion, a rule title, the handling of a later change of rules).

## 4. What this is and is not

- No return was computed. The screens are paper screens with **no edge shown**; the purchase study's finding stands
  (stocks that merely resemble an investor's purchases did not beat similar stocks; the purchases did).
- The investors were chosen on 2011-2025 returns and the purchases come from the same years: "verified" means that
  words and purchases agree, not that the rule predicts returns.
- One clear statement is enough to state a criterion, and one is enough to make it "said both ways". Two of the
  changes above rest on one sentence each. The rule was fixed before the reading and is applied as it stands.
- The Hohn screen is loose (three criteria): many companies pass, and its paper portfolio is simply the first 20 by
  match score. Two of its three criteria come from the earlier rule table; the fresh reading of the same interviews
  did not produce them again.
- For the investors whose documents are all from 2021 or later, nothing can be "said before, done after".
- Counting (P1): three changed screens and one new screen add four tries to the 26 counted after version 1 (30).
- Limits of this reading: a few files hold no usable text (two pages with only a blurb, two commentaries with broken
  text); one letter file carries another quarter's letter than its name says; the second readers were told in
  addition that a statement about a short position is not a statement about what the investor buys.

## 5. In plain terms

We finished the reading. The first result rested on about a third of the documents for three investors and on older
notes for five others; now everything has been read by readers who did not know what the investors bought. The
picture did not move: a little under half of what an investor says, where it can be checked with figures, shows up in
what he bought, and it is the plain part. The fuller reading mostly found more places where words and purchases
disagree. Three screens were adjusted by the rule and one investor (Hohn) now has a screen. They are a way to see
which companies fit what an investor both says and does. They have not been shown to pick winners; only the record
from 31 December 2026 on can show that.

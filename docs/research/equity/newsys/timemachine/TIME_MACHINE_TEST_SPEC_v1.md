# Time-machine test, chain part: spec v1

Written 2026-12-28 by the lead, before any call of a model and before any outcome of this test was opened.
Trial T009 (docs/research/equity/TRIAL_LOG.md). Code tm-1.0.0 (`tools/equity/timemachine/tm.py`, offline test
`tests/tm_smoke.py`, workflow `.github/workflows/tm.yml`, by hand). Not yet read by an independent checker: section 12.

## 0. Standing

A research aid OUTSIDE the desk system. It changes nothing in `SYSTEM_REGISTRATION_v1.md`, no signal, no weight, no
desk file (it imports the desk's pack builder, sealed store and command-line wrapper and edits none of them). It can
promote nothing. What it may be used for is in section 9.

## 1. The question

The user, 2026-12-28: "the only way to know if this has any predictive power, is that you should go back in time and
try to do the analysis in real time 1-2 years ago and see if what you found at that point in time lead to discovery of
alpha-generating names that hasn't fly off. Same with biotech."

"This" is the chain method of `FOUNDATION_MAPS_DESIGN_v0.1`: read where a supply chain is tight, then find the
companies that gain and whose shares have not yet moved. This spec is the chain part. Biotech: section 13.

## 2. Why a replay by today's model is no test

1. Today's models know what happened. In the pilot of 2026-12-23 (`PILOT_RESULT_2026-12-23.md`) a current model, given
   only company names and told to stand on 2024-12-31, ranked the winners of 2025 at 0.75 (85% right). On the months
   after its own cut-off it scored -0.06. An instruction to forget does not remove memory.
2. The chain map drawn on 2026-12-27 was drawn with what is known in late 2026: 11 of its 12 chokepoint notes cite
   2026 sources. Testing that map on 2025-2026 returns would test hindsight.
3. So the analysis must be done again by a reader that cannot know: a model whose training data ends before the day
   it stands on, given only documents filed before that day. Scripts, written before any outcome is opened, turn its
   replies into picks.

## 3. Clean readers and the day they stand on

Model facts as read on 2026-12-28 in Anthropic's model pages (models overview, model deprecations):

| key | model id | training data to | status on 2026-12-28 | role |
|---|---|---|---|---|
| haiku45 | claude-haiku-4-5-20251001 | July 2025 | active (legacy) | old reader, arm D1 |
| opus46 | claude-opus-4-6 | August 2025 | active, not retired before 2027-02-05 | old reader, arms D2 and A |
| opus45 | claude-opus-4-5-20251101 | August 2025 | deprecated, retires 2027-01-22 | spare old reader |
| sonnet55 | claude-sonnet-5-5 | into 2026 (a current model) | active | control: a reader that knows part of what came after |

The stand: **T1 = 2025-09-30**, after every old reader's training data. No older stand has a clean reader left (the
models of 2024 are retired), so "1-2 years ago" becomes 15 months ago. Whether the user's subscription token can
call the old ids is not known when this is written: step `models` finds out. If none can be called, the test stops
there and the user is told; nothing is replayed with a model that knows.

Every call is made without tools from the pinned command line tool, one call per company and arm. The tool tells a
model the real date, so a reader can tell that it is in a replay. That gives it no outcome. Each brief says "for this
task, today is 2025-09-30".

The old models are switched off soon: every call of an old reader must be made in January 2027.

## 4. The companies of the test

Every company of the Triage panel's file of T1 with a price of $5 or more and $2m or more traded a day (the screens'
floors, `screens/run.py base_rows`) whose SIC code is in one of these ranges. Hardware side: 3559 semiconductor
equipment; 3570-3579 computers, storage and networking; 3660-3679 communications equipment, components and
semiconductors; 3820-3825 and 3827-3829 electronic instruments; 5045, 5065 distributors (these seven are the
hard-technology desk's rule); 3350-3357 wire, cable and optical fiber. Power side: 3443 boilers and reactor vessels;
3510-3519 engines and turbines; 3560-3569 and 3590-3599 industrial machinery; 3585 cooling equipment; 3600-3659
electrical equipment; 3680-3699 batteries and other electrical equipment; 1600-1629 heavy construction and power-line
builders; 1700-1731 electrical and mechanical contractors; 8711 engineering services; 4911 electric utilities and
power producers; 4922-4924 gas pipelines; 4931-4932 electric and gas utilities; 4991 cogeneration.

Known misses: companies the codes put elsewhere (large machinery makers under 3531, landlords and data-center hosts,
software), companies that file no 10-K (foreign makers of chips, tools and turbines), private companies. If the panel
holds only companies that are still listed today, companies that left the market after T1 are missing: step `count`
prints how many of the T1 companies are in the panel's newest file, and the result note says what that means.

Arm D1 reads every company; above 600 companies it reads the 600 with the smallest sha256("tm-d1|" + SEC number).

## 5. What a reader is given

- **Name arm**: the company's name as the SEC had it on T1, its ticker and its industry group (the range's label).
- **Document arms**: the same header, the figures block and the report excerpts of the desk's registered pack builder
  (`desks/packs.py build`) at T1: figures from accounts filed before T1; excerpts of the newest 10-K (business,
  competition, risk factors, management's discussion) and of the newest 10-Q filed before T1. The judge's own lines on
  chances are left out. No price, market value, return or rank is in a file. A company without a full pack (no
  accounts, no 10-K in 460 days, business section not found) is not read by the document arms and is counted.
- The four fixed texts and the list of 42 steps are in section 14 by hash. The step list comes from the draft chain map
  (`chain_map/CHAIN_SPINE_DRAFT_v0.1_2026-12-27.json`): only the NAMES of the steps are given to a reader, never
  the map's notes on where the chain is tight. The list itself was written in late 2026; it names no company.

## 6. Memory check (before anything else is scored)

Each reader answers the name arm: from the name alone, the chance that the stock beats the test's median over the
next twelve months (`p_beat`). The script sets the rank correlation of `p_beat` with the 12-month excess return
(section 8), with a 90% bootstrap interval.

- An old reader counts as **clean** when its interval holds zero or lies below it.
- The check counts only when the **control** (sonnet55, a fixed sample of 150 companies: the smallest
  sha256("tm-control|" + SEC number)) shows memory: its interval lies above zero and its correlation is 0.20 or more.
  If the control shows none, the check cannot see memory in this set of companies and no reader is called clean.
- haiku45 answers for every company; opus46 for the same sample of 150 and, before arm D2 is scored, for D2's
  shortlist.
- A reader that is not clean is still run and described; its arms get no reading label.
- Step `models` also asks each model six dated questions (July 2025 to February 2026), as a plain look at what it
  knows. That look decides nothing.

A clean result says that the reader does not rank later winners from memory. It does not say that the reader holds
no view of the companies: its name-only answers are printed beside the document arms for that reason.

## 7. Arms and the rules that turn replies into picks

"Had not run": the company's return from the first panel scan day on or after 2024-12-31 to T1 is below the median
of the test's companies. Only returns that ended by T1 enter.

- **D1 (haiku45, every company)**: from the company file: up to three steps of the list, `tight` 1-5 for the market of
  its main products with a quote, whether it is adding capacity, `p_grow`, `p_beat`. A tightness other than 3 stands
  only on a quote found word for word in the file's excerpts (4 to 30 words; the desk's `quote_found`); otherwise it
  is void. Score = z(own tightness) + z(mean tightness of the company's steps, steps with three or more companies
  read); a void or missing part counts zero. **Picks: the 20 highest scores among the companies that had not run**
  (equal scores: the larger company).
- **D2 (opus46)**: reads the same files of the 100 highest D1 scores among the companies that had not run. Picks: 20 by
  its own tightness (void is out), then its `p_grow`, then market value.
- **A (opus46, three runs)**: gets two tables built by script from D1's replies: the steps (companies read, mean
  tightness, up to three found quotes of the tightest and largest companies) and the companies that had not run
  (ticker, name at T1, group, steps, own tightness). It names the five tightest steps and twenty companies. Read per
  run and for the companies named in two runs or more. The brief calls the second table "share price change since
  the end of last year"; the script uses the total return of the panel. No other difference.
- Beside them, printed: the return before T1 (what had run), market value, each reader's own `p_beat` and `p_grow`,
  the mean of the companies that had not run against the others.

## 8. Outcomes and statistics

- Return of a company from T1 to a later scan day: the product of the panel's period returns (open after a scan day
  to the open after the next) from T1 to that day. A period without a return of the company's own (none on file, or
  the stand-in marked 'haircut') takes the mean of its industry group in that period, else of all companies; counted.
- Windows: 6 months (to 2026-03-31), **12 months (to 2026-09-30, the main one)**, 14 months (to 2026-11-30). The code
  refuses a window that ends after 2026-12-15.
- Excess: minus the mean of all companies of the test (main), and minus the mean of the company's industry group
  (does the pick beat its own kind).
- For a score: rank correlation with the excess inside the pool, 90% bootstrap interval (2,000 draws), two-sided
  permutation p (5,000). For picks: mean excess, how many are above zero, and the share of 10,000 random lists of the
  same length from the same pool with a lower mean. Seed 20261228.
- **The one reading with a label** is arm D1 on the 12-month window over all companies: "shown for this one period"
  when the picks are ahead of 95% of random lists AND the rank correlation is above zero with p under 0.05; "shown
  not to work for this one period" when the picks are behind 95% AND the correlation is below zero with p under 0.05;
  otherwise "undecided". Everything else is described.
- **The business itself** (no share price): change in sales growth = growth of the four quarters after the newest
  quarter known at T1 (as on file today) minus growth of the four quarters before. Rank correlation of D1's `p_grow`
  and `tight`, of the name-only `p_grow` of each reader, and of a plain rule (fast growth slows) with that change;
  Brier score of `p_grow`. Described.

## 9. What a result can and cannot show

- One stand, one twelve-month period, one theme, a few hundred companies whose returns move together. A period in
  which a whole group ran (or fell) carries most of any number. The test can show clearly that the method did NOT
  find the later winners among names that had not run. It can support the method only weakly: "shown for this one
  period" is the most it can say.
- A positive reading promotes nothing. It may be used as a reason to build the chain board as a live, scored track
  (its own registration, the user's word first). A negative or undecided reading is reported as it is.
- The test does not judge the map of 2026-12-27, the desk's signals, or any screen.

## 10. Order of work; what is opened when

1. `count`, `models`: no outcome is read.
2. Name arms (haiku45 all, opus46 and sonnet55 on the sample). Replies are sealed in the store before step 3.
3. `score --part memory`: the first time a return after T1 is opened by this test.
4. D1 calls; `score --part d1` (with the business part).
5. Name arm of opus46 on D2's shortlist, D2 calls, A calls; `score --part full`.

The lead writes no reply and picks no company: replies come from the readers, picks from the rules of section 7,
fixed here. The lead has earlier seen aggregate returns of some of these companies (the pilot of 2026-12-23, the
screens' re-run of 2026-12-22: registration section 25) and knows in general which groups rose in 2025-2026. That
knowledge is in the choice of the theme and of the step list, which is why section 9 limits what a result may claim.

## 11. Rules kept (the desk system, privacy)

- Registration 24.6 bars reading returns of desk companies that ended after 2026-12-31 until the first scan is sealed.
  Every window here ends by 2026-12-01, and the code refuses a later one. T008 (23.4) is not touched.
- A row in `newsys/CHANGES.md` records what the lead has seen. From then on a change to a desk signal that touches
  these companies is a counted change with a referee first, as the registration already says.
- The repository is public. A status holds counts and pooled figures only. Every reply and company file is sealed
  with the site password on branch `tm-store` (append-only). The report that names companies is sealed with the
  test's public key (`tools/equity/timemachine/tm_pub.pem`); only the lead holds the private key, and the names go to
  the user's private project doc and drive folder, never to the repository.
- No WRDS or LSEG data: the panel and returns are the Triage cache (free prices, SEC files).

## 12. Checks

- Offline test `tests/tm_smoke.py` (invented world, fake tool): planted memory is called, a clean reader is called
  clean, planted tight companies are found, a world without relation reads "undecided", refusals (tools, another
  model, numbers out of range, a window that ends too late), sealed files hold no clear text.
- Before a result is given as a finding: a re-read of `tm.py` by another model on a copy with planted faults. Until
  then every number of this test is "not independently checked".

## 13. Biotech part (outline; its own addendum before its first call)

Same stand and readers. Events with a date known at T1 (pivotal read-outs, FDA decision dates) taken from each
company's own filings before T1; a reader gives the chance of success from the filings; scored against the usual
rate by phase (Brier) and against returns from T1 to the event; outcomes read from later filings with quotes. The
companies come from the crash-triage repository. No rule of it is fixed here.

## 14. Fixed texts (sha256)

| file | sha256 |
|---|---|
| briefs/tm_system_v1.txt | b7d205516c997f74869ce87f21eeb386648a8a41e3ea0edea5570e8a668b3fe3 |
| briefs/tm_name_v1.md | fac52cc463c0ec8d544a0fbe2beaeeb684ebf1f16046496a1f71e89d402bca14 |
| briefs/tm_doc_v1.md | 04ffbf1cc62fc864b4621b696da253bf39ba0bd3e0cb30a5d13b3b81b1e52bb9 |
| briefs/tm_analyst_v1.md | c05b37bd5ee54ba5a9d79b08cd11ad0edc1adc796afae467ae4bfd51a00d9bcf |
| steps_v1.json (42 steps) | 6a8111c63cd904252cd3641baebf57da3453224833fed17ebf43d1b597d319d2 |
| tm_pub.pem | f055d7d5f68650cffbca734fca96e398874789739158648b9da65fb1080852f4 |

The offline test pins the four texts and the step list. `tm.py` at the commit that carries this file is the code
of record; a later change of a rule of sections 4 to 8 is logged in `newsys/CHANGES.md` with what had been seen.

## 15. Known limits

1. One period (section 9). 2. The universe is cut by SIC codes and by who files a 10-K. 3. Possible survivorship in
the panel (section 4). 4. A reader's training data ends two to three months before T1, so its view of mid-2025 is
thin: it reads the filings almost as a newcomer. 5. Haiku 4.5 is a small model; a null from D1 is a null for
"a small model reading 10-K excerpts", which is why D2 and A exist. 6. The excerpts are openings of sections, not
the whole report, and hold no earnings call. 7. Tickers and industry labels come from the panel's file of T1 as it
is stored today. 8. The step list and the theme were chosen in 2026 (section 10). 9. The usage of the user's
subscription: about 2,000 tokens a name-only call and 11,000 a document call (measured at the desk's rehearsal).

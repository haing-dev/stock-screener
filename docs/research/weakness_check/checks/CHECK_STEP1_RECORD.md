# CHECK_STEP1_RECORD: independent check of the strategy record (plan v1.1 step 1) before switch-on

Checker: separate agent (did not build it), read-only on the repo (main 019ce96, which contains the builder's a7cbf2f,
d0b49b0 and 989c7d1 plus the monitor track's 019ce96). Scratch: a private folder holding a copy of branch macro-data
264d0a2, three record runs, one weekly run, two site builds and Playwright screenshots. Also the REFEREE for data entry D3
under TESTING_PROTOCOL 7.14 item 6 (ruling in section D3 below).

## Verdict: APPROVED WITH CORRECTIONS

The record does what the registration says. GATE R reproduces to the last digit. The returns ledger is append-only and
idempotent. A failed run pushes nothing partial, and the positions part is live.py's code, called unchanged. No licensed
value reaches a public branch or the site.

Four must-fix items block switch-on. Two are on the site and are urgent, because site v5 is already on main (see M1).
tests/run_tests.py does NOT print ALL TESTS PASSED on main today (M2).

## MUST FIX (block switch-on)

M1. Monitor page contract mismatch: two monitor pages would show "being built" even though their fragments exist.
gm_site/build.py:54-55 composes `time-machine.html` from `gm_site/web/monitor/time-machine.html` and `track-record.html`
from `.../track-record.html`. The monitor track wrote `timemachine.html` and `record.html` (gm_site/web/monitor/,
commit 019ce96; monitor.js:2-6 names "home, timemachine, situations, record"). Confirmed by a local build: Time machine
and Track record say "This page is being built." This is URGENT because build.py v5 is already on main. The CURRENT
.github/workflows/gm_site.yml publishes it on its next run. That can be any push to gm_site/** or gm/site_data/** without
[skip actions], or a gm_live dispatch, which happens as early as the 2026-12-10 run if a month is restated and at the
latest on 2027-01-04. Fix (site side, without touching gm_site/web/monitor/): map the page names to the fragment names
in MONITOR_PAGES. Use `("time-machine.html", "timemachine", "Time machine")` and
`("track-record.html", "record", "Track record")`, and pass the fragment key as the page key so it matches
`data-mon`. Write the contract (file names and keys) once, in build.py's docstring, and have tests/gm_site_smoke.py
assert it against the real folder.

M2. tests/run_tests.py FAILS on main: "1 FAILED: gm_site v5 pages: ... Home = the short strategies page until the
monitor's home exists ...". tests/gm_site_smoke.py:131-140 builds against the REAL gm_site/web/monitor/ folder. That
folder now has home.html, so index.html is the monitor's home and not the landing page. Fix: point B.MONITOR_WEB at an
empty temporary folder for that check, and keep the composition check in `_monitor` (smoke line 62) on its own fixture.
Re-run until ALL TESTS PASSED.

M3. The weekly estimate's coverage is never shown. tools/gm_live/week.py writes `covered` for each line (week.py:171,
178). gm_site/web/strategy.js:34-63 (scoreboard) shows "This week*" and "Month so far*" without it, and no other file in
gm_site reads `covered` or `no_price`. Plan v1.1 section 4 requires "share of risk covered shown". On the real store the
coverage is 2-35%, because FRED's daily yields and H.10 FX lag. An estimate shown without it suggests far more is known
than is. Fix: in the * note, or in a small cell under each estimate, print "covers N% of the risk (markets with a price
on <latest day>)". When coverage is below 50%, grey the estimate. Blocks switching on gm_week.yml and the gm_site draft
that copies week.json.

M4. Holdings from a FAILED positions gate reach the pages. record.py:732-733 writes lines.json on every run. The draft
Record step (tools/gm_live/gm_live.yml.draft:92-96, `git add -A`) pushes it whenever returns changed, and a gate failure
does change returns: they become "held, not verified". The pages then show an unverified decision as "what it holds now",
next to the health flag "no new decision was recorded". This breaks the CHECK_LIVE rule that a FAIL records no new
decision. Fix: write lines.json only when pos_ok. Otherwise copy the previous one through, as the ledger is. Add
`"positions_gate"` and `"decision"` to lines.json so the page can say which decision it shows.

## SHOULD FIX (before or soon after switch-on; none changes a verdict)

S1. A later run's gate failure un-verifies earlier months. month_checks (record.py:274-293) and compute_returns
(379-391) apply THIS run's GATE R and positions gate to every live month. One run with a bad gate therefore appends
"held, not verified" restatements for every official month on file (10 lines x all months). The next good run appends
them all back as official. This is the registered text (item 4, "this run"), but it fills the ledger with rows that
carry no information about those months. Proposed amendment, registered before the first run (no result exists, so 7.14
item 6 allows it with the referee): the run-level gates decide the status only of months that are new this run or whose
value moved by more than 0.00005. An official month whose value is unchanged keeps its row. As referee I would approve
this amendment.

S2. Changes of reason are lost. differs() (record.py:349-355) ignores the reason column. A held month whose reasons change
(for example, "holding cut" becomes "holding cut; positions gate failed") keeps an out-of-date reason. I saw this in my
FAIL run: the newest row still said only "holding cut". Item 4 says the reason "lists every failed check". Fix: count a
change of reason on a held row as a restatement, or state in the entry that the reason is the one from the first held
run.

S3. status.md has lost two lines that CHECK_LIVE added. record.py:687 calls live.status_text without live.py's `extra`
lines (live.py:463-468): the "DATA BEHIND ..." paragraph (correction 3) and "Inputs: N raw files, sha256 ..."
(correction 5). latest.json still has both, and the health flag "behind" covers the first. Fix: append the same two
lines to pos_txt.

S4. D3 old beside new covers the book only. record.py:720-726 prints the book's latest month with and without the fill,
which is exactly what is registered. But each of the ten lines is a recorded result. Print all ten, and name the filled
market-months in the reason of each affected month (still "official" if all checks pass).

S5. D3 can fill with a stale close. fill_plan (record.py:119-122) checks that the daily file reaches the month's last
NYSE day. It then uses `d.get(p)` = the last close INSIDE month p, whatever its date. If the daily file has a hole at
the month-end but continues later, a mid-month close becomes the month-end level. Fix, to register before the first fill
(no affected result exists): the last close inside p must fall on p's last NYSE day or on one of the two before it,
else no fill.

S6. D2 (UK 3-month rate): the deadline is not stated. TESTING_PROTOCOL 7.10 item 2 requires the replacement to be
registered BEFORE 2027-01, which leaves about three weeks. The health flag (record.py:476-479) and entry item 6 state only
when the carry stops (after 2027-01). Without D2, the UK rate is missing from 2027-02 (panel.py:369-370), and every line
holding fx_gbp, bd_gb_10y or st_gb_5y gets a month "held without a return" from earning month 2027-03 on, permanently.
Fix: add "a replacement must be registered before 2027-01 (TESTING_PROTOCOL 7.10 item 2)" to the flag and to the entry.
Fetch a free sterling candidate on a GitHub runner, where the BoE site may be reachable even if it is not from the build
session (a Treasury-bill or interbank 3-month rate with monthly data before 2011), and run the 0.25-point overlap check.

S7. D1 wording is wrong for three markets. gm/CHANGES.md:104 and the health flag say "the euro rate is carried 12 months
after the German series ends". That is true only for bd_de_10y (country "DE": panel.py:367-370). fx_eur, st_de_2y and
eq_eu_stoxx50 read rate3m("EZ"), which returns `first(EZ, DE)` with NO carry (panel.py:362-363). They lose their excess
return the month after the German series stops, or in any month where the OECD release lags by two months or more. Fix
the wording. Make the ez_rate flag name the markets at risk and show when the German series last updated. D1 itself is
handled as registered: I reproduced it on the same files (sha256 edc2f757..., 2f09eb1b...): 204 overlap months
1994-01..2010-12, mean absolute difference 0.3942 points, largest 2.66, FAIL. The 144 euro months 1999-2010 are
identical (largest difference about 5e-8). Reading the check on euro months only would change a pass mark after a
result, so it needs 7.14 item 6 with the user's yes. If it is proposed, I would support it on definition: there was no
euro rate before 1999.

S8. The running count of rule changes is too low. Item 7 says 6. The 2026-12-03 addendum to "Site v4" item 5
(gm/CHANGES.md:228-236) took the 14 MSCI-source markets out of the gated cells after the dry run showed the gate could
not pass. That is a pass-mark change made after a result, and the count at 7.14 (5) predates it. The count with D3 is
therefore 7. Fix the number in item 7 and in REPAIR_PLAN_2026-12.md.

S9. The weekly decision month and timing differ from the record's.
(a) week.py:148-152 picks `dec` as the latest complete month with a non-zero book position. It does not use
live.decision_month (S&P return, 90% coverage), so early in a month it can mark positions the official run will not
use. Fix: use L.decision_month(R, days, pos, today) and say "no estimate yet" otherwise.
(b) On Saturday 13:41 UTC, FRED has not yet published Friday's daily yields, and H.10 FX is weekly. Bonds and most
currencies are therefore never "priced on the latest day": coverage 2-35% by construction. Moving the cron to Tuesday
(for example "41 13 * * 2") roughly doubles what the estimate covers. Register the change before switch-on.

S10. Site wording.
(a) strategy.js:13: "They passed our tests on 1975-2010" is untrue for card 3 R2 and card 4 R5, which are "undecided
(falsifier holds)" (7.14 item 4). Write instead: "two earned the watch label on 1975-2010; two are undecided because
their own warning sign held in testing".
(b) strategy.js:8 types "61 markets" and the shares 45/25/15/15. Item 10 says "every number on a page comes from data":
take them from the data (strategies.json or config) or check them at build time, as paper.py does.

S11. Unverified months are not marked in the totals. "Since going live" and "Last 12 months" (strategy.js:45-46)
compound held months with no mark. "Since going live" also silently skips months with no value. Fix: add "†" when any
month in the window is held, and "n/a" when one is missing.

S12. After an error run the health section disappears. When the run errors, gm-live-status is force-pushed without
health.json (draft :122), and the site then shows "Health checks start with the first run of the new monthly job".
Fix: in main()'s error path, write health.json with one flag {"id": "error", "level": "on", "text": "the last monthly
run failed; figures are from the run before"}.

S13. The switch-on will break a test. tests/gm_record_smoke.py:38 and 205-216 pin the sha256 of the CURRENT gm_live.yml, so
the switch-on commit fails the tests. In that commit, change the check to "gm_live.yml == the draft".

## NOTES (no action needed for switch-on)

N1. GATE R re-run on macro-data 264d0a2 (`git archive`, --today 2026-12-06) matches the builder's numbers exactly. Book
corr 0.99586 (largest 0.01136, mean 0.00135); base 0.99587; trend 0.99570; carry 1.00000; econ 0.99780; value 0.99266;
c2r1 / c3r2 / c4r1 / c4r5 identical (174 / 110 / 57 / 115 non-zero months); spx and cash identical. All PASS. GATE
CONTINUITY PASS, corr 0.99586. Decision month 2026-09; nothing written to either ledger (changes.json all false).

N2. Live path, with one invented TB3MS row for 2026-10 (scratch only): 12 rows for 2026-10. All ten lines are "held, not
verified" ("holding cut at the month-end"); spx and cash are official. A second run with a later --today appended
nothing: returns.csv and ledger.csv.gz are byte-identical. Positions FAIL path, using a shuffled series.csv: exit 0,
positions ledger copied through byte-identical, latest.json not written, returns not restated (already held), and
lines.json written anyway (M4).

N3. Order of commits: registration a7cbf2f 18:40:36, D1 result d0b49b0 18:40:59, code 989c7d1 19:14:57. Only 23 s
separate the registration and the D1 number, so commit order alone cannot prove the order of work. There was, however,
nothing to tune: the D1 method and the 0.25 bar are 7.10 item 2's, registered 2026-11-23. Every threshold in record.py
equals the entry: 0.99 / 24 / 0.0005 / 0.00005 / 2026-12 / 0.5% / 95% / 7 days / 36 / 10,000, block 12, seed 20261101.
GATE CONTINUITY is unchanged. No gate is loosened. The "Code and cloud gates" paragraph sits between items 9 and 10 of
the entry (gm/CHANGES.md:106): move it below item 11 so the entry reads in order.

N4. The ten lines match series.csv's definitions. book = A1_INCUMBENT at k = 1 (live.compute); base = CF.BASE, run_k1;
pods alone = parts {"alone": [(pod, "*", "*")]} (own costs, own scaler, as holdout.run); cards = holdout._view +
card_nets (B2 held size, card 4 R1 daily); spx = R["eq_us_spx"]; cash = panel rf. All are in excess of cash, with the
holding cut at month-end at k = 1 (the "holding cut" check).

N5. D3 as registered cannot repair the November gaps. Six commodities had no November bar. December's return needs
November's level, and November is before FILL_FROM, so lines holding them will show December as "held, not verified".
That is honest and expected. Also, the D3 match rate is computed over all months, later ones included, so a fill
decision can flip later. That gives a restatement, not look-ahead into the value.

N6. card 4 R1 charges an exit cost on the last data day (holdout.card4_r1: `P.shift(-1).fillna(0)`). When its window is
open at the end of the data, the latest month is understated by one exit cost, and the weekly "this week" is overstated
by the cut run's exit cost. The amounts are tiny. The next run restates the monthly line.

N7. Every line adds interest on cash, the watch-list rules too (site v4 convention). A rule that held nothing shows
"+0.3%". Consider a footnote on the On watch page.

N8. Status cosmetics: the headline says "PASS - new months recorded" even when nothing was added (live.status_text,
already there before), and the line "Earning months 2026-10..2026-09" appears when the decision month is before the
first live month.

N9. Mobile nav (390 px): the nav scrolls sideways with its scrollbar hidden, so "Situations" shows as "Situat". Add a
fade at the right edge or wrap it. No page scrolls sideways (scrollWidth = viewport at 390 and 1280). No console errors
on book, watch, trend or index in either build (A: as today's workflow would build it, live ledger only; B: with returns,
lines, health and week files).

N10. Licensed values: none found. Live lines, week.json and health.json use the free ETF path for the 14 markets (the
"Site v4" addendum). rules_detail stays masked (mask_msci). Nothing from LSEG or Bloomberg is read in the cloud. The
monitor's data enter only as D.monitor, and no strategy page reads it (independence rule kept).

N11. Workflows. The drafts use only FRED_API_KEY and GITHUB_TOKEN. They have contents: write and actions: write (needed
for dispatch). Concurrency groups are gm-live, gm-week and gm-site, all without cancel-in-progress. The push of
returns.csv is checked append-only and verified with retry plus ls-remote. The weekly force-push has no check, which is
acceptable for estimates. There is no dispatch loop: gm_site pushes only to gm-site, and token pushes do not start
workflows. Cron times are 4th and 10th 22:17 UTC and Saturdays 13:41 UTC (see S9). With the drafts OFF, the
2026-12-10 and 2027-01-04 runs are exactly today's live.py. The only change is that a dispatch publishes site v5 (M1).
With the drafts ON, the first run writes returns.csv for 2026-10..the decision month, recomputes the positions months
exactly as live.py does, and fails closed: an error skips the Record step.

N12. If the previous returns.csv cannot be cloned, record.py starts a fresh file. The Record step's append-only check
then refuses the push, and status says LEDGER PUSH FAILED. This is safe. If the gm-live-week clone fails, the week's
history is lost, a small risk.

## D3 referee ruling (TESTING_PROTOCOL 7.14 item 6)

Ruling: APPROVED for the live record, market-months from 2026-12 on, with the S5 guard registered before the first fill
and S4 recommended.

- (a) The rule was written before the affected result existed. gm-live-record holds positions through decision 2026-11
  and no returns.csv. A fill at month 2026-12 or later changes only R from 2026-12, so it affects only decisions from
  2026-12 and earning months from 2026-12. None of these exists. The frozen record and both gates end 2026-09 and are
  untouched. My run shows "no month to fill" on the real store.
- (b) Reviewed by a referee who did not propose it (this check). The old result is printed beside the new one, for the
  book's latest month as registered; S4 extends it to all lines.
- (c) The session lead proposed it and did not approve it.
- (d) The count is printed. It should read 7, not 6 (S8).
- The user's yes is not required. D3 changes no deciding verdict, no pass mark and no locked data: the live free store
  is not under any lock, and LOCK_CARD_v1 and the freeze record are untouched. It is a data repair, and its effect on
  history was seen (R18 in gm_repairs_v2: book design 1.439 to 1.446, holdout 0.3734 to 0.3781). That is why it is
  counted, and why it is limited to months that do not exist yet.

## Tests

`python3 tests/run_tests.py` on main 019ce96: 1 FAILED (M2; everything else ok, including tests/gm_record_smoke.py).

## Tokens used

About 170k (one checker agent, Opus).

## In plain words

The new monthly record of the ten strategy lines works. It reproduces the frozen history, it never rewrites a past row,
and it marks doubtful months "held, not verified" and does not drop them. Four things must be fixed before it is
switched on:
1. Two pages of the market monitor would wrongly say "being built", because the two teams named the page files
   differently.
2. One site test now fails.
3. The Saturday estimate is shown without saying how little of the portfolio it actually covers (often under a third).
4. When a monthly check fails, the site could still show the unchecked new holdings.

The UK interest-rate replacement must be registered before January. The new rule for filling missing commodity prices
is approved for months from December 2026 on.

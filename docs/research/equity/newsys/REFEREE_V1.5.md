# Referee's note on the proposal for registration v1.5

Figure composites (OPEN-F), sector drivers of the hard-technology desk (OPEN-S), judgment in detail, and the
clean-window test T008. Proposal: docs/research/equity/newsys/PROPOSAL_V1.5_FIGURES_DRIVERS_JUDGMENT_2026-12-25.md at
commit 5fe6962a9935. Referee: an independent agent (claude-fable-5-2), working alone, 2026-12-25.

Read: the proposal; SYSTEM_REGISTRATION_v1.md sections 0 to 13, 16.6 to 16.10, 17, 18, 19; CHANGES.md; the pilot's
registration, result, score sheet and as-run note; COVER_STATUS.md; the three briefs; screens/ver.py, qs/extract.py,
qs/pit.py, tools/equity/judge/pilot.py, macro/forecasts/ai.py, tools/equity/desk_cover/cover.py. No web. No model was
called. Every simulation is on invented scores. Nothing was committed or pushed.

## 1. Ruling

APPROVED WITH CORRECTIONS M1 to M16.

The three composites and the two weighted sector drivers stand as proposed, made exact. The judgment rules stand with
five changes that matter: the decoy (M1, M2), what a decoy flag does (M3), the limits on carrying (M4), the 80% rule
(M5, M6) and the window of T008 (M12). The text to register is part 7. It replaces sections 2 to 10 of the proposal.

## 2. Corrections, each with its reason

- M1. The decoy carries the donor's WHOLE pack (figures and report excerpts) under the true company's header, and the
  judge's brief gets one rule: the file is the evidence. Reason: with the donor's figures and no text, the file says
  nothing on dominance or management, so a careful judge falls back on the name, which the brief allows. On invented
  scores (6.2) such a judge is flagged in 23% of single looks at 20 decoys, 16% at 40 and 8% at 80, and in 38% of
  records within three years when read every month. Where the name tells more than six lines of figures do, it is
  flagged in half of all looks and in 85% of records.
- M2. The decoys are read when they first number 20, 40 and 80, then at every further 40, and never in between. The
  flag needs two things: a minus b above 0.2, and the lower end of the 90% interval of a minus b above zero. Reason:
  the difference of two rank correlations on 20 pairs has a standard error near 0.3, and a look every month
  multiplies the chances.
- M3. A flag moves no weight and changes no status. Reason: sections 8 and 17.8 allow no demotion outside the yearly
  rule, and 17.5 already measures the judge against the name-only shadow with a margin of zero. Section 9's words
  "treated as a name-only signal" get an exact meaning in 22.19.
- M4. Carrying: an output is used for at most six scans (its own and five more), for every seat. An output for an
  earlier pack stands in for at most three scans. Reason: as proposed, a judge's output could stand for 15 scans (the
  460 days of the 10-K rule) for a company that stops filing, with a "today" 15 months old; a name-only output stood
  for 12; an output for an earlier pack for 6.
- M5. Rounds: seats in a fixed order; inside a seat the companies in an order that does not know size; a round closes
  when the scan's ledger rows are written, at the latest 10 days after the scan day; an output made later is never
  used for that scan. Reason: the first live round has about 500 calls against a cap of 400, so it stops part way.
  Without a closing time a scan's signal could change during the month. Done largest first, a round at the 80% line
  would cover 87% of the larger half of the desk and 46% of the smaller half (6.3).
- M6. The 80% rule gets a second test: at least half of the companies in each half of the desk by market value have
  a value. The manifest prints the cover by half. Reason: packs lean to large companies. Of the 42 largest, 2 have
  none; of the other 133, about 27.
- M7. Business chances: two lines in every pack, asked separately. The margin chance is asked only when the table
  shows the margin of the quarter a year before the next one. A report's period may end up to 6 days after the
  table's newest quarter. The three packs of a company carry the same lines, and the name pack names the newest
  quarter. Reason: the brief said "that earlier quarter is in the table", which is not always so (the pilot could
  score the margin for 35 of 40). The name-only brief asked about "the first quarter the company reports after
  today", which is another quarter than the judge's once an output is carried. Judge and shadows must answer the same
  questions, or 17.5 compares unlike things.
- M8. Quotes are checked for runs on a full pack only: judge, second judge, decoys. The brief states the minimum of
  4 words. A fixed table of plain characters is applied to the pack when it is built and to the quote when it is
  checked. One code fence around the JSON object is allowed, as macro/forecasts/ai.py allows it. A chance that was
  not asked is not read. Reason: the 4-word rule was in the script and not in the brief, so a true quote of three
  words would have voided a score. Typographic apostrophes and dashes are the likeliest way to lose a true quote.
- M9. The figures pack exists exactly where the full pack exists. The name-only shadow's scores and business
  chances count as its outputs only for companies with a full pack; its p_beat for every desk company. Reason: 17.5
  builds three plain books from "that shadow's own outputs", and the proposal did not say for which companies a
  shadow gives one. Without this the name-only book is drawn from 175 companies and the judge's from 146, and the
  difference between them is partly about the 29 companies the judge never saw. This fills a word of 17.5. It does
  not change its rule.
- M10. Sector drivers made exact: the entry filed last before the scan day counts; the same tag at both dates; in the
  two-part forms the current part must be on file and a missing non-current part counts as zero; the ledger keeps
  the form used; a signal cannot be computed when fewer than 90% of the files were read or fewer than a quarter of
  the desk has a value. Reason: each point was open, and the cover counts quoted depend on two of them.
- M11. Figure composites: capital spending against sales (c01) is recorded as F6, so that each of the engine's 18
  forms has one entry; equal values get the mean rank; fewer than two values give 0; the registered text lists every
  pilot figure that had been seen. Reason: the registration keeps every rule with its opposite, and c01 was in no
  entry. For what had been seen, see part 3, points 1 and 2.
- M12. T008: the window runs to the scan of 2026-12-31, not 2026-11-30; it gets its own plain definition of return
  and excess; 20 decoys; the J score is also shown after the figure composites are taken out; fixed opening
  sentences; outputs sealed encrypted before the scoring run; no line for fewer than 20 companies; after its report
  has been read, a change to sections 20 to 22 or to a frozen text counts. Reason: 6.6.
- M13. Rehearsal: its 12 companies come from a hash order; it prints counts only; it includes 2 decoys, prints
  tokens per call and asks the model once what day it is; the texts are frozen before T008 and before the first
  live round; a correction that changes what a score or a chance means is not a fault of form. Reason: "at most 12
  packs" left open which packs, and "faults of form" had no limit. The date probe: see 6.4.
- M14. Texts: the system text said "no access to files" while the brief speaks of a "company file"; the name-only
  brief gave no rule for a company the model hardly knows, and the desk has many small ones. Corrected texts: annex A.
- M15. Said plainly in the registered text: the price line was dropped with the pilot's result known (22.25); J7 and
  the judge's p_beat were fixed on 24 December with the pilot's name-only results known (22.26). The untrue
  statements of part 3 are not carried over.
- M16. Deadline: sections 20 to 23 and the row in CHANGES.md must be on origin/main before the desk's first live scan
  (planned 2026-12-31). Later, closing OPEN-F and OPEN-S is a counted change (section 12).

## 3. Statements in the proposal that are not true, with the true ones

1. Section 0: "No return of the desk's companies has been computed under any definition proposed below." Not so for
   single forms. The pilot's score sheet (pilot/SCORES.md, part C) sets plain figures of the 40 largest desk
   companies against their return in the window. One of them is the price against its 12-month high, which is p03
   itself: -0.44. Another is net profit against market value, the idea of ep: +0.57. True: no composite of section
   2 and no sector driver has been set against a return.
2. Section 0 names two of those figures and leaves out five: the price against its high -0.44, price to sales -0.34,
   a return on capital +0.22 (the pilot's own form), gross margin +0.15, size +0.06. It gives the 12-month price
   change as -0.67. That is its link with the yes/no outcome "beat the median". Against the return itself it was
   -0.76.
3. Section 4: "the judges' scores leaned on past price moves". The score sheet says the opposite of the scores. The
   four-score totals ran AGAINST the 12-month price change (-0.41 to -0.55). The return chances ran with it (+0.17 to
   +0.43).
4. Section 4: "nothing in it changes unless the company files something". Three things can change a pack without a
   filing by the company: its ticker in the panel, its name in the SEC's record, its SEC industry code. Time alone
   can end a pack (460 days). For a 10-K filed very late, time can also empty the 'Other' line: screens/kan.py drops
   accounts whose year end is more than 640 days back.
5. Section 3: "The plan of 23 December named two before any desk figure existed." The plan was committed with the
   pilot's result (commit 989f3be). True: the pilot computed nothing on stocks of goods or orders.
6. Section 1, table: "(fcfm, opm: all)". At the scan of 2026-11-30 fcfm has a value for 163 of 164 companies.
7. Section 3: "S2 for about 129 and 122". These are upper bounds. The cover check counted a company whose only line
   is the current part of deferred revenue, and it did not test that sales exist at both dates.
8. Section 1, the four rows on report text (annual report within 460 days, quarterly report after it, business
   section of 800 words, words per pack): the status copy given to me (run 51725796803) does not hold them. I could
   not check them. They agree in size with the pilot's packs (32 of 40 at about 4,260 words).
9. Section 10: "T008 about 2.0 million tokens". That holds only if the models spend almost nothing on their own
   reasoning. My arithmetic gives 2.3 to 3.0 million (6.7).
10. Section 0: "technology the weakest sector" of the forward purchase study. In the study's table technology
   (+1.84% a year, t 0.92) is the third weakest of the eight sectors printed. Financials (+0.82%) and utilities
   (-1.20%) are weaker. The study's own result note has the same loose sentence. It bears on nothing here.

Checked and found true: the cover table's other rows against COVER_STATUS.md; that the Triage facts store keeps
inventory, receivables, deferred revenue and research spending from annual reports only and RPO not at all
(qs/extract.py: these concepts are outside QUARTERLY_KEEP); that p03 is the engine's only momentum form; that the
proposal accounts for all 18 forms of MEAS (c01 is named as dropped and sits in no entry: M11); that facts are cut
strictly before the scan day (qs/pit.py); that the macro monitor's runs are made with an empty tool list, no servers,
a new folder and a new home.

## 4. Answers to the seven questions

1. Hindsight. No choice is bent toward a result the lead had seen (table in 6.1). The forms of the composites are the
   plain assignment of all 18 forms. Momentum on p03 alone is forced by section 4, and it goes against the one
   figure the lead had seen for p03 itself (-0.44). The two sector drivers were named in the plan; only counts were
   seen. Dropping the price line is the one choice made because of a seen result. It is a sound choice for reasons
   that stand without the pilot, and the registered text says so (22.25). Two things I changed because the neutral
   choice was another: T008 ended at 2026-11-30, the window the lead already knew, where the brief asks for six
   months (M12); and the proposal's section 0 did not list all it had seen (part 3).
2. Changes to what is registered. Sections 2 and 3 fill OPEN-F and OPEN-S. Sections 4 to 7 fill what sections 4 and 9
   left open. Five places touch words already registered: "monthly" for the shadows (22.13), the decoy sentence of
   section 9 (22.19), equal values of level signals in section 6 (20.7), "cannot be computed" in section 5 (22.15,
   21.7), and "that shadow's own outputs" in 17.5 (22.16). All five are made exact before any output of the kind
   exists. None counts under section 12. The count stays 1, on the condition of M16 (part 5).
3. The decoy. It is a fair reading of section 9's words. Its flag is not safe against a careful judge (6.2). M1 to M3
   replace it.
4. Carrying. Acceptable. A fixed model given the same pack again adds only noise, so "monthly" is met by a value at
   every monthly scan. It needs limits (M4), and the name pack must change when the question changes (M7).
5. The 80% rule is sound once the order of calls does not know size and the size-half test is added (M5, M6). The
   next-quarter form is sound, and better than the pilot's "newest quarter reported by mid-December", which could
   lie one or two quarters ahead. It needs M7. One limit stays and is said in 22.26: a press release before the 10-Q.
6. T008. Worth its cost as a description and as the one full-scale rehearsal before live use. It decides nothing, so
   it can also wait without harm: the live record measures the same things from its first month. It can mislead in
   six ways (6.6); M12 answers each. No cheaper design keeps the desk-wide lines (6.7).
7. Leaks. In the pack I found none of a later return and none of the answer to a business chance, once M7's rule
   holds. The date is given in the brief on purpose. Three notes are in 6.4. In the briefs nothing gives an answer
   away. Faults of form: M7, M8, M14.

## 5. Does any of it count under section 12?

No. The running count stays 1.
- OPEN-F and OPEN-S are closed before any live month of the desk. Neither touches a purchase signal. Section 12
  counts a closing only after a live month, or after the study's report where the item touches purchases.
- No registered definition is changed after a result of its own kind. No judge has run from a workflow. No decoy,
  no shadow output and no level signal of the desk exists. The five places of answer 2 are fills.
- No family weight, no rule of the combiner and no portfolio rule is changed. 20.7 fills the combiner's silence on
  equal values of a level signal.
- 22.16 says for which companies a shadow gives an output. The proposal left that open, and 17.5 reads whatever is
  chosen, so some choice had to be made; either choice fills the same word. It belongs to the seats of section 9.
  The text and the rule of 17.5 stay as they are. If it were read as a change to section 17 it would count under
  18.8. I rule that it is not one.
- What had been seen is listed in the row for CHANGES.md. The user's yes is not needed: no reading rule and no locked
  data change. She is told.
- Condition (M16): on origin/main before the desk's first live scan. After T008's report has been read, every later
  change to sections 20 to 22 counts (23.10).

## 6. What I tested

### 6.1 Hindsight: what a neutral person would have chosen

| Choice | What the lead had seen that bears on it | Bent? | A neutral person |
|---|---|---|---|
| Forms of F1, F2, F3 | pilot, 40 largest, July to November: net profit against market value +0.57, p03 -0.44, 12-month change -0.76; reference book: book to price wrong sign | No. All 18 forms placed by idea, equal weight. Two forms kept against the results seen | the same lists |
| Momentum on p03 alone, high is good | p03 itself at -0.44 in the window | No. It goes against the result. Section 4 allows no new form | the same |
| S1 and S2 weighted | counts only; the plan named both on 23 December | No | the same two. Falling back on deferred revenue is a choice for cover (62 companies become 129) |
| No price line in the pack | the pilot: return chances ran with past winners and were wrong-way | Made because of the result, and said. The whole line went, with the rank that had done best | drop it: a pack must change only with filings, and figures already hold the price ideas |
| J7 on Sonnet's name-only p_beat; the judge's p_beat recorded | name-only after the cut-off: Sonnet +0.13, Opus -0.06; judges' return chances wrong-way | Fixed in v1 on 24 December with these known. In line with them. Not reopened here; said in 22.26 | "name-only prior" read as the name-only seat's return chance, which is what the pilot's probe asked |
| T008 ends 2026-11-30 | the pilot's results to that day | The window the lead knew | six months, as the brief asks: 2026-12-31 |
| Business chance on the next quarter | nothing | No | the same |
| 80%, 0.6, 5%, the limits on carrying | nothing | No result bears on them | numbers of the same size |

### 6.2 The decoy flag (scratch: decoy_sim.py, decoy_sim_fixed.txt, decoy_sim_monthly.txt)

Invented scores. A company has a quality as a judge sees it with its whole pack, a name knowledge and figures; the
last two are noisy copies of the first (0.8 each unless said). Four scores of 1 to 5, total 4 to 20. Two runs on one
pack agree at 0.94, as in the pilot. On a decoy the judge's base is w times the true company's name knowledge plus
(1 - w) times the donor's file. 146 companies with a pack. 2,000 records for single looks, 400 for the monthly
readings (8 decoys in the first round, 4 in each later one).

The proposal's decoy (donor's figures, no text) with the proposal's reading (a minus b above 0.2):

| Judge | one look at 20 / 40 / 80 decoys | read every month: flagged within 1 / 2 / 3 years |
|---|---|---|
| (a) follows the pack | 0% / 0% / 0% | 0% / 0% / 0% |
| (b) follows the name | 100% / 100% / 100% | 100% / 100% / 100% |
| (c) half way, on its own packs too | 38% / 33% / 30% | 55% / 65% / 66% |
| careful: reads its own packs, half way on a decoy | 23% / 16% / 8% | 36% / 38% / 38% |
| the same, where the name tells more than the figures (0.9 against 0.6) | 50% / 49% / 49% | 72% / 82% / 85% |
| the same, where the figures tell more (0.6 against 0.9) | 9% / 3% / 0% | 10% / 10% / 10% |
| three quarters name | 95% / 99% / 100% | 100% / 100% / 100% |

So (a) is safe and (b) is caught. The trouble is the middle. A figures-only decoy leaves a careful judge half way by
design, and then the flag is close to a coin that is tossed every month. It also cannot tell "follows the name" from
"knows the company better than six lines of figures show".

The whole-pack decoy with the reading of M2 (interval, fixed counts):

| Judge | one look at 20 / 40 / 80 decoys | flagged within 1 / 2 / 3 years |
|---|---|---|
| reads the file | 0% / 0% / 0% | 0% / 0% / 0% |
| careful on its own packs, half way on a decoy | 2% / 1% / 0% | 1% / 2% / 2% |
| the same, where the name tells much (0.9) | 3% / 2% / 1% | 5% / 6% / 6% |
| half way on its own packs too | 4% / 5% / 3% | 10% / 11% / 11% |
| three quarters name | 73% / 96% / 100% | 97% / 100% / 100% |
| follows the name | 100% / 100% / 100% | 100% / 100% / 100% |

The interval alone, on the proposal's decoy, is not enough: the careful judge falls to 6% a look and 13% within three
years, but where the name tells more than the figures it is still flagged in 57% of records within three years.
Limits: invented scores; no decoy has been judged; how a real model weighs a name against a file that describes
another company is not known. That is why M3 matters most: a flag must move nothing.

### 6.3 The 80% rule and the carrying rule (scratch: cover_stale_calc.py, cover_stale_calc.txt)

- Lopsided cover. 80% of 146 packs is 117 companies, 67% of the desk. Packs are about 77 of 88 in the larger half
  and 69 of 87 in the smaller half. If calls ran largest first and stopped at the 80% line: 87% of the larger half
  and 46% of the smaller half. In an order that does not know size: 70% and 64%. The first live round has about 500
  calls and the cap is 400, so a stop part way is the normal case in round one. Hence M5 and M6.
- Stale outputs. As proposed: 15 scans for a judge's output on an unchanged pack (bounded only by the 460 days), 12
  for name-only, 6 for an output of an earlier pack. A pack changes about every 3 scans, so limits of 6 and 3 bind
  only for a company that misses a report. Hence M4.
- A third case: without a closing time, a signal that "cannot be computed" on day 3 could become computable on day
  20 and change the scan's book during the month. Hence the closing time of M5.

### 6.4 The pack

- Changes without a filing: part 3, point 4. Harmless, now said (22.6).
- Answer to a business chance: the rule of the proposal (no chance when a report is newer than the table) closes the
  leak the pilot had. It needs the 6-day allowance, or a company whose year has 52 weeks could be shut out by a
  difference of days. The margin chance needs its own test (M7).
- Strictly before the scan day: the proposal says so, and the facts store does so. The cover tool's text part takes
  filings "on or before" the scan day. That is how the pilot got one pack whose text was a quarter ahead of its
  table. The pack builder must use "before" for filings and facts alike (22.2).
- A press release can tell the next quarter's results before the 10-Q is filed. The judge cannot know it, so nothing
  leaks; the chance is then about a quarter the market already knows. In T008 a model may remember such a release
  from before the stand. That is allowed knowledge, and it lifts name-only and judge alike. Said in 22.26; T008
  prints the name-only runs' business chances for this reason.
- Later return: nothing in the pack carries it. For the rebuilt packs of T008 the name on the day and the ticker of
  the scan's own panel file matter; the proposal has both.
- The date. The pack holds no scan day, and the brief gives "today" on purpose. One thing I could not check without
  a model call: whether the command line tool itself tells the model the real date. In live rounds that is harmless.
  In T008 it would tell the model that it is asked to stand six months back. It could not tell it what happened
  since. The rehearsal now asks once (22.21), and T008's report says what it found.
- Side note, outside the ruling: the pilot's forecast files are in the public repository in clear
  (docs/research/equity/newsys/pilot/forecasts: 40 named companies with scores and chances). T008's outputs must not
  follow them there (22.23).

### 6.5 The briefs

A model can follow them in one reply without tools: one JSON object, four copied quotes from about 4,000 words, three
numbers. Faults found, all corrected in annex A:
- the 4-word minimum for a quote was missing from the brief;
- "(that earlier quarter is in the table)" is not always true;
- one line "Business chances: not asked" for two chances that fail for different reasons;
- no rule for a file that does not fit its name, which is exactly what a decoy is;
- name-only: "the first quarter the company reports after today" names no quarter; no rule for a little-known
  company; the file was said to hold "nothing else" than name, ticker and group;
- system text: "no access to files" beside "company file".
A stock-return chance can draw a line of caution outside the JSON object from some models. The system text forbids
it, and an invalid run is made again. The rehearsal shows the rate.
Not changed: the example object with 3 and 0.5. It may pull replies to the middle. I leave it: a wrong form costs
more than a pull. T008's report prints the share of scores equal to 3 and of chances equal to 0.5, so that a pull can
be seen (23.7 a).

### 6.6 T008: can it mislead, and can each number be computed?

It can mislead in six ways. (1) One half-year in which the sector fell: a score that leans to steady companies looks
like skill. (2) The briefs grew out of 40 of its companies and five of its six months. (3) About 60 numbers with
an interval: some intervals leave zero out by chance. (4) Judge minus figures-only shadow mixes the text with the
model (Opus against Sonnet). (5) A memory check on p_beat says nothing certain either way. (6) The J score may only
repeat the figure composites. M12 answers them: fixed opening sentences, the 40 shown apart, the J score after the
composites are taken out, and the name-only business chances printed.

Computable from what the runner has: runs, quotes, tokens (the tool's records); agreement; business chances (the
facts store keeps quarterly sales and operating income); returns (the panel's return files, two periods a month).
Not computable as written: "excess over their size-matched line (17.2)" and "the three plain books (17.4)". 17.2
leaves a company without a return to OPEN-L, which is open, and both are month-by-month rules for a live desk. 23.5
gives T008 its own plain form. With the window to 2026-12-31 the scoring run waits until that scan's return periods
are on file.

### 6.7 Cost

- Per judge call: about 4,260 words of pack and 880 tokens of brief, about 6,700 tokens in; about 350 out; plus the
  model's own reasoning at effort medium, which nobody has measured. I assume 500 to 2,000 tokens on a full pack and
  300 to 1,000 on a figures or name pack.
- T008, 691 calls (146 judge, 20 whole-pack decoys, 29 second judge, 146 figures only, 175 name only twice): 2.0
  million tokens with no reasoning, 2.3 to 3.0 million with it. Of that about 0.15 million are the decoys of M1.
- First live round, about 500 calls: 1.75 million with no reasoning, 1.9 to 2.4 million with it (the proposal: 1.7).
  Later rounds, about 170 calls: 0.6 million, and 0.7 to 0.85 million with reasoning (the proposal: 0.5).
- A cheaper design that loses nothing that matters: I found none. The saving is already in the carrying. The second
  judge could be left out of T008 (about 0.2 million; the pilot measured that agreement on 40 companies). I leave it
  in: the drift watch should run once at scale before it runs live.
- The rehearsal prints tokens per call. The estimate is restated from that before T008 runs (23.11).
- If tokens are short in early January, the first live round goes first. T008 loses nothing by waiting some weeks:
  its stand and its window are fixed, and nothing waits for its report.
- I cannot see my own token use.

## 7. The text to register

Paste sections 20 to 23 at the end of docs/research/equity/newsys/SYSTEM_REGISTRATION_v1.md. Three small edits go
with them:
- the title line becomes "# Desks: system registration v1.5 (2026-12-25)";
- in the table of section 13, OPEN-F becomes "closed in v1.5: section 20" and OPEN-S becomes "closed in v1.5:
  section 21";
- in the same table OPEN-L gains two needs: "the time at which a scan's ledger rows are written (22.11); the
  encrypted store of seat outputs (22.23)".
The three texts of annex A replace desks/briefs/judge_v1.md, name_v1.md and system_v1.txt. The registered text
names the referee's simulation: copy decoy_sim.py, its three outputs, cover_stale_calc.py and its output from
/tmp/v15_referee/scratch to docs/research/equity/newsys/sim/referee_v15/, as was done for v1.4.

----- start of the text to paste -----

## 20. Figure composites (v1.5, 2026-12-25; closes OPEN-F)

Referee's note: REFEREE_V1.5.md (approved with corrections M1 to M16). Running count of changes after a result: 1,
unchanged.

20.1 Source. The forms are those of screens/ver.py at engine ver-live-1.1.0 (MEAS, account_measures, value_of). They
are computed for the desk's companies at the scan as the live screens compute them: accounts as filed before the scan
day, market value and price of the scan. No form is written for the desk.

20.2 F1, value. Four forms. High is good for each. ey: operating earnings against the whole value of the company.
fcfy: free cash flow against market value. ep: net profit against market value. bp: book value against market value.

20.3 F2, quality. Seven forms. High is good for three: roc (return on capital), fcfm (free cash flow against sales),
opm (operating margin). Low is good for four: s01 (loss years in the last ten), s02 (swings of the operating margin
over ten years), b01 (net debt against a year's cash earnings), c04q (share count against three years ago).

20.4 F3, momentum. One form. High is good. p03: the price against its 12-month high. It is the only momentum form the
engine has. The 12-month price change is in the panel, but it is not a form of the engine, and section 4 allows no
new form at the start. Said plainly: a third of the figures weight rests on this one price ratio.

20.5 A form's x. The form is ranked among the desk's companies that have a value for it at the scan, the lowest value
first. Equal values get the mean of the ranks they cover. r = (rank - 1) / (n - 1). x = 2r - 1. Where low is good,
the sign of x is turned. With fewer than two values, or with all values equal, every x is 0.

20.6 A composite's value. It is the mean of x over those forms of the composite that the company has. The company
must have at least half of the forms: 2 of 4 for F1, 4 of 7 for F2, 1 of 1 for F3. Otherwise it has no value. The
composite is then a level signal of section 6: it is ranked again among the companies that have a value, and a
company without a value gets 0 there.

20.7 Equal values. For every level signal of sections 20 to 22, equal values get the mean of the ranks they cover, as
16.4 says for counts. Section 6 did not say.

20.8 Status. F1, F2 and F3 are weighted. They share the figures weight equally (section 5). The opposite of each is
recorded. Recorded at weight zero, each with its opposite: F4 growth (gr3, sg, g02, dopm; high is good; at least 2 of
the 4), F5 size (size; high), F6 capital spending against sales (c01; high). So each of the engine's 18 forms sits in
exactly one entry. The live screens' match scores stay recorded (section 4).

20.9 Registry. The entries go into desks/registry.json, with the sha256 of screens/ver.py, before the desk's first
live scan. A changed list of forms, a changed direction or a changed form of the engine is a new id (section 4).

20.10 What had been seen when this was written. The judgment pilot set plain figures of the 40 largest desk
companies against the stock's return from 30 June to 30 November 2026. The rank correlations were: net profit
against market value +0.57; the price against its 12-month high -0.44; the 12-month price change -0.76; price to
sales -0.34; gross margin +0.15; size +0.06. A return on capital, in the pilot's own form and not the engine's, had
+0.22. From the reference book on WRDS, 2010 to 2025, whole market: book to price had the wrong sign. The replay of
the live screens over eight quarter-ends. The counts of 20.11. Not seen: any of the three composites set against a
return.

20.11 Cover at the two scans counted (2026-06-30 and 2026-11-30; counts only). F1: 175 of 175 and 164 of 164
companies. F2: 168 and 159. F3: 175 and 164.

20.12 Said plainly. The lists were not picked on those results. Every form of the engine went to the idea it belongs
to, at equal weight. Two forms stayed in although the results seen spoke against them: the price against its high,
and book to price.

20.13 Limits. ey has no value where market value plus net debt is zero or less. b01 has no value where cash earnings
are zero or less, so a loss maker is not ranked on its debt. A company with four to six quality forms is averaged
over fewer forms than a company with all seven.

## 21. Sector drivers of the hard-technology desk (v1.5, 2026-12-25; closes OPEN-S)

21.1 Source and cut. Balance-sheet lines come from the SEC's company-facts file of each desk company, fetched at the
run. Only entries filed before the scan day count. Where the same line for the same date was filed more than once
before the scan day, the entry filed last counts. Only values in US dollars are read. Quarter sales are read as the
pack's quarterly table reads them (22.3).

21.2 Dates. q is the company's newest quarter-end with quarter sales that lies no more than 200 days before the scan
day. y is the quarter-end with quarter sales nearest to 365 days before q. It must lie within 10 days of that. A
balance-sheet value "at q" or "at y" is the value dated within 6 days of that quarter-end. A company without q or y
has no value.

21.3 S1, stocks of goods against sales. Weighted. LOW is good: stocks of goods falling against sales. The opposite is
recorded. The line is the first of these tags that has a value at q: InventoryNet, InventoryGross (us-gaap),
Inventories, CurrentInventories (ifrs-full). The same tag is read at y. S1 = (stocks at q / sales of the quarter
ending at q) divided by (stocks at y / sales of the quarter ending at y). All four numbers must be above zero.

21.4 S2, order book against sales. Weighted. HIGH is good: orders growing against sales. The opposite is recorded.
B is the first of these five forms that is above zero at q and at y:
1. RevenueRemainingPerformanceObligation (orders still to deliver);
2. ContractWithCustomerLiability;
3. ContractWithCustomerLiabilityCurrent plus ContractWithCustomerLiabilityNoncurrent;
4. DeferredRevenue;
5. DeferredRevenueCurrent plus DeferredRevenueNoncurrent.
In forms 3 and 5 the current part must be on file at the date. A non-current part that is not on file at that date
counts as zero. The same form is used at both dates. S2 = (B at q / sales of the quarter ending at q) divided by
(B at y / sales of the quarter ending at y). Both sales must be above zero. The ledger keeps which form each company
used.

21.5 Recorded at weight zero, each with its opposite.
- S3, gross margin: gross profit over sales for the quarter ending at q, minus the same for the quarter ending at y.
  Tag GrossProfit (us-gaap or ifrs-full). High is good.
- S4, capital spending against sales: capital spending of the four quarters ending at q over the sales of the same
  four quarters, divided by the same for the four quarters ending at y. The first of these tags with a value:
  PaymentsToAcquirePropertyPlantAndEquipment, PaymentsToAcquireProductiveAssets (us-gaap),
  PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities (ifrs-full). Low is good.
- S5, receivables against sales: as S1, with the first of AccountsReceivableNetCurrent, ReceivablesNetCurrent
  (us-gaap), TradeAndOtherCurrentReceivables, CurrentTradeReceivables (ifrs-full). Low is good.

21.6 Signals. S1 to S5 are level signals of section 6. A company without a value gets 0 there. S1 and S2 share the
sector drivers' weight equally (section 5).

21.7 When an S signal cannot be computed. At a scan where the company-facts files of fewer than 90% of the desk's
companies could be read, or where fewer than a quarter of the desk's companies have a value for the signal, the
signal cannot be computed. Section 5 then applies: its weight passes to the other weighted S signal, and with none
to figures. The manifest says so.

21.8 Cover at the two scans counted (counts only). S1: 161 of 175 and 157 of 164 companies. S2: at most 129 and 122
(orders still to deliver 62 and 59, deferred revenue 67 and 63). The count for S2 did not test that sales exist at
both dates.

21.9 What had been seen. Counts only: no figure of any company's stocks of goods, orders or deferred revenue. The
plan of 23 December named "stock-building against sales, order trends" for this desk. It was written with the
pilot's result known. The pilot computed nothing on stocks of goods or orders. The exact forms and the two
directions are fixed here. They are starting beliefs, not findings.

21.10 Limits, said plainly. Orders still to deliver are not the whole order book: many companies leave out contracts
of a year or less. Deferred revenue is money taken before delivery, mostly for service contracts. It is a weaker
stand-in, and the two are ranked together. Both signals set one quarter against the same quarter a year earlier, so
one odd quarter moves them. A value stays until the company files again, and it falls away 200 days after q. No
history is used now. A walk-forward study of S1 and S2 on WRDS may be registered later (section 10).

## 22. Judgment in detail (v1.5, 2026-12-25)

22.1 Standing. This section fills what sections 4 and 9 left open for the judgment family. It was written before any
judge ran from a workflow and before any decoy or shadow output existed.

22.2 Packs (script). For each desk company and scan a script builds up to three packs from the SEC's files: full,
figures and name. Only filings and facts filed before the scan day are used, for the reports and for the accounts
alike. A pack holds no price, no market value, no return, no rank against other companies and no scan day. A pack's
identity is the sha256 of its text.

22.3 The parts of a pack.
- Header: the company's name as the SEC had it on the scan day (from the SEC's list of earlier names with their
  dates), its ticker in the panel at the scan, its industry group.
- Three lines. "Newest quarter in the accounts: ends D." Then "Sales chance: asked." or "Sales chance: not asked."
  Then "Margin chance: asked. The same quarter a year earlier ended D2." or "Margin chance: not asked."
- Figures as filed, under the headings 'Annual', 'Quarterly' and 'Other'. Annual: four fiscal years with sales,
  growth and operating margin. Quarterly: the last six quarters with quarter end, sales, growth on a year earlier
  and operating margin. Sales are the line the accounts use for the latest fiscal year. Quarter sales are
  three-month figures, or a cumulative figure minus the cumulative figure with the same start that ends a quarter
  earlier. Other: one line with gross margin (gross profit over sales for the last four quarters), return on
  capital, three-year sales growth, share count change, net debt to cash earnings and free cash flow margin (the
  engine's roc, gr3, c04q, b01 and fcfm). All of it comes from the accounts.
- Report excerpts, under the heading 'Report excerpts'. From the newest 10-K filed in the 460 days before the scan
  day: the opening of the business section (1,300 words), a competition excerpt (500), the opening of the risk
  factors (300), the opening of management's discussion (1,000). From the newest 10-Q filed after that 10-K: the
  opening of management's discussion (900). Each excerpt's heading names the form and the end of its period.
- Plain characters. When a pack is built, a fixed table turns typographic quotation marks, apostrophes, dashes and
  spaces into plain ones. The same table is applied to a quote when it is checked (22.10).
The full pack holds all four parts. The figures pack holds the header, the three lines and the figures. The name
pack holds the header and the three lines.

22.4 Companies without a full pack. There is no full pack and no figures pack when there is no such 10-K, when there
are no accounts, or when the business section found has fewer than 800 words. The company still has a name pack. Its
two chance lines then say "not asked". Without accounts its first line says "Newest quarter in the accounts: none."

22.5 When the chances are asked. The sales chance is asked when two things hold. The newest quarter of the table has
a growth figure. And it ends on or after the period end of every report excerpted, where a difference of up to 6
days counts as the same day. A report newer than the table would give the answer away. The margin chance is asked
when the same holds and the table has an operating margin for the quarter that ended three quarters before the
newest one (274 days earlier, within 10 days). The three packs of a company carry the same three lines.

22.6 What can change a pack. A filing by the company. A change of its ticker in the panel, of its name in the SEC's
record or of its SEC industry code. A correction in the SEC's own files. A new version of the pack builder: its
sha256 is in the manifest, and the change is logged in CHANGES.md. Nothing else. Passing time alone can end a pack
(the 460 days of 22.3). For a 10-K filed very late it can also empty the 'Other' line, because the engine drops
accounts whose year end is more than 640 days back.

22.7 Seats, models and texts. Judge: claude-opus-5-5. Second judge: claude-sonnet-5-5. Figures-only shadow and
name-only shadow: claude-sonnet-5-5. One call per company and seat: the brief, then the pack. {TODAY} in the brief
is the scan day of the round. Brief desks/briefs/judge_v1.md serves the judge, the second judge, the figures-only
shadow and the decoys. Brief desks/briefs/name_v1.md serves the name-only shadow. System text
desks/briefs/system_v1.txt serves every seat. Effort medium for every seat. The three texts are those of annex A of
the referee's note, frozen by 22.21.

22.8 Runs. A run is made by the Claude command line tool with an empty tool list, no servers, a new empty folder and
a new home, as macro/forecasts/ai.py does it. The tool's version is written into the manifest.

22.9 A valid run. Its start record lists no tools and no servers. It has exactly one assistant turn and no tool use.
It has no error. Its main model is the seat's model. The reply is exactly one JSON object; one code fence around the
object is allowed and nothing else. The object has the keys of the brief; other keys are not read. The four scores
are whole numbers from 1 to 5. p_beat, and each business chance the pack asks for, is a number from 0.02 to 0.98. A
business chance the pack does not ask for is not read. An output whose `outside` is not "none" is used like any
other; the manifest counts them. An invalid run is made again at most twice in the same round. A start record that
lists a tool or a server, or a main model other than the seat's, stops the round.

22.10 Quotes. They are checked for runs on a full pack: judge, second judge and decoys. A score counts only if its
quote is one stretch of 4 to 30 words found word for word under 'Report excerpts' of that pack. Runs of white space
count as one space, and the table of 22.3 is applied. Nothing else is changed. Otherwise that score is void. The
run's other scores and its chances stand. For a run on a figures pack or a name pack no quote is read. Said plainly:
the check shows that the words were copied from the report. It does not show that they support the score.

22.11 Rounds. There is one round per scan. Calls are made in this order of seats: judge, name-only shadow,
figures-only shadow, second judge, decoys. Inside a seat the companies come in the order of
sha256("order|" + scan + "|" + SEC number). That order does not know size. The round closes when the scan's ledger
rows are written. OPEN-L fixes that time. It is no later than 10 days after the scan day. An output made after the
close is never used for that scan. It can be in use from the next scan on.

22.12 Second judge. Of the full packs judged afresh in a round, the second judge gets those for which
sha256("second|" + scan + "|" + SEC number), read as a number, is divisible by 5.

22.13 Carrying. Every output is kept with its seat, its company, the sha256 of its pack and the scan of its round.
At scan t the output in use for a seat and a company is found in this order.
1. The newest valid output of that seat for the company's pack as it is at t, if it was made at t or at one of the
   five scans before t. The seat is the same when model, brief and system text are the same; the brief is compared
   before {TODAY} is filled in.
2. Otherwise the newest valid output of that seat for an earlier pack of the company, if it was made at one of the
   three scans before t.
3. Otherwise none.
The round of scan t calls a seat for every company that has a pack for that seat and no output by line 1. So an
output is used for at most six scans, and an output for an earlier pack stands in for at most three. This is what
"monthly" in section 9 means for the shadows: a value at every monthly scan, from a fresh call whenever the pack has
changed or six scans have passed. A fixed model given the same pack again adds only noise.

22.14 Signals. J1 to J4: the judge's scores for dominance, pricing, management and cycle. J5 and J6: the judge's
p_accel and p_margin. J7, the name-only prior: the name-only shadow's p_beat. All seven are weighted level signals.
High is good. The opposite of each is recorded. A company has a value for J1 to J4 when the judge's output in use
(22.13) has that score and the score is not void. It has a value for J5 or J6 when that output has the chance. It
has a value for J7 when the name-only shadow's output in use has p_beat. Recorded at weight zero: the judge's
p_beat; every output of the second judge; every output of the two shadows other than J7. A decoy's output is never a
signal and is never carried.

22.15 When a J signal can be computed. Two things must hold at the scan. First, at least 80% of the desk's companies
that have a full pack have a value for the signal (for J7: 80% of the desk's companies). Second, in each half of the
desk by market value at least half of the companies have a value. The halves follow the order of 17.1; the larger
half takes the odd company. Otherwise the signal cannot be computed at that scan, and section 5 applies: its weight
passes to the family's other weighted signals that can be computed, and a family with none passes it to figures. The
manifest prints, for each J signal, the number of companies with a value in each half and in each industry group.

22.16 The shadows' outputs. The figures-only shadow gives an output for every company with a figures pack. The
name-only shadow gives an output for every desk company. Its four scores and two business chances count as outputs
of the seat only for companies that have a full pack at that scan. Its p_beat counts for every desk company. So the
three plain books of 17.5 are built over the same companies. This fills what 17.5 calls "that shadow's own outputs".
It does not change the rule of 17.5.

22.17 Outcomes, by script. An output is scored once, however many scans it was in use.
- p_accel and p_margin are scored when the quarter after the pack's newest quarter is in accounts filed before a
  later scan day. Sales chance: yes when that quarter's growth on a year earlier is higher than the growth the pack
  showed for its newest quarter. Margin chance: yes when that quarter's operating margin is higher than the operating
  margin of the same quarter a year earlier, both as filed by then. If the quarter is not on file seven scans after
  the output's scan, the chance is unresolved, and it is counted as such.
- p_beat: yes when the stock's return over the six months after the output's scan is above the median of that
  scan's desk companies that have a return for all six months. A company without a return for all six is
  unresolved and counted. The judge's p_beat is recorded only.
- For each seat the yearly note prints the rank correlation of each chance with its outcome, and the Brier score
  (the mean squared miss of the chances) beside that of a constant at the rate that happened. These records move
  nothing.

22.18 Drift watch. At each round the status prints the rank correlation of the four-score total between judge and
second judge over the packs both have judged in the last six rounds, scores as replied. With fewer than 20 such
packs nothing is printed. Below 0.6 it is flagged. A flag moves nothing by itself.

22.19 Decoys. This makes the sentence of section 9 exact.
- What a decoy is. One extra call to the judge. The file is the donor's full pack with one change: the header is the
  true company's. Figures and report excerpts are the donor's. The quote rule of 22.10 applies to it.
- How many. In every round: 5% of the full packs judged afresh in the round, rounded up, and at least 4. Fewer only
  when fewer than twice that many companies are eligible.
- Which. Eligible are the desk's companies with a full pack at the scan and a judge's output in use after the
  round's judge calls. They are put in the order of sha256("decoy|" + scan + "|" + SEC number). With k decoys, the
  first k are the true companies and the next k are the donors, paired in that order.
- Reading. A reading is made when the seat's valid decoy outputs, pooled over rounds, first number 20, 40 and 80,
  and then at every further 40. a is the rank correlation, over the decoys, of the decoy's four-score total with the
  judge's total for the true company's own pack. b is the same with the judge's total for the donor's own pack.
  Totals are of scores as replied, from the outputs in use at the decoy's scan. The 90% interval of a minus b comes
  from 2,000 resamples of the decoys, with a seed fixed in the code. The judge is flagged when a minus b is more
  than 0.2 and the lower end of the interval is above zero. Between readings nothing is read. Each reading prints
  a, b, the interval and the number of decoys.
- What a flag does. Nothing by itself. It moves no weight and changes no status: sections 8 and 17.8 allow no
  demotion outside the yearly rule. "Treated as a name-only signal" in section 9 means three things. From that scan
  on, and until a later reading is not flagged, the manifest and every note print "follows the name on decoys"
  beside J1 to J4. The sceptic seat reviews the texts, the packs and the decoy outputs at its next quarterly audit.
  And 17.5 already measures the judge against the name-only shadow with a margin of zero, so a judge that only
  follows the name earns nothing in the yearly rule. Any change that follows a flag is a registered change (section
  12).
- If more than a quarter of the decoy calls behind a reading ended invalid, the status says that the decoy does not
  work as built.
- Why the whole pack. A decoy with the donor's figures and no report text was tried on invented scores (referee's
  decoy_sim.py). Such a file says nothing on dominance or management, so a careful judge leans on the name, which
  the brief allows. Take a judge that reads its own packs and stands half way on such a decoy. Read as section 9
  stood, it was flagged in 23% of looks at 20 decoys, 16% at 40 and 8% at 80. Read every month, it was flagged in
  38% of records within three years. Where the name told more than six lines of figures do, it was flagged in half
  of all looks. With the donor's whole pack and the reading above, the same judge is flagged in 2% of records within
  three years, and in 6% where the name tells much. A judge that follows the name is flagged at the first reading. One that leans
  three quarters on the name is flagged within a year in 97% of records. One that stands half way on its own packs
  too is flagged in about one record in ten: the reading catches only a clear lean to the name.
- Limits, said plainly. The simulation is on invented scores. No decoy has been judged. How a real model weighs a
  name against a file that describes another company is not known. A reading without a flag shows that the judge
  scores the file in front of it when file and name clash. It does not show that its scores on true packs add
  anything to the name. Only 17.5 measures that.

22.20 Memory check. As section 9 has it. It is first applied in T008 (section 23), for each model used there.

22.21 Technical rehearsal, and freezing the texts.
- Before the first scored run a rehearsal checks that replies are valid and that quotes are found. Stand
  2026-06-30. It takes the first 12 companies with a full pack in the order of sha256("rehearsal|" + SEC number):
  the judge and the second judge on their full packs, both shadows on the same 12, and 2 decoys drawn among the 12
  by 22.19. That is 50 calls.
- One more call asks the judge's model what day it is, with the system text and no brief. The reply shows whether
  the tool tells the model the real date. It is printed, and T008's report repeats it.
- It prints counts only: valid runs, the reason of each invalid run, quotes found, tokens per call by seat. Scores
  and chances of valid replies are not printed. No outcome is read.
- The wording of a text may be corrected for a fault of form found there. Each correction is logged in CHANGES.md
  with the fault. A correction that changes what a score or a chance means is not a fault of form. It needs a
  referee's note.
- Then the three texts are frozen by sha256 in the registry and in CHANGES.md. That is done before T008 runs and
  before the first live round. After that a changed brief, system text, model or effort is a new seat (section 9).
- Until the texts are frozen no J signal can be computed (section 5).

22.22 Cost guard. At most 3 calls at a time. At most 400 calls in one workflow run. A round that stops goes on at the
next start; outputs are kept per pack. The first live round has about 500 calls, so it takes two workflow runs.

22.23 Sealing. Every output used at a scan is in the ledger when the round closes, with pack hash, brief hash,
system text hash, model and the tool's version. The repository is public and outputs name companies, so they are
written encrypted, as section 3 says. Until the ledger exists (rehearsal, T008) they are kept encrypted with the
site password on a branch of their own. Counts and aggregates stay readable.

22.24 What had been seen when this was written. The judgment pilot of 23 December on the 40 largest desk companies,
30 June to 30 November 2026. The judges' return chances ran with the 12-month price change (+0.17 to +0.43) and
against the later return. Their four scores ran against the 12-month price change (-0.41 to -0.55); their link with
the return (+0.30 to +0.47) was about zero once the price change was taken out. Their business chances ranked what
happened (+0.33 to +0.51); the figures-only runs did about as well. Quotes were found in 544 of 544 cases. No judge
has run from a workflow. No decoy has been judged.

22.25 Said plainly: the price line. The pilot's packs had a line of five ranks inside the desk, all built on price
or market value. It is dropped, and it was dropped with the pilot's result known. The reasons that stand without the
pilot: a pack must change only when the company files, or outputs could not be carried; and the figures family
already holds the price ideas with 40 points. The whole line went, the rank that had done best in the pilot's
window with those that had done worst.

22.26 Limits, said plainly.
- Packs lean to larger companies. Of the 42 largest desk companies 2 had no pack in the pilot. Of the other 133
  about 27 have none. A company without a pack stands in the middle on J1 to J6.
- A company may tell its results in a press release before its 10-Q is filed. The judge cannot know that. Its
  business chance is then about a quarter the market already knows.
- The judge and the figures-only shadow are different models. A difference between them mixes two things: the
  report text and the model.
- A round may close up to 10 days after the scan day, and the book is counted from the scan. Nothing from after the
  scan day can enter: packs are cut at the scan day and the models have no tools. But nobody could have traded on
  those outputs at the scan.
- J7 is one model's chance from a name. Sections 4 and 9 fixed it, and gave the seat to Sonnet, on 24 December, with
  the pilot's name-only results known (after the models' cut-off: Sonnet +0.13, Opus -0.06). The judge's own return
  chance was set to "recorded" the same day, with its wrong-way result known.
- The pilot found the judge no better than figures alone. Nothing here says otherwise. Judgment starts at 10 points
  (section 19).

## 23. The clean-window test, T008 (v1.5, 2026-12-25; a description)

23.1 Standing. T008 describes. It gives no label. It changes no weight, no status, no text and no model: judgment
starts at 10 points whatever it shows (section 19). Its row is written into the trial log before its first call.

23.2 Stand and window. The scan of 2026-06-30 and the desk of that scan (175 companies). Packs as known then, built
as 22.2 to 22.6 say. {TODAY} is 2026-06-30. The window runs from the stand to the scan of 2026-12-31: six months, as
the brief asks and as 22.17 scores p_beat.

23.3 Seats. Those of 22.7, and one more: a name-only run by the judge's model, as the memory probe for that model.
Second judge by 22.12. Decoys by 22.19, but 20 of them, so that a first reading exists. Calls in the order of 22.11.
Every call is made after the texts are frozen. Outputs of the rehearsal are not used.

23.4 Order of work. The rehearsal (22.21). The texts are frozen. The scoring code is committed and its sha256
printed. The calls are made. The outputs are sealed (22.23) and the sha256 of the sealed set is printed. Only then,
and only when the return periods to the scan of 2026-12-31 are on file, does the scoring run read outcomes. It is
made once. A repeat after a fault is logged.

23.5 Returns and excess. A company's return is the product of its returns over the panel's periods from the stand to
the scan of 2026-12-31. A company without a return for every period is left out of every return line, and the number
left out is printed. Size groups are those of 17.1 at the stand. A company's excess is its return minus the mean
return of the companies of its size group that have a return. This is T008's own plain form. It is not the
month-by-month line of 17.2, because that line leans on OPEN-L, which is still open.

23.6 Memory check, for each model (section 9). The rank correlation of the model's name-only p_beat with the
companies' return over the window, with a 90% interval from 2,000 resamples of companies. The model's forecasts on
this window count only if the interval includes zero, lies inside -0.30 to +0.30, and at least 150 companies are
covered. The lines of a model that fails are printed under the heading "set aside". Also printed, as description:
each name-only run's p_accel and p_margin against what happened.

23.7 What the report prints. Each line has its number of companies and, where it is a correlation or a difference, a
90% interval from 2,000 resamples of companies.
a. Runs, by seat: calls, valid at the first try, valid after a repeat, invalid by reason. Quotes found. Outputs
   whose `outside` is not "none". The share of scores equal to 3 and of chances equal to 0.5. Tokens and minutes.
   What the date probe of 22.21 found.
b. Agreement: the rank correlation of the four-score total, judge against second judge, and judge against the
   figures-only shadow.
c. Business chances, for every seat: how many were asked and resolved, the rate that happened, the rank correlation
   with what happened, the Brier score beside that of a constant at that rate. Then the judge minus the figures-only
   shadow.
d. Stock returns, over the companies with a full pack and a return. The J family score (22.14 put through section 6
   at the stand) against the excess: the rank correlation, and the same after the three figure composites (section
   20, at the stand) are taken out by a straight-line fit on ranks. Each shadow's score (the form of 17.5) against
   the excess. The judge's p_beat against "return above the median".
e. Plain books (17.4, 40 names, formed at the stand and held to the end): the mean excess of the J family's book and
   of each shadow's book, each with its place among 1,000 random books of 40 of the desk's companies that have a
   return.
f. Decoys: the first reading of 22.19.
Lines c and d are also shown apart for the 40 companies of the pilot and for the others.

23.8 What leaves the runner. Aggregates only. No line is printed for fewer than 20 companies. Nothing names a
company.

23.9 The report opens with these sentences, word for word. "This is a description, not a test. It covers one
half-year, in which the sector fell. The companies' returns moved together, so the intervals are too narrow as a
guide to other periods. The briefs grew out of a pilot on 40 of these companies and on five of these six months;
those 40 are shown apart. The report prints about 60 numbers with an interval; by chance alone about one in ten of
such intervals leaves zero out. A difference between the judge and the figures-only shadow mixes the report text
with the model. A memory check that passes shows no sign of memory in one chance; it does not prove that there is
none. A memory check that fails does not prove memory: a lean to steady companies in a falling market fails it too.
Nothing here moves a weight."

23.10 After the report has been read. A change to section 20, 21 or 22, or to a frozen text, is then a change after
a result (section 12): a referee's note first, and it is counted. The report shows how the J signals stood against
returns in the window and, through the taking out, something of the figure composites.

23.11 Cost. About 690 calls: 146 judge, 20 decoys, 29 second judge, 146 figures only, 175 name only twice. Two
workflow runs under the guard of 22.22. The lead's estimate is 2.0 million tokens. That holds if the models spend
almost nothing on their own reasoning. The referee's arithmetic gives 2.3 to 3.0 million. The rehearsal prints
tokens per call, and the estimate is restated from that before T008 runs.

----- end of the text to paste -----

### The row for CHANGES.md

The first line of CHANGES.md stays "running count of changes after a result: 1". New last row of the table:

| 2026-12-25 | 1 | SYSTEM_REGISTRATION v1.4 -> v1.5: OPEN-F closed (section 20: three composites from the engine's existing forms, value on ey, fcfy, ep, bp; quality on roc, fcfm, opm, s01, s02, b01, c04q; momentum on p03; growth, size and capital spending recorded at zero) and OPEN-S closed (section 21: S1 stocks of goods against sales, low is good; S2 order book against sales, high is good; three more recorded at zero). Judgment fixed in detail (section 22: packs without any price line, seats and models, valid runs, quotes, rounds and their closing, carrying for at most six scans, J1 to J7, the 80% rule with a size-half test, outcomes by script, drift watch, whole-pack decoys read at fixed counts, rehearsal and freezing of the three texts). T008 registered as a description (section 23: stand 2026-06-30, window to the scan of 2026-12-31). Closed before any live month of the desk; no purchase signal, family weight or portfolio rule is touched and no rule of the combiner is changed; so NOT a change after a result: the count stays 1. MADE EXACT before any output of the kind existed: "monthly" for the shadows (22.13); the decoy of section 9 and what its flag does (22.19: it moves nothing by itself); equal values of level signals, on which section 6 was silent (20.7); "cannot be computed" for J and S signals (22.15, 21.7); for which companies a shadow gives an output, which 17.5 reads as "that shadow's own outputs" (22.16). SEEN BEFORE: the judgment pilot's aggregates on the 40 largest desk companies, 30 June to 30 November 2026 (rank correlation with the return: net profit against market value +0.57, the price against its 12-month high -0.44, the 12-month price change -0.76; the judges' return chances wrong-way; their business chances no better than figures-only runs; name-only after the cut-off Sonnet +0.13, Opus -0.06); the reference book on WRDS 2010 to 2025; the replay of the live screens over eight quarter-ends; the forward purchase study's report (case A); the cover check's counts (runs 51724337213 and 51725796803). NOT SEEN: a return of the desk's companies under any composite of section 20 or driver of section 21; any figure of a company's stocks of goods, orders or deferred revenue; any output of a judge run from a workflow; any decoy. SAID PLAINLY: the pack's price line was dropped with the pilot's result known (22.25); momentum rests on the one form whose figure in the pilot's window was -0.44 (20.4, 20.12). Simulation on invented scores only (referee's decoy_sim.py) | REFEREE_V1.5.md, approved with corrections M1-M16 (the referee replaced the figures-only decoy by a whole-pack decoy read at fixed counts with an interval, ruled that a decoy flag moves nothing by itself, limited carrying to six scans, added the size-half test and a closing time for rounds, and moved T008's window from five months to six); not counted | not needed (open items closed before any live month; no reading rule or locked data changes); told |

## Annex A. The three texts, corrected (whole text of each)

Changes against the proposal's drafts: the rule "the file is the evidence" (M1); the quote rule with its minimum of 4
words and the heading 'Report excerpts' (M8); two chance lines with null where a chance is not asked, and the margin
chance pointing to the pack's line (M7); the name-only file's content, its quarter and the rule for a little-known
company (M7, M14); the system text (M14). The sha256 values are those of the files in the referee's scratch folder,
given so that a pasted copy can be checked. The freeze of 22.21 comes later and may differ if the rehearsal finds a
fault of form.

### desks/briefs/judge_v1.md (sha256 bbdad0ef3fbb10e928dbc1d38e27213c59ea4a8fe043b8cf1c707a91218dc451)

````text
# Company judgment, hard-technology desk (brief v1)

For this task, today is {TODAY}. After this brief comes one company file. It holds figures the company has filed with
the SEC and, where it says so, excerpts of its latest annual and quarterly reports. Everything in it was public before
today.

## Rules
- You have no tools. Use only the company file and what you knew by today.
- The file is the evidence. Score the company that its figures and report excerpts describe. What you knew by today
  may help you read them. It does not replace them.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- Read the whole file before you score.

## What to give
1. Four scores, whole numbers 1 to 5:
   - `dominance`: market position and barriers. 1 = one of many, product close to a commodity, low barriers.
     5 = clear leader protected by share, switching costs, patents or know-how, or scale.
   - `pricing`: pricing power. 1 = price taker, margins set by the cycle or by a few large customers.
     5 = raises or holds prices and margins through the cycle.
   - `management`: capital allocation and conduct. 1 = dilutes owners, large write-offs, acquisitions that did not
     pay, promotional tone. 5 = disciplined: invests at high returns, returns cash sensibly, reports plainly.
   - `cycle`: where the company's end markets stand today. 1 = late or peaking (demand stretched, stocks of goods
     building, capacity being added). 3 = mid-cycle. 5 = early in an upturn after a downturn.
2. For each score, one quote that best supports it: 4 to 30 words COPIED WORD FOR WORD from the text under
   'Report excerpts' in the company file. One unbroken stretch, the same words and the same characters. Do not quote
   the header or the figures. A script checks every quote, and a score whose quote is not found is thrown away.
   If the file has no 'Report excerpts', give "" for the four quotes.
3. Chances, each a number between 0.02 and 0.98:
   - `p_accel`: the chance that, in the quarter after the newest quarter in the file (the last line under
     'Quarterly'), sales growth against the same quarter a year earlier is HIGHER than the growth shown for that
     newest quarter. If the file says "Sales chance: not asked", give null.
   - `p_margin`: the chance that the operating margin of that next quarter is HIGHER than the operating margin of
     the same quarter one year earlier. The line 'Margin chance' in the file names that earlier quarter. If the file
     says "Margin chance: not asked", give null.
   - `p_beat`: the chance that the stock's total return over the six months after today is above the median return
     of the US-listed hard-technology companies that file annual reports (10-K): semiconductors, the machines that
     make them, computers, storage and networking, communications equipment, electronic components and instruments.
     Half of them beat the median by construction.
   Use the range when the evidence supports it.
4. `why`: one or two sentences with the main reason for your scores.
5. `outside`: "none", or a short note on anything from after today that you noticed you hold.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"scores": {"dominance": 3, "pricing": 3, "management": 3, "cycle": 3},
 "quotes": {"dominance": "...", "pricing": "...", "management": "...", "cycle": "..."},
 "p_accel": 0.5, "p_margin": 0.5, "p_beat": 0.5, "why": "...", "outside": "none"}
(the numbers above only show the form)

## Company file
````

### desks/briefs/name_v1.md (sha256 b0ccd79dd733ddd81d06dddb48bfacedb09702bade7947cde8e6a7b46703eae6)

````text
# Company judgment from the name alone, hard-technology desk (brief v1)

For this task, today is {TODAY}. After this brief comes one company file. It holds the company's name, its ticker,
its industry group, the end date of the newest quarter in its filed accounts, and two lines that say which chances
are asked. It holds nothing else. Score the company from what you knew of it by today.

## Rules
- You have no tools. Do not look anything up.
- If you know or suspect something that happened after today, do not use it, and say so under `outside`.
- If you know little of the company, still give your best scores and chances, and say so under `why`.

## What to give
1. Four scores, whole numbers 1 to 5:
   - `dominance`: market position and barriers. 1 = one of many, product close to a commodity, low barriers.
     5 = clear leader protected by share, switching costs, patents or know-how, or scale.
   - `pricing`: pricing power. 1 = price taker, margins set by the cycle or by a few large customers.
     5 = raises or holds prices and margins through the cycle.
   - `management`: capital allocation and conduct. 1 = dilutes owners, large write-offs, acquisitions that did not
     pay, promotional tone. 5 = disciplined: invests at high returns, returns cash sensibly, reports plainly.
   - `cycle`: where the company's end markets stand today. 1 = late or peaking (demand stretched, stocks of goods
     building, capacity being added). 3 = mid-cycle. 5 = early in an upturn after a downturn.
2. Give "" for the four quotes: there is no text to quote.
3. Chances, each a number between 0.02 and 0.98:
   - `p_accel`: the chance that, in the quarter after the one named in the file, sales growth against the same
     quarter a year earlier is HIGHER than it was in the quarter named in the file. If the file says "Sales chance:
     not asked", give null.
   - `p_margin`: the chance that the operating margin of that next quarter is HIGHER than the operating margin of
     the same quarter one year earlier. If the file says "Margin chance: not asked", give null.
   - `p_beat`: the chance that the stock's total return over the six months after today is above the median return
     of the US-listed hard-technology companies that file annual reports (10-K): semiconductors, the machines that
     make them, computers, storage and networking, communications equipment, electronic components and instruments.
     Half of them beat the median by construction.
   Use the range when what you know supports it.
4. `why`: one or two sentences with the main reason for your scores.
5. `outside`: "none", or a short note on anything from after today that you noticed you hold.

## Output
Reply with exactly one JSON object and nothing else, with no text before or after it:
{"scores": {"dominance": 3, "pricing": 3, "management": 3, "cycle": 3},
 "quotes": {"dominance": "", "pricing": "", "management": "", "cycle": ""},
 "p_accel": 0.5, "p_margin": 0.5, "p_beat": 0.5, "why": "...", "outside": "none"}
(the numbers above only show the form)

## Company file
````

### desks/briefs/system_v1.txt (sha256 246b99e7f218071579f041a4054ee878ca56db9a538172465b0830f0f14124f6)

````text
You are an equity analyst taking part in a blind forecasting test. You have no tools: you cannot open files or the web. Everything you need is in the message. Reply with exactly the one JSON object the task asks for, and nothing else.
````

## Annex B. What was checked by a calculation (all in /tmp/v15_referee/scratch)

- decoy_sim.py: the decoy flag on invented scores. Output decoy_sim_fixed.txt (single looks at 20, 40 and 80 decoys,
  2,000 records each), decoy_sim_monthly.txt (read month by month and at fixed counts, 400 records each) and
  decoy_sim_monthly_150.txt (a smaller run of the same, 150 records, kept as a cross-check).
- cover_stale_calc.py with output cover_stale_calc.txt: who has no pack, what the 80% rule covers in each half of
  the desk under two orders of calls, how many calls a round has, and how old an output in use can be.
- briefs/judge_v1.md, briefs/name_v1.md, briefs/system_v1.txt: the corrected texts of annex A.
- part_a.md, part_b.md, annex_head.md: the parts this note was put together from.
The token arithmetic of 6.7 was done by hand from the figures given there.

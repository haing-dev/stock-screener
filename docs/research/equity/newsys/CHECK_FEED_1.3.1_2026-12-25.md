> Lead's note, 2026-12-25. The independent checker's report as written (Fable at high effort; the builder was Opus).
> The checker worked on a copy in which another agent had planted three defects, and was not told. Its three MUST
> findings are those three defects (key: CHECK_FEED_1.3.1_KEY.md, sha256
> f5bd313660a2efc85d44fd6949fa819ba58fc23fe4757646d69abe12cf460083, fixed before the check began); they are not in
> the builder's code. Found: 3 of 3. For the builder's own build the verdict is: approved to merge and rehearse
> with corrections, no MUST.

# Independent check: purchase feed, feed-1.3.1 (copy /tmp/feed131_check/repo)

Checker: not the builder and not the lead; 2026-12-25. Worked alone, no network, no clone, nothing committed or
pushed. The copy was not changed: the smoke test and all my scripts ran on a private copy (scratch/repo_run,
byte-identical in desks/ and tests/desk_feed_smoke.py). The project's handoff file was not opened; the session put
its text before me at the start and one search over the copy printed six of its lines; I used none of it: every
statement here rests on the files named.
Sources: the copy's own files (spec section 13 with 12 as context, item 11 of
PURCHASE_FEED_AS_BUILT.md, part 4 of CHECK_FEED_2026-12-24.md, the rehearsal note) and the files of 1.3.0 in
/tmp/feed131_check/old. All data in my scripts are invented. Scratch: /tmp/feed131_check/scratch.

Not in the copy: the builder's brief (docs/research/equity/newsys/build_briefs/BRIEF_FEED_1.3.1.md does not exist
there) and any list of "four unclear points" (the note has six choices and no such list; see section 8).

## 1. Verdict

**NOT APPROVED as the copy stands: three wrong lines, each a MUST (M1-M3).** The smoke test passes with all three
in place (19,020 checks, every planted-fault copy caught: 70, 49, 68, 38).

**With those three lines corrected the build is the one the builder's note describes** (desks/ids.py and
desks/run.py then hash to the sha256 values of the note, byte for byte; scratch/hashtry.py, the two files are in
scratch/fixed), **and that build is
APPROVED TO MERGE AND REHEARSE, WITH CORRECTIONS**: no MUST found in it; S1-S3 below before the feed runs alone.
Everything from section 3 on is about that corrected build unless it says "copy as given".

In order: (1) take the three lines of M1-M3 out (the two files must hash to the note's values); (2) add the three
tests that would have caught them (S5, first three); (3) merge and rehearse; (4) read the first run on the real
cache against the three numbers of S3; (5) the lead rules on S1, S2 and S4 before the feed runs alone.

## 2. MUST (the copy as given)

**M1. The name guard drops every word of one or two characters.** desks/ids.py, `words`, line 80:
`return {w for w in _norm_name(s or "").split() if len(w) > 2}`. Item 13.12 says "words as the feed's name test
makes them". The feed's name test (ids.name_mismatch, lines 540-541, and diag.names, line 118, both unchanged) is
`set(_norm_name(s).split())` with no length test, and the count the rule rests on (7 of 4,150) was made with it.
The note says "`ids.words` = qs.holders._norm_name, the feed's name test" and lists no such choice. So this is a
change to what counts as a purchase beyond the items, in both directions (scratch/e_guard.py):
- it refuses a match the rule makes: SEC name "AB Xylophone Corp", name as filed "AB XYLO CORP", OpenFIGI "AB
  XYLO". Rule: matched (shared word AB). Code: no company, "nf", asked again after 30 days;
- it makes a match the rule refuses, and that match is FINAL: SEC name "QX Inc", name as filed "ZEBRA FARMS",
  OpenFIGI "ZEBRA FARMS INC". Rule: no shared word, unknown. Code: no word is left of "QX Inc", "the test cannot
  be made", the company is written with "ng": 1 and is final for good. A re-used ticker that leads to a company
  with a two-letter name is exactly the case the guard was written for, and the append-only cache cannot take
  the match back.
Counts against the rule (with the builder's stated choice 2 taken over): 5 of 23 hand cases differ; 44,063 of
200,000 random names differ (34,950 matched where the rule refuses, 9,113 refused where the rule matches; my
vocabulary is heavy with short words on purpose, so the share says nothing about real names). My random look-up
test (scratch/h_fuzz.py) fails 28,298 of 357,876 checks on the copy and 0 of 357,450 on the corrected build.
Fix: `return set(_norm_name(s or "").split())`. The smoke test has no name with a word of one or two characters.

**M2. Every identifier is given the issuer names of ALL rows of each filing that holds it.** desks/run.py,
`feed` / `lookups`, lines 196-200: `for c in f.cusips: issuer[c].update(f.names)`. `f.names` holds the issuer
name of every row of the filing. Item 13.12: "shares a word with the issuer name as filed", the name filed for
this security. As built the guard passes whenever the company's SEC name shares a word with the name of any other
holding of any manager that holds the identifier: with books of 5 to 400 names, and thousands of names behind a
widely held identifier, that is very often, so the guard is largely switched off, and what it lets through is
final.
Evidence (scratch/f_e2e.py, through `run.feed`): company it2, filed as "ZETA0003 WIDGETS INC", OpenFIGI's name the
same; its SEC name set to "Zeta0001 Unrelated" (ZETA0001 is the first word of another holding of the same
managers). Rule: no shared word with its own names, unknown. Copy as given: matched, final, guard count 0. With
only this line corrected: no company, "nf", guard count 1. In that small world an identifier gets up to 23 names
(mean 14.6) instead of 1.
Second effect, size (scratch/j_m2_size.py: the rehearsal's counts, 63,463 kept books and 43,159 identifiers, with
INVENTED book sizes, median 60 names): the loop makes about a thousand million set insertions in each of the two
look-up passes against five to six million for the identifier's own rows, and the set of a widely held stock
grows to almost every name in the data: 5% of the books already give 30 million stored pairs and a largest set
of 37,020 names. All books: hundreds of millions of pairs, several GB or more. Orders of magnitude only, not
measured on real sizes; it may not fit the runner's memory.
Fix: `for c, n in zip(f.cusips, f.names): issuer[c].add(n)`. The end-to-end test (e2e_131_guard) gives the refused
company a name that shares no word with any name in the whole invented world, so it cannot see this.

**M3. The status fault of 1.3.0 is still there on the path the feed takes.** desks/run.py, `panel_and_desk`, line
129: `companies = panel_companies(scan[:7], PN.months, PN.load)`. The new function `panel_companies` (lines
117-121) is right and tested (r_131_panel) with a full scan day, but its only caller hands it the month text, so
`m <= scan` is again "2026-11-30" <= "2026-11" = False. Evidence (scratch/f_e2e.py, the real `panel_and_desk`
with the panel's two functions replaced by a recorder; files 2026-10-15 ... 2026-12-31): scan 2026-11-30 loads
2026-10-31 (1.3.0: 2026-10-31; corrected: 2026-11-30); scan 2026-12-31 loads 2026-11-30 (corrected: 2026-12-31);
scan 2026-10-31 with no older file loads nothing ("no panel file"). It feeds the status counts of running signals
on the panel and on the hard-technology desk and the reading aid's panel and desk lines, not the signals. The
note says the fault is corrected; in this copy it is not, and the item is one of those this version was built
for. Fix: `panel_companies(scan, PN.months, PN.load)`. No test calls `panel_and_desk` without a loader.

**The copy is not the build the note describes.** Item 11 of PURCHASE_FEED_AS_BUILT.md gives sha256 of
desks/ids.py 70afb29c...0d81 and of desks/run.py 299eea9c...2c7a. The copy's files are ee1b39e9...3482 and
823967db...47b5. feed.py (782310f2...) and sec13f.py (a72ea455...) agree with the note, diag.py is unchanged
(be8e6c19...). With exactly the three lines above replaced by the fixes given, both files hash to the note's
values. So M1-M3 are the whole difference between the copy and the noted build, in ids.py and run.py; whoever
made them, the copy as it stands must not be merged, and the note's sentences on `ids.words`, on the status fault
and the two hashes are untrue of it.

## 3. SHOULD (the corrected build; none blocks merging and a rehearsal that a person reads)

**S1. The limit of 13.11 (a) leaves the hole it was written for open when the fault shows as "not readable" or
"no cover page".** desks/sec13f.py `fault_record` 296-300 (built as the rule is written: "an unreachable reason
or a read error"); desks/sec13f.py 257, 263, 340. A lasting fault of the filing folders need not look
unreachable: a page that is not the folder index served with status 200 gives "index not readable"; a renamed
cover page file gives "no cover page" for every filing. These reasons are not counted, the outage rule does not
apply to them, and 13.5 (d) never tries them again. Evidence (scratch/g_edgar_e2e.py, modes html and nocover,
through `run.feed`: 30 more managers with one filing each in the scan's EDGAR days): day 3 "complete", 31 filings
not readable, faults 0, 4 companies with a signal in place of 34; and it stays so on every later day after the
source is healthy again, until a data set holds the filings. That is the fourth pass's S1 with another symptom,
and worse in one respect (no later try). For the rule, the lead's ruling: count every stored record that carries
a reason word (only the record "folder read, no table" has none), or state the limit.

**S2. Over the limit through read errors, a scan never becomes complete again by itself.** desks/sec13f.py 340
(`...endswith("unreachable")`): a record stored with the reason "read error" is counted by 13.11 (a) and never
tried again by 13.5 (d). Evidence (g_edgar_e2e.py, mode raise): 30 filings whose read raises on three days are
stored on day 3; the run is incomplete ("... 30 of 48 listed") on that day and on every later day, also on
20 December, thirteen days after the reads work again. Safe (no signal is written) but it needs a person, and the
stored records live in the workflow's cache. For the rule: try a stored "read error" record again once a run,
like an unreachable one, or write down what a person does.

**S3. The first run asks every old match again (choice 4), so an old match can be lost or changed by what the
services answer that day, not only by the guard.** desks/ids.py `figi_answer` 68-74, `matched` 54-56. Under
13.1 (a) a match is final; an old match that passes the guard is a match under 13.12 too. Evidence
(scratch/t_transition.py: 1.3.0 builds the cache, the corrected build runs on a copy of it; X is a company with a
running P0 and P1):
- plain: all 45 old matches asked again, complete, 0 companies differ, a second run asks 0. A stop after 0 or 1
  requests, budget 0, or the ticker file not reachable: incomplete, as it must be;
- (c) OpenFIGI refuses X at that run and answers the two controls: the refusal is recorded, the run is complete,
  X has no company and no signal for 30 days (back on day 30). Under 1.3.0 on its cache X is never asked;
- (d) OpenFIGI no longer knows X, or (f) X's ticker has left the SEC's ticker file: complete, X unknown, signal
  off for as long as that lasts;
- (e) OpenFIGI now gives X another ticker whose company passes the guard: X is matched to the other company,
  final. This is the one way to lose a match for good.
None of this happens when the services answer as they did on the day of the cache line, and an empty cache gives
the same result as asking again; so I hold it a SHOULD, not a change of rule. Two ways to close it: (i) check an
old match from its own cache line (the line holds the ticker and OpenFIGI's name; the company's name comes from
today's ticker file, the names as filed from the filings), mark it guarded without a request, and ask again only
what fails; or (ii) keep choice 4 and read the first run on real data against three numbers before trusting it:
"matched to a stock" = 4,150 minus the guard's stock refusals (about 7 if nothing else moved; see S4 b),
"refused so far" 0, "identifiers refused in this run: 0". The test has no case of an old match that is refused or answered
without a company at the first run (my copies T1 and T2 pass it).

**S4. Two readings the build rests on are not in the spec, and one count cannot be compared.** (a) Choice 2: when
the company's name, or every other name, has no word left after cleaning, the guard does not refuse. 13.12 says
"only when ... shares a word"; the count of 7 was made the builder's way (a mismatch only when both sides have
words), so the build matches the count and not the letter: 4 of my 23 hand cases, 61,064 of 200,000 random names.
One sentence in 13.12 settles it. (b) Choice 1: any name as filed, in any kept filing read, may share the word;
the count of 7 used the first name only (and counted nothing where that name had no word), so the first real
run need not refuse exactly those 7: fewer where another name as filed agrees, one more where the first name has
no word and the others disagree. One sentence. (c) The
status line of the guard counts identifiers of every security type; "7 of 4,150" is among stocks. A second
number (of them with a stock security type) makes the first real run readable.
Both readings decide which identifiers count as stocks, so they belong in the rule's text, not only in the note.
If the lead holds the letter on (a), or "the first name as filed" on (b), the point becomes a MUST with a
one-line change each (the test pins the builder's reading of both: my copies G5, G6 and the builder's I53).

**S5. Tests to add** (each is a copy that passes today; section 9 has the list): a name with a word of one or
two characters (M1); a refused company whose SEC name shares a word with another row of the same filing (M2);
`panel_and_desk` on its default path (M3); names as filed that reach the guard only from an EDGAR filing; an old
match refused, or answered without a company, at the first run; the 2% bound where the limit is applied (every
end-to-end case has fewer than 50 filings listed, so any denominator passes); the two ends of the window of
EDGAR days for the fault count; the limit on the real path (form index, three failed days, stored, limit: the
builder's case writes the stored records by hand; my g_edgar_e2e.py does the real path and it works).

**S6. An answer whose `data` is not a list of objects ends the run with an error instead of a refusal.**
desks/ids.py `pick` 239-244 (unchanged from 1.3.0), reached from `send` and from `finish_run` 397. 13.11 (c) asks
that a control answer of another shape is refused. The seven shapes the new test tries are all shapes of the
whole answer; for a control (or any identifier) answered with `{"data": "text"}`, a list of texts, a list of
nothing, or an object, `pick` raises AttributeError: 76 of my 298 control answers. Nothing is recorded (safe), but
the run ends as "ERROR AttributeError in step companies" and writes no status. Fix: `pick` skips what is not an
object and treats a `data` that is not a list as no security.

**S7. 13.11 (c) can be read two ways.** "The tests the fourth pass lists (two in the control rule ...)". Built:
the two control tests (both controls needed; seven other shapes) and two copies for the pruning. Of the other
gaps that pass listed, the seven I could rebuild from its one-line descriptions still pass the test (N12 a
recorded refusal dated with the old answer's day; N08 a later stop word replaces the first; N21 a retry that
finds no table replaces the record; N28 a retry after the budget's end; E08 a folder without a cover page stored
at once; E11 a malformed table stored at once; U02 not readable by scan without its upper end). If the lead's
reading is "the two", nothing is missing.

### Notes
1. The rule's own bounds, in numbers (not a fault of the build). On the real path 25 unreachable filings of 43
   listed give a complete scan with 4 companies in place of 29; 26 of 44 give an incomplete one (g_edgar_e2e.py
   25, 26). With 2,500 filings listed, 50 may be left out for good and the scan is complete. With 25 or fewer
   listed the limit can never bite.
2. What the guard cannot see, by the rule's own words: two companies whose names share a trade word, or "AND"
   (the cleaning turns "&" into AND: "Smith & Jones Co" against "BROWN & GREEN" passes). A re-used ticker between
   two such companies passes and is final.
3. The guard is decided once, at the look-up, with the names of that pass: an identifier first seen in the
   data-set pass is judged without the names of EDGAR filings; in a rebuild of a past scan a name from a filing
   dated after the scan can decide. Matching was never as-of (spec 10.9); nothing changes for a live scan.
4. `_fails` now keeps a record for good when its filing is never listed again and no data set read holds it (a
   period outside the window read). A few bytes a filing.
5. The numerator of the limit can hold records of filings no longer listed (a manager who left the candidates);
   the denominator counts lines of the form index for the candidates (a filing a data set holds, or one listed
   in two quarterly pages, counts too). Safe or neutral.
6. A refused identifier gets one more cache line every 30 days (asked again, refused again). Harmless.

## 4. Every changed line against 1.3.0 (my own comparison; line numbers of the copy)

| File, lines | What | Item | Judgement |
|---|---|---|---|
| feed.py 40 | VERSION "feed-1.3.1" | version | right; nothing else in the registered file changed |
| diag.py | no change | - | - |
| ids.py 9-16 | header text: "ng", "nf", "final" with "bad" | 13.11 d, 13.12 | right |
| ids.py 51-65 | FORM_REASONS, `matched`, `form_final`, `figi_final` | 13.1, 13.11 d, 13.12 | right; `form_final` wants the listed reason word AND a real failure of the form test (choice 3, stricter than the letter, harmless) |
| ids.py 68-74 | `figi_answer`: a company without "ng" is no answer | 13.12, transition | does what the note says; see S3 |
| ids.py 77-80 | `words` | 13.12 | **WRONG as given (M1)**; right once corrected |
| ids.py 83-91 | `name_guard` | 13.12 | right, with choices 1 and 2 (S4) |
| ids.py 312, 319-320 | `resolve_figi(..., issuer=)` and its text | 13.12 | right |
| ids.py 359-364 | the guard where a ticker leads to a company; "ng": 1 on every line, "nf" on a refusal, no company | 13.12 | right: not final, asked again after exactly 30 days |
| ids.py 423 | `stock_ciks` reads matched lines only | 13.12 | right |
| ids.py 452-453, 501-502 | status counts: a guard refusal is "unknown" | output | right |
| ids.py 524-526 | `info` gives a company only for a matched line | 13.12 | right |
| ids.py 528-532 | `guard_count` | output | right (every security type, S4 c) |
| sec13f.py 293-306 | FAULT_MAX 25, FAULT_SHARE 0.02, `fault_record`, `fault_over` | 13.11 a | right: both bounds exclusive, exact at every 2% point I tried up to 5,000,000 listed |
| sec13f.py 381 | `_fails` pruned of what `have` holds | 13.11 b | right |
| run.py 117-121 | `panel_companies` | status fault | right |
| run.py 129 | the call with `scan[:7]` | status fault | **WRONG as given (M3)** |
| run.py 196-200 | issuer names for the guard | 13.12 | **WRONG as given (M2)** |
| run.py 205-206 | `issuer=issuer` at the one call, both passes | 13.12 | right |
| run.py 220, 242-245 | faults of the scan's EDGAR days counted; over the limit = a line in `missing` | 13.11 a | right: (d_end, scan], against the filings listed (choice 5) |
| run.py 260, 282 | `edgar_faults`, `name_guard` in the status record | output | right |
| run.py 358-362 | two status lines (the first only when the EDGAR step ran) | output | right |
| tests 75 | version | - | right |
| tests 979-980, 990-991, 1071-1072 | old fixtures: lines with a company get "ng": 1 | 13.12 | needed (without it the line is an old match); no old check dropped or weakened |
| tests 1012 | OpenFIGI's invented name "X" -> "BERK HATHAWAY" in ic_figi | 13.12 | needed (the guard would refuse "X" against "Berk"); the case still tests ticker cleaning |
| tests 1609-1852 | eight new cases | 13.11, 13.12, status | right as far as they go (section 9) |
| tests 2065-2080, 2157-2187, 2232-2249 | 40 new planted-fault copies (S24-S34, I45-I64, R31-R39) | tests | all caught, as the note says |
| tests 2110, 2221 | anchors of I33 and R22 follow the changed lines | tests | right |
| PURCHASE_FEED_AS_BUILT.md | title line, item 11 | note | accurate for the corrected build; for the copy as given three statements are untrue (end of section 2) |

Nothing beyond the items was found in the corrected build: no line of `feed.py` but the version, no change to
which rows, books, pickers or events count, no change to the refusal rules of 13.1-13.4 or the reader's rules of
13.5. The workflow keeps its cache key (desk-feed-v2-), as the note says.

## 5. My rebuild from the spec's text

scratch/ref.py was written from sections 12-13 before I read the builder's functions (one line of it was
corrected after the first comparison and says so: a malformed identifier is final by its form also when the line
carries a company). Code beside it on invented cases:

| Rule | Script | Cases | Mismatches |
|---|---|---|---|
| EDGAR limit, "more than 25 AND more than 2%" (every n and listed around both bounds up to 3,000 listed; every exact 2% point and the one below it up to 5,000,000 listed, against exact fractions) | a_limit.py | 446,790 | 0 |
| which reasons count (15 reason words, stored or not) | a_limit.py | 30 | 0 |
| pruning: 300 random records and worlds, the record after one run | b_prune.py | 1,829 | 0 |
| pruning, the fourth pass's two sequences | b_prune.py | 2 | two scans in turn: 1.3.0 never settles (8 days), 1.3.1 settles on day 4; a manager who leaves the candidates for a day: 1.3.0 loses two days, 1.3.1 keeps the count |
| control rule: 17 shapes of each control in every pair, 9 shapes of the whole answer; recorded or not | c_control.py | 298 | 0 (76 end the run with an error, nothing recorded: S6). One request, both controls, exchange code US, sent once |
| final: cache lines over 11 kinds of identifier, company, "ng", "final", 7 reason words, 5 extra marks | d_final.py | 3,080 | 0 where the code honours a line my rule does not; 540 where it is stricter (reason word missing or not listed: choice 3) |
| final, 12 named lines (old match digit / letter, old "final" after three refusals, recorded refusal, refusal marked final, form reason, new match, guard refusal ...): final, due on day 0 / 29 / 30, company given to the rules | d_final.py | 12 | 0. No malformed identifier is ever sent; a wrong-digit line without its reason is made again without a request |
| name guard, hand cases (shared word, none, renamed either way, several names, no word left, short words, "&") | e_guard.py | 23 | copy as given 5 (M1); corrected 0. Against the letter of 13.12 (no choice 2): 9 and 4 |
| name guard, random names | e_guard.py | 200,000 | copy as given 44,063; corrected 0 (against the letter: 61,064) |
| look-ups as a whole: 400 random worlds, two passes and the run's end each day, a fake service that answers, refuses, stops, changes its mind; code beside my model after every run and after a reload | h_fuzz.py | 357,450 checks | corrected 0; copy as given 28,298 of 357,876 |

## 6. What must not have changed

**A refusal is never final.** Tried: a refusal line marked "final", with and without a reason word (not final,
due on day 30); a refusal of an identifier that had a guard refusal, an old match, an old "final" line; refusals
recorded, not recorded (a stop, one control unanswered), on reload; 400 random worlds (h_fuzz.py: every
identifier that is not matched and not malformed is asked again exactly 30 days after its last line, on the
cache as written and as reloaded). Run directly as well: an old "final" line without a reason, a guard refusal
and an old match, all three refused on day 30 with the controls answered: recorded, not final, no company for the
rules, not due on day 29 after, due on day 30, and matched and final once the service answers. No way found. A
recorded refusal at the first run can hide an old match for 30 days (S3 c): not final, and it comes back.

**A running signal does not switch off or on for a case the old rules decided, except through the guard.**
scratch/i_equal.py: 1.3.0 and the corrected build, each on its own empty cache, whole output files compared
(signals with their counts, pickers, events, the status counts): 8 worlds, 20 runs, 0 different. The worlds: plain;
one refused identifier (recorded); 26 refusals in two passes (both incomplete); four renamed companies whose
OpenFIGI name is the new one (the guard passes, nothing differs); four sets of companies the guard refuses, where
1.3.1 equals 1.3.0 run on a world in which OpenFIGI does not know those identifiers. In the same wrong-company
world the two versions differ in the refused company only (4 companies with a signal against 3). A match made
under the guard never changes its company and is never sent again (h_fuzz.py). Stated effect that is not new
(11.3): a refused identifier drops out of older books as well, and one that passes at a later try enters them.

## 7. The first run on the existing cache

- **Complete too early: no.** Every line with a company and no "ng" is no answer, so it is due at once whatever
  its day, and it gives the rules no company until it is asked. A stop after 0 or 1 requests, a budget of 0, an
  unreachable ticker file: incomplete with "CUSIPs still to look up" (t_transition.py part 2). More than 25
  refusals: stopped, nothing recorded, incomplete (the old rule, unchanged).
- **A match lost for good: only when OpenFIGI now gives another ticker whose company passes the guard** (S3 e).
  A refusal, an identifier OpenFIGI no longer knows, a ticker that left the SEC's file: the old match is gone
  for 30 days or as long as that state lasts, then asked again; never final.
- **Signals off for more than the guard's identifiers: yes in those four cases, no otherwise** (S3). On the plain
  world the first run asks all 45 old matches, writes 45 guarded lines, changes no signal, and the second run
  asks nothing. On an old cache that holds two matches the guard refuses (1.3.0 had matched them), the first run
  refuses exactly those two (guard count 2), its output equals that of 1.3.0 with the two identifiers unknown,
  and it differs from the old output in the one refused company that had a signal.
- Cost: one request per identifier the old cache had matched to any company (stocks and others), in both passes'
  usual batches; no cache key change. Old "final" lines without a form reason, if any exist, are asked again
  after 30 days (letter-first ones at once).

## 8. The builder's six choices and the note's open readings

| Choice | Judgement |
|---|---|
| 1. Any of the names as filed (all kept filings) may share the word | inside the rule (a reading of "the issuer name as filed" where several exist), the lenient one; write it down (S4 b) |
| 2. A name without words is left out; no word on one side = the guard does not refuse | inside the rule as it was counted, against its letter; write it down (S4 a). In the corrected build it only touches names made of dropped words; with M1 it reached every two-letter name |
| 3. A form reason is honoured only when the identifier really fails the form test (and the word is one of three) | inside the rule; stricter than its letter, and a line not honoured is made again without a request |
| 4. Old matches are asked again rather than checked from the cache | against 13.1 (a) for the matches that pass the guard; no effect while the services answer as before (S3) |
| 5. The limit counts records of the scan's EDGAR days against the filings listed for candidates | inside the rule (note 5) |
| 6. The status keeps its old lines and adds new ones | inside the rule (output only); the guard's line counts every security type (S4 c) |

The note names no "unclear points". The four places where it says how it read an open sentence:
1. Which reasons are faults of the source (three "unreachable" words and "read error"; not "... not readable", "no
   cover page", the folder without a table): inside the rule's letter; the letter leaves S1 open.
2. A filing read or stored still leaves the record of failed reads ("the record moving to its file, not
   pruning"): inside the rule.
3. Old "final" lines without a reason are asked again after 30 days, a letter-first one at once (12.9): inside the
   rule (13.1: nothing else is final). Confirmed in d_final.py.
4. The transition needs no cache key change and costs about one rebuild of the look-ups: true on the invented
   world; see S3 for what it risks.

## 9. The test: what it does not test

Both the copy as given and the corrected build pass `tests/desk_feed_smoke.py` with the same figures (19,020
checks; 70 of 70, 49 of 49, 68 of 68, 38 of 38). So the test cannot tell them apart.

My own planted-fault copies of the corrected build, run through the builder's unchanged test groups
(scratch/m_mutants.py; a copy counts only when a check fails): **41 copies, 17 caught, 24 not caught.** Ten more
copies I had written changed nothing a rule or a count depends on and are withdrawn (not counted).

| Not caught | Does the code have the fault? |
|---|---|
| M1 words of one or two characters dropped | copy as given: YES. Corrected: no |
| M2 every name of the filing given to each identifier | copy as given: YES. Corrected: no |
| M3 the month text handed to `panel_companies` | copy as given: YES. Corrected: no |
| G2 words of one character dropped; G3 words cut to four characters | no |
| G8 OpenFIGI's empty name replaced by the company's own (artificial) | no |
| N1 names as filed taken from the data-set filings only; N2 only the first name kept | no (run to be sure, k_names_e2e.py: a name that only an EDGAR filing carries, and a name that only the newest quarter carries, both reach the guard) |
| T1 an answer without a company does not replace an old match on reload; T2 an old match refused at the first run keeps its company | no |
| E6, E7 the 2% share taken of the filings read now / still to read; E12 the share bound switched off where the limit is applied | no |
| E8 a fault filed on the scan day not counted; E9 one filed on the newest data set's last day counted | no |
| C1 a control answered with data but no ticker counts as a security | no |
| the limit's status line printed without the EDGAR step (named "S1" in m_mutants.py; not the finding S1) | no |
| seven gaps of the fourth pass, rebuilt (S7) | no |

The most dangerous of these are the first three, because each leaves a guard that looks built and is not, or a
status that looks corrected and is not; the copy has all three. After them N1 and T1/T2: the guard's input and the
first run on an old cache are tested by one case each, both on the easy side.
Caught (17): the raw name split without the feed's cleaning; choice 2 turned round, both halves; every name must
share; OpenFIGI's name used only when no name was filed; a guard refusal dated a day early; an old match asked
only after 30 days; an old match still given to the rules; a form reason honoured on every letter-first
identifier; a "final" line without its reason word; the two controls in two requests; the control before the
look-ups are over; the stored record without its reason, without its filing day, with its first reason; "read
error" under another word; signals written although the limit is exceeded.

## 10. What I ran, and what I could not check

Ran: `python3 tests/desk_feed_smoke.py` on scratch/repo_run (the copy) and on scratch/repo_fixed (three lines
corrected): both OK, figures above. Own scripts in scratch: hashtry.py, ref.py, world.py (loads the smoke test's
invented world without running its cases, and the modules of 1.3.0), a_limit.py, b_prune.py, c_control.py,
d_final.py, e_guard.py / e_guard2.py, f_e2e.py, g_edgar_e2e.py, h_fuzz.py, i_equal.py, j_m2_size.py,
k_names_e2e.py, m_mutants.py, t_transition.py; corrected files in scratch/fixed. The old test against the new
one, line by line: 12 old lines changed (the version, five fixture lines, the invented name, the three case
lists, two anchors), none dropped; 267 checks written in the old file, 314 in the new.

Could not check: OpenFIGI and the SEC themselves; the real cache (whether old "final" lines exist; what the
services answer today for the 4,150); the guard on real names (how many of the stock identifiers it refuses with
any name as filed; how many of other types); run time and memory on real sizes; the workflow on the runner; the
builder's brief and any list of unclear points (not in the copy). My token use is not visible to me.

## In plain terms

The copy I was given has three wrong lines. One makes the new name check ignore short words, so a two-letter
company name always passes and a real match can be thrown out. One hands the check the names of everything else
in a manager's filing, so it almost never refuses anything. One leaves an old counting fault in the status page
uncorrected although the note says it was fixed. The project's own test passes with all three, which is the
second thing to fix. With those three lines put right, the files are exactly the ones the builder's note
describes, and that version does what the written rules say: I rebuilt each new rule myself and found no
difference in about a million invented cases, and old and new give the same signals except where the name check
refuses a company. Three things should be settled before the feed runs with nobody watching: the new limit for
unreadable SEC filings does not count two kinds of failure, so a month can still be called finished without its
newest filings; if the limit is hit through one kind of error it never clears by itself; and the first run of
the new version asks the look-up service again about every company it already knew, so that run should be read
against the old counts before it is trusted.

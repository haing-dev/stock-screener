# Build note: seal follow-up (b3_datacheck_v3, check M1, check M2, the five test additions)

Builder: Opus (neither proposer, referee nor checker). Date 2026-12-28 UTC. Branch `agents/seal_fu` from origin/main
076fcc0. Object: gm/CHANGES.md FIRST entry "data: seal gap closed ..." item 7 / RESULT (f) (b3_datacheck_v3), and the
open items of the code check docs/research/b3/CHECK_SEAL_CODE.md: M1 (build_engine.py), M2 (seal_coverage.py), S1 (five
test additions to seal_rebuild_smoke) and the six missed plants of its section 6. Nothing was queued, nothing ran on
the PC, no workflow or deploy was started, no list, lock, reader or registered job was changed
(`b3_datacheck_v2.py` a8474fdb...607228 and `seal_rebuild_v1.py` 5bd1ee2d...789e8725 unchanged). No value, level,
return or statistic of any market was read, computed or printed: every test uses invented data.

## 1. Files

| file | what |
|---|---|
| `tools/bbgq/jobs/b3_datacheck_v3.py` (new) | B3 stage 1 on lock v3 / v6 (entry item 7); VERSION `b3_datacheck-3.0.0` |
| `tests/b3_datacheck_v3_smoke.py` (new) | its smoke (invented stores; 60 checks) |
| `tools/bbgq/build_engine.py` | M1: ships the FROZEN old lists into `engine_pkg/lib` and refuses otherwise (`copy_libs`, `check_shipped_lists`) |
| `tests/build_engine_lists_smoke.py` (new) | M1 smoke (12 checks) |
| `tools/bbgq/seal_coverage.py` | M2: `seal_coverage-1.1.0`, fails closed on local-rate forms and lower-case tickers |
| `tests/seal_coverage_smoke.py` | + V5 (6 checks) |
| `tests/seal_rebuild_smoke.py` | + S1a-S1e (the five test additions; 6 checks) |
| `tests/run_tests.py` | runs `b3_datacheck_v3_smoke.py` and `build_engine_lists_smoke.py` |
| `docs/research/b3/PROPOSAL_LIST_LOCAL_RATES.md` (new) | draft for a referee: the list change local-rate codes would need (proposal only) |
| `docs/research/b3/BUILD_SEAL_FOLLOWUP.md` | this note |

## 2. Hashes

| file | sha256 |
|---|---|
| `tools/bbgq/jobs/b3_datacheck_v3.py` | `7b1b0b18182e0c8623ca49671ee6a4490e97531ecc007be541fc7eb78e1b1e14` (62,671 bytes) |
| `tools/bbgq/seal_coverage.py` (1.1.0) | `0ccf532c67f2a48bd14435d308e66a569ebf06285661dc98f6d0d8dee0db5592` (was 42b02da1... at 1.0.0) |
| `tools/bbgq/build_engine.py` | `7192f213a4d6779e194e5785b5d4c644c22746f756c36bf9225ab4572f02be4b` |

Pins inside v3: lock v3 `72e17ccd...849e5c627`, lock v6 `6dd796ae...d6c46e4d` (= `docs/research/bbg/LOCK_v3.json`,
`docs/research/lseg/LOCK_LSEG_v6.json`, checked by the smoke), Bloomberg list `c2b9d0a0...d1886cdb`, LSEG list
`57c828a6...ed1e039b`, readers `0b26bb21...ca8e6351` (bbgdata-1.2.0) / `0d1b500d...e16198de` (lsegdata-1.0.0), seal date
2010-12-31; information only: the recorded v2 report `a5f0e46b...0bf82eec7a` (STAGE1_RESULT_2026-12-22.md).

## 3. Choices the entry and the check do not settle (numbered)

1. Where v3 finds the NEW lists: `local\work2\config\untouched_markets.csv` and `lseg_untouched.csv`, i.e. the very
   files the v3 / v6 build used (seal_rebuild_v1 wrote them; its G4 proved the manifests' config hashes = the new
   hashes). v3 requires each file's sha256 = the pinned new hash AND = the hash in its store manifest's config. Not
   embedded in the job (374 rows would bloat it and duplicate the PC copy); local\lib is never read (not even for
   reader versions).
2. Reader versions come from the store manifests (`code_version`, shape-checked) and the manifests' `code_sha256` is
   a pin (= the registered reader hashes). v2 read `lib\*.py` as text.
3. work2 = `<parent of BBG_WORK>\work2` (the rule seal_rebuild_v1 used to build it). BBG_WORK itself is never opened;
   it is the only environment variable read.
4. "Refuses when a pin differs" = ONE line `DATA CHECK REFUSED | <pin> | differs from the registered value`, exit 0,
   nothing else printed (v2 printed MISMATCH and went on). Pins in a fixed order: lock v3, lock v6, both catalog hashes,
   both seal dates, both reader hashes, the two config-list hashes and the two manifest list hashes.
5. Related instruments: a Bloomberg list row whose reason holds "(related instrument)" -> kind `related`, role
   `related`; LSEG: `HP:KTBc1`, `HP:10TBc1`, `HP:LKTBc1` always (so an absent row is named) plus every other catalog row
   matching `(KTB|10TB|LKTB)C\d+` (Korea) or `LCCC\d+` (London cocoa) as related ROW lines. Related rows print `enough`
   `-`, the note "related instrument: information only, never a B3 candidate", never serve a rule (skipped in the
   MARKET step), and their held-back flag is still checked (`flag missing` if 0).
6. London cocoa on LSEG: its list line is the general commodity pattern (reason "... futures contract", no
   "(related instrument)" tag); v3 treats LCC as related because item 7 says "LCC to cocoa" and the ruling's section 3
   names London cocoa a related instrument. (See Unclear U1.)
7. `lseg_market_of` widened to the registered pattern forms (`<CC>\d+Y[A-Z]*=RR`, Datastream `BM<cc>\d+Y` of the 19)
   and LCC; so the EXTRA LSEG lists and the "not flagged" seal warnings cover any LSEG code of the 45 (v2: RUB and
   `YT=RR` only). These are not ROW lines and do not enter the comparison.
8. Comparison with v2: key = (market, source, where, code, field), multiset; compared cells = class, kind, role, per,
   status, first, last, months, to2010, from2011, missing, gap, identity, enough, note. EXPECTED = a row only in v3 with
   role related. Everything else (a differing cell, a row only in v2, a non-related row only in v3, a differing MARKET
   line) counts as "beyond lock and related lines" -> `COMPARE_VERDICT | DIFFERS ... not accepted, recheck (entry item
   10)`. "Lock lines" read as the META lock / catalog / list lines, which are not compared. v2's report is read only
   if it starts `=== b3_datacheck_v2 ===` and holds `SELF-CHECK PASS` (else "not usable"); at most 5 MB; a v2 cell is
   reprinted only if it has its column's shape (else `[withheld]`), v2 notes never.
9. Probes widened from six to nine (`LKTBC1`, `BMKO10Y`, `LCCC1` added).
10. M1: `build_engine.py` ships `tests/data/untouched_markets_lockv2.csv` / `lseg_untouched_lockv5.csv` under the lib
    names, checks their sha256 before copying and both shipped files again after `copy_libs` and once more just
    before DEPLOY.txt is written; LIBS and the LSEG copy loop name no list (a list added to LIBS stops the build).
    Shipping from tests/data rather than a second frozen copy under tools/: one copy, already pinned by four smokes.
11. M2 recognition (all fail closed, i.e. printed NOT covered unless a registered list covers them): Bloomberg swap /
    OIS prefixes of the 19; a developed prefix list taken from the repo's requests (US EU EE BP JY SF CD AD ND NK SK DK
    HD SD IS) plus BB (Australia BBSW: found when the 65 templates were run; first run gave 2 NOT covered); any other
    prefix -> "unsure"; Bloomberg money-market roots of the 19; Datastream `EC<3 letters><tenor>` with a code of the 19
    -> that market, a known developed code -> ignored, any other -> "unsure"; Workspace KRW / BRL / MXN / ZAR codes with
    a rate word and the fixing roots; catch-all ISO code of the 19 + rate word -> "unsure". Case: tickers recognised in
    any case, COVERED only by their exact string (bbgdata flags the exact string, so `ke1 comdty` is NOT covered).
    China's repo fixing (CNRR) is recognised as a local rate (the policy-rate boundary is a referee point, proposal
    section 3.1).
12. The coverage script's VERDICT wording and exit codes are unchanged; "unsure" codes print as market
    `unsure: local-rate form of the 45`.

## 4. Tests (run 2026-12-28 on the branch; the full suite was NOT run, as instructed)

| smoke | result |
|---|---|
| `b3_datacheck_v3_smoke.py` (new) | OK, 60 checks: P0 clean run, P1 related rows and Korea / cocoa mapping, P2 seal warnings, P3 guard (opens exactly the 6 work2 metadata files, the 2 work2/config lists and the v2 report; nothing in local\work or local\lib; no table, no Panel), P4 eleven refusals, P5 not complete, P6 no-value guard, P7 v3 beside v2 (clean: 487 rows same, 18 related only in v3, verdict "= v2"; not found; not usable; a changed cell, an extra v2 row, a missing v2 row, a changed MARKET line -> DIFFERS), P8 runner form (pandas / numpy blocked), P9 static |
| `build_engine_lists_smoke.py` (new) | OK, 12 checks (E1-E5) |
| `seal_coverage_smoke.py` | OK, 17 checks (+V5: 6) ; all 65 request templates: exit 0, 837 recognised codes (= 1.0.0) |
| `seal_rebuild_smoke.py` | OK, 56 checks (+S1a-S1e: 6) |
| `seal_lists_smoke.py` | OK, 24 |
| `b3_datacheck_smoke.py` (v2, unchanged) | OK, 118 |
| `b1_curve_smoke.py`, `b2_batch_smoke.py`, `postb2_smoke.py` | PASSED (unchanged; they pin the old list hash) |

## 5. Planted faults (one text change each, scratch copy, the named smoke run; script kept at /tmp/seal_plants/run_plants.py)

The six plants the check's tests missed (section 6), re-planted after the S1 additions: J4 (G2 size only) caught by
S1a; J8 (G6 keys not compared) S1b; J10, J11 (G7 reasons) S1c Bloomberg / LSEG; J13 (G9 count only) S1d (the first
S1d planted a warning on the old side only, so the count differed and J13 slipped; rewritten to plant one warning on
each side: caught); J20 (REG 169 -> 170) S1e. **6 of 6.**

Own plants, 17: v3 A1 lock v2 pinned (P9d), A2 related rows not classified (P1a, P1e), A3 lists from local\lib (the
pin refuses), A4 config-list pin skipped (P4), A5 related rows judged as candidates (P1b), A6 every v3-only row
"expected" (P7j), A7 v2 cells reprinted without shape check (P6e), A8 LCC not mapped (P1c, P1g); M1 B1 new LSEG list as
frozen source (stop), B2 check does nothing (E4), B3 final check removed (E5); M2 C1 Poland prefix dropped, C2
case-sensitive tickers, C3 coverage folds case, C4 unknown EC not unsure, C5 EC codes of the 19 not mapped, C6 BBSW
treated as EM (all V5). **17 of 17.** Total 23 of 23.

## 6. Not done

- No PC run of v3, no queueing, no recheck (entry item 7 asks for a short independent recheck before queuing).
- No list change for local rates: only the proposal (a referee rules; it may need the user's word).
- The full test suite (tests/run_tests.py) was not run (instruction: shared cores). The two new smokes are listed in it.
- No engine deploy (none needed; M1 now allows one).
- gm/CHANGES.md and CLAUDE.md are not edited (the lead pastes RESULT (f) after the run).

## 7. How the lead queues v3, and what its report may hold

Before: the short independent recheck of v3 (entry item 7). Then:
1. Copy `tools/bbgq/jobs/b3_datacheck_v3.py` under a NEW unique outputs name, write it to
   `Documents\WRDS results\local\jobs\b3_datacheck_v3.py`, read it back and compare sha256 with
   `7b1b0b18182e0c8623ca49671ee6a4490e97531ecc007be541fc7eb78e1b1e14` (the job also prints its own sha256).
2. Needs on the PC: `local\work2\bbg`, `local\work2\lseg`, `local\work2\config` (built 2026-12-27) and, for the
   comparison, `local\results\b3_datacheck_v2.txt` (sha256 a5f0e46b...). Nothing to deploy to local\lib; stdlib only;
   no WRDS / LSEG / Bloomberg access; seconds.
3. Report `local\results\b3_datacheck_v3.txt`. It holds META lines (versions, hashes, lock ids, guard counts,
   seal_warning words), MARKETS, FARPOINT, ROW (names, YYYY-MM dates, month counts, status / identity words), MARKET
   rule words, NOTE, REPLACE, SUPPORT, EXTRA, COMPARE lines, TOTAL, VERDICT, SELF-CHECK. No value, level, return or
   statistic. Like v2's, the FULL report stays on the PC / private notes (the decision of 2026-12-21, check S6); the
   public repo gets a summary + its sha256.
4. Expected on the real stores: `VERDICT | locks as registered`; related ROW lines = 14 Bloomberg (KE1, KAA1, QC1-QC12)
   + KTBc1, 10TBc1, LKTBc1 + the LCC rows of the LSEG catalog (lock v6 stores LCCc1-c3); every related seal_warning
   "held-back flag yes" (LKTBc1 status empty); Bloomberg related catalog rows 18, all yes; the nine probes covered;
   `COMPARE_TOTAL | rows same 487 | differ 0 | only in v2 0 | only in v3 related <n> | only in v3 other 0 | MARKET lines
   differing 0` and `COMPARE_VERDICT | v3 candidate table = v2 beyond lock and related lines`. Anything else: entry
   item 10 (not accepted, recheck). A REFUSED or NOT COMPLETE line: nothing to read; report the pin / input named.

## 8. Draft of RESULT (f) for the entry (the lead fills the brackets and pastes; NOT written into gm/CHANGES.md)

RESULT (f) b3_datacheck_v3 (entry item 7). Build `agents/seal_fu` (<commit>, note docs/research/b3/BUILD_SEAL_FOLLOWUP.md):
job tools/bbgq/jobs/b3_datacheck_v3.py, sha256 7b1b0b18182e0c8623ca49671ee6a4490e97531ecc007be541fc7eb78e1b1e14
(b3_datacheck-3.0.0; reads local\work2 and work2\config only; pins lock v3 / v6, the new list hashes and the reader
hashes, refuses otherwise); smoke tests/b3_datacheck_v3_smoke.py 60 checks; planted faults 23 of 23 (with M1, M2 and
the five test additions). Check: <file>, <verdict>. PC run <date / time>, <s> s, report sha256 <...> (full report
private). Seal warnings: related instruments <n> named, held-back flag yes <n> / no <n>; Bloomberg related catalog rows
<18>, yes <18>; probes 9 of 9 covered; LSEG codes of the 45 not flagged: <list or none>. Comparison with v2 (report
a5f0e46b...): rows same <487>, differ <0>, only in v2 <0>, only in v3 related <n>, only in v3 other <0>, MARKET lines
differing <0>: <"= v2 beyond lock and related lines" / DIFFERS -> recheck>. In plain words: <the check of the 45
markets gives the same answer on the new stores as on the old ones; the only new lines are the Korean bond futures and
London cocoa futures, now listed as held back and as information only>. Check items M1 (build_engine ships the frozen
old lists; tests/build_engine_lists_smoke.py) and M2 (seal_coverage-1.1.0 fails closed on local-rate forms and
lower-case tickers) are closed in the same build; the list change for local rates is a proposal
(docs/research/b3/PROPOSAL_LIST_LOCAL_RATES.md) awaiting a referee.

## 9. Unclear (built to the most literal reading; not decided here)

- U1. LCC as "related": item 7 maps LCC to cocoa, but the LSEG list holds London cocoa under the general commodity
  pattern, not a "(related instrument)" line. v3 prints LCC rows as related (information only). If the referee meant
  LCC rows to be ordinary set-aside candidates of cocoa, v3's kind word for those rows is wrong (no rule word changes:
  related rows serve nothing, and cocoa's rule words in the mock equal v2's).
- U2. The check's M2 asks to "recognise" the forms; the referee's line (section 2) puts local-currency rates "at any
  tenor" inside the set-aside but lists policy rates as country statistics outside it. Money-market and repo fixings
  sit between; the script treats them as inside (fail closed). The boundary is open point 1 of the proposal.
- U3. Item 10's "beyond lock and related lines": read as described in choice 8. If "lock lines" was meant to include
  any ROW difference caused by the lock change, none is expected anyway (G7 proved only the 18 + 3 related rows
  changed in the catalogs).

## Round 2 (2026-12-28, after docs/research/b3/CHECK_SEAL_FOLLOWUP.md: MUST 1 and the S2 test gaps)

Not changed: `tools/bbgq/jobs/b3_datacheck_v3.py` (still 7b1b0b18...1e14, queued as checked), both registered lists
(c2b9d0a0... / 57c828a6...), every registered job. S1, S3, S4 wait for v3.0.1.

**MUST 1: `tools/bbgq/seal_coverage.py` = `seal_coverage-1.2.0`** (sha256
`5e817f4e4c3271e5e02a555a3846e46fb103c9b1f91abe61e742defb39a3369f`), fail closed without a list of forms:
- (a) every code of a file is printed by NAME in one class: `CODE` (one of the 45 / related: covered or NOT covered;
  or `unsure`, NOT covered), `HELD` (not recognised but held back by a list row / pattern), `OUTSIDE | <rule>`. A code
  without a letter prints as `[number]`; a bare code in a list needs a letter (a number in a cell is never read as a
  code). "may be given out" only when no code is NOT covered.
- OUTSIDE only by a stated rule (docstring, in order): O10 exact names reviewed one by one, with reasons, in the new
  file `tools/bbgq/seal_coverage_outside.csv` (221 names: country statistics and policy rates of the 19 as the request
  labels name them, MSCI / equity indexes, BCOM composites and non-11 single indexes, hard-currency CDS, KRW / BRL NDFs,
  US statistics, equities, field fragments; pinned sha256 `9155c4d3...71684b2`; another file = refusal, exit 1); never
  outside: roots OD / PREDI / KRBO and `<prefix of the 19>FR|BS|DI`; O1 futures roots reviewed as outside the 45
  (Bloomberg with yellow key); O2 FX of currencies outside the 15; O3 developed rates / yields; then, only without a
  token of the 45: O4 fragments, O5 numbers / US ISIN / equity RIC, O6 hard-currency credit, O9 no token.
- (b) tokens of the 45 (make a code "unsure" unless O10 / O1-O3 apply): a country prefix of the 19 at the start (ISO2,
  Datastream, Bloomberg forms: KR KO KW CN CH CC IN IR ID IH TH TB MY MR TW TA NT PH PP BR BC MX MP CO CB CL PE PS ZA SA
  PL PO PZ HU HN HF CZ CK TR TK TY RU RS RR), a currency code of the 15 + 19 anywhere, a commodity-index / LME code of
  the 11.
- Also fixed: Workspace LME continuations (`MALc1`, `MZNc1`, `MNIc1`) were not recognised by 1.1.0.
- THE TEMPLATES: 64 of 65 give exit 0. **`docs/data_requests/lseg_pull_2026-11-12/P2_probe_futures_indexes_econ.xlsx`
  gives exit 2: `MALC1` (aluminium), `MNIC1` (nickel), `MZNC1` (zinc) = LME contracts of three set-aside commodities,
  held back by no list pattern.** The probe was pulled on 2026-11-12 (probe 2 reported LME not available on LSEG) and
  is not an L pull file of lock v5 / v6 (its warning "not read (not an L pull file)"). Template not edited; for the
  lead / a referee (a list pattern `^C?M(AL|ZN|NI|PB)...` would be a registered list change).
- Choice: an exact reviewed name (O10) wins over the always-suspect forms (CNFREXPY / CNFRIMPY = China exports /
  imports statistics, MXFR = MSCI France carry an `FR` after a prefix of the 19). CHRR7D ("PBoC 7d reverse repo") and
  MXONBR ("Banxico target") are reviewed as policy rates because the request labels name them so.

**S2 test gaps (tests only):** v3 smoke + lock-file-differs (both stores), LSEG seal-date pin, V13 (an unflagged code
of the 45 with an odd shape is never printed; as queued, `[withheld]` is not allowed in a META line, so the self-check
refuses the whole report: fail closed, no leak, but the report is lost: a point for v3.0.1); seal_coverage V6 +
`TYSO1 Curncy` (OIS form); build_engine_lists E5 now by `ast` (a commented-out call fails it).

**Tests (touched smokes only):** seal_coverage_smoke 39 ok (+ V6: the checker's 12 codes one by one, unrecognised plain
codes with a token, OUTSIDE O9 by name, numbers withheld, a tampered reviewed file refused, every template code printed,
64 templates exit 0, P2 exactly the three LME codes); b3_datacheck_v3_smoke 64 ok; build_engine_lists_smoke 12 ok;
seal_lists_smoke 24 ok; seal_rebuild_smoke 56 ok.

**Plants (scratch copy, one line each): 14 of 14 caught** = the checker's coverage misses and test gaps (C3 OIS form,
catch-all off, OD / PREDI / KRBO not suspect, V1, V2, V13, B4) + 7 own (reviewed names not first, reviewed-file pin
skipped, number guard removed, country prefix dropped, verdict tolerating three NOT covered, uncovered recognised codes
sent to the outside rules, LME fix reverted).

**For RESULT (f) / the recheck:** seal_coverage-1.2.0 must be rechecked (short) before use on a real request file.

## Round 3 (2026-12-28, after the RECHECK of CHECK_SEAL_FOLLOWUP.md: RM1, RS1, RS2)

`tools/bbgq/seal_coverage.py` = `seal_coverage-1.3.0`, sha256 `b0a2a8582788228de335c4b75828841dd857344bade153a411e344364e5c3f4a`, a STRICT ALLOW-LIST: a code clears only
by (a) a registered list row / pattern (covered, HELD), (b) its exact name in the pinned
`tools/bbgq/seal_coverage_outside.csv` (O10), (c) a rule that names no instrument (O4: LSEG field names, formula
fragments), or one of the reviewed definite rules kept from 1.2.0 (O1 reviewed futures roots, O2 FX of currencies
outside the 15, O3 developed rates / yields, O5 US ISIN / US-exchange equity RIC, O6 hard-currency credit). RM1: O9
("no token") no longer clears, it prints "unsure", NOT covered; RS1: a numeric code (e.g. in a DSGRID formula) is
"unsure" too; a code without a letter prints as `[number]` on every line.

Outside file: sha256 `410cde05dbc178f7166a7bb1da7f68c34d9051047609a1305b4325bf55e0a1d4`, **1,287 rows** = the 221 reviewed rows minus the three duplicates (RS2: CNFREXPY,
CNFRIMPY, MXFR) and minus the three doubtful rows (CHRR7D, MXONBR, CHLR12M Index: now "unsure", for the referee)
= 215, plus 1,068 O9 names of the 65 templates with the reason "request template code, read in the recheck of
2026-12-28" (the 1.2.0 code finds 1,068 distinct O9 names; the checker counted 1,074: the six-name difference is not
traced; no template code is left unsure except the three below), plus 4 numeric codes of two equity templates
(0000320193, 524908100, 4297651992, 992816; reason "request template numeric code ..., read in round 3"). Pinned in the
script (OUTSIDE_FILE_SHA) and in the smoke.

TEMPLATES (65): 63 give exit 0. Exit 2: `2_Bloomberg_econ_policy_monthly.xlsx` (CHLR12M Index, CHRR7D Index,
MXONBR Index, unsure, because the lead removed them from the outside file for the referee) and
`P2_probe_futures_indexes_econ.xlsx` (MALC1, MNIC1, MZNC1, LME aluminium / nickel / zinc, NOT covered). No template
or registered list edited; b3_datacheck_v3.py unchanged (7b1b0b18...).

Smoke (touched only): seal_coverage_smoke OK (V6: the checker's 12 codes and the 8 RM1 codes each NOT covered, RS1
numeric code unsure as `[number]`, invented never-seen codes unsure, a covered + pinned-outside file passes, the same
file plus one never-seen code is blocked, the outside file 1,287 rows / no duplicate / pinned hash / none of the
doubtful, RM1 or LME names; the templates as above); seal_lists, seal_rebuild, b3_datacheck_v3 smokes OK.
Plants (scratch copy, one line each): 7 of 7 caught = the recheck's misses (O9 clears again; numbers clear again) + 5
own (outside-file pin skipped, number guard on CODE lines removed, unsure counted as covered, every unrecognised
code HELD, fragment rule matching everything).

Unclear: the lead's "no other default clears a code" is read as O9 and O5-numbers; O1-O3, O5 (ISIN / RIC) and O6 are
kept as reviewed definite rules (step 2 counts only the O9 names; dropping them too would need about 20,000 template
names in the outside file). A recheck of 1.3.0 decides whether they stay.

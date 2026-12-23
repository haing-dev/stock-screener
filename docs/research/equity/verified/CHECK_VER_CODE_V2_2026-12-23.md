# Check of commit 6ba1677 (against 4024efd): says-and-does screens, version 2

**Verdict: APPROVED WITH CORRECTIONS.** The code is correct: the sixteen figures are unchanged, sg and opm follow spec 10a, the hashes hold, and the ledger never rewrites or drops anything. The two MUST items are page text only, and neither changes a hash. The Hohn sector rule needs a decision before 2026-12-31, because after that date a change to its ranges counts as a new version.

## MUST (fix before the screens run on the site)

**M1. tools/equity/verified/sectors.py:26-35 (HOH): the page text and the SIC ranges disagree.** The label and the "why" line say wireless telecom and insurers are left out. What the ranges actually do:
- **Wireless (4812 only).** Verizon and AT&T file under 4813, so the two largest US wireless carriers pass the rule. Only T-Mobile and US Cellular (4812) are excluded.
- **Insurance (6311-6323, 6325-6411).** This leaves out 6324: UnitedHealth, Elevance, Cigna, Humana, Centene and Molina are insurance carriers and they pass. It keeps 6321 (accident and health insurers). It also excludes 6411, which is insurance brokers and agents (Marsh, Aon, Gallagher, Brown & Brown, WTW). Brokers are not insurers.
- **Car making (3711-3716).** This also takes in truck makers (PACCAR), trailers (3715, Wabash) and motor homes (3716, Thor, Winnebago). It leaves out tyres (3011, Goodyear) and motorcycles (3751).
- **Utilities.** 4991 (cogeneration and independent power, e.g. AES) is not excluded, although the text says "all electric and gas utilities are left out".
- **Airlines.** 4522 (non-scheduled air transport: Atlas Air, charter and helicopter operators) is not excluded. Correctly left in: 4513 air couriers, 4581 airports, 58xx restaurants, 5500-5599 car dealers (excluded as retail), 4922-4923 gas transmission, 4941 water.
- **Retail.** 5961 excludes Amazon; say so.

Fix, one of two:
- (a) Before 2026-12-31, change the ranges: add 6324, drop 6411, consider 4991, 4522, 3011 and dropping 3715-3716. Then rebuild v_hoh's hash and update PIN_SPEC. The screen has never been live, so this is free.
- (b) Keep the ranges and state in the label and the "why" line what stays in: carriers filed as telephone companies (Verizon, AT&T), health plans, and power producers. Also state that brokers and truck and RV makers are excluded.

Codes added need the section 6 check (at most 5% of his purchases), which I could not run.

**M2. tools/equity/verified/make_text.py:52: the rule title "Sales grew last year" says more than the rule.** The rule only asks for sales growth above the sector middle. In a sector where most companies shrank, a company whose sales fell passes. Fix: use a title like "Faster sales growth last year". The why line for sg, "year after year", also claims more than a one-year figure. Text only, no hash change.

## SHOULD

1. **screens/run.py:340 with record():445-447, a rule change after formations exist (case iv).**
   Old-rule formations stay in `have` (right), but `replay()` tags every quarter-end from LIVE_FROM "live record", so the page would show the new rules' re-run as sealed lists that were sealed under the old rules.
   - Not reachable now. Fix: tag a quarter live only when the ledger holds a formation with the current hash.
2. **screens/run.py:413-415: the counts in `earlier` add up every version.**
   - `snapshots` and `formations` are the totals of the whole ledger. After two changes, the entry for B says 4 snapshots and 1 formation, of which only 2 snapshots were B's. The log line repeats the wrong count ("the 4 snapshots ... of the earlier rules").
   - Fix: count only the entries where `sha_of(x) == the old hash`.
3. **record(): `first_sha` is right in every reachable case.** Only a return to an earlier hash (A->B->C->A, impossible while `v` is hashed) would mix A's legacy snapshots back in. Worth a comment.
4. **Deploy deadline for the labels.** "before it formed a list" (make_text.py) is fixed text. It stays true only if this commit is on the runner before the first run that reads the 2026-12-31 scan. Otherwise version 1 seals the 2026-12-31 formation. `status()` also never prints `earlier`; adding one line would keep the version 1 record visible on screens-status.
5. **ver.py:190: sg goes through `base.cagr`.** When the latest revenue is negative it returns -1.0, not cur/prior - 1. A prior year of zero or below gives missing; spec 10a says nothing about that case. The effect on ranks is negligible. Note it in the spec or the module docstring.
6. **Other overclaims:** v_kan one_line "no loss years", "no rise in the share count" (from version 1); v_hoh one_line "almost no loss years", "Large companies"; v_hoh sector "plain" "... and electric and gas utilities" should read "or".
7. **Tests: the case that matters most is not covered.** The rule-change test (o4) runs on snapshots that the new code wrote, which already carry `recipe_sha`. The production path, version 1 snapshots of screens-1.2.0 without `recipe_sha`, then a change on the same scan day, has no test. My simulation shows it works (below). Add it, together with a replay-tag test after a change once item 1 is fixed.

## A-G in short

- **A. ver.py**
  - The only changes are additions: the sg and opm lines and two ACCOUNT_KEYS entries. No existing assignment or input was touched.
  - Old code (worktree at 4024efd) and new code on all 38 sample filings x 4 dates (152 company-dates): **0 differences in any existing field**.
  - sg is non-missing in 125 cases and exactly matches rev(L)/rev(L-1) - 1. opm is non-missing in 121 cases and exactly matches op_t/rev_t. Ten cases use the pre-tax-plus-interest fall-back, the same op_t as `ey`. Missing behaviour: no figure when accounts are stale, revenue is missing or not above zero, or op_t is missing.
  - `spec_hash`: old and new code give identical hashes for all six specs and for the four version-1 criteria under `earlier`. These match the old file and PIN_V1. v_zla is unchanged (64cb0f5c...).
- **B. record()**
  - (i) Recipe unchanged, old ledger: same output as before. A same-day run compares with the previous snapshot; a new day adds a snapshot and compares.
  - (ii) Recipe changed: on the same day, `earlier` is appended once, the new snapshot is added on the same scan day, changes = None and the summary shows only the new snapshot. A second run that day changes nothing (changes None). On a new day the comparison is only with the new-rule snapshot.
  - (iii) kan: its RECIPE_SHA has been constant since 1.0.0 and its 1.0.x ledger carried a recipe_sha, so no false change.
  - (iv) See SHOULD 1.
  - Nothing sealed is rewritten or dropped. No list of the earlier rules reaches `changes`, `snapshots` or `formations` of the summary.
- **C.** app.js uses only `record.changes` and `formations.length` (`earlier` ignored); tabs follow `order`; rule ids equal RULES for all six specs; `status()` reads filtered lists. screens.yml needs no change.
- **D.** See M1.
- **E.** No purchase statistic of any investor in the five files; NO_HISTORY figures are the pooled ones already public. sectors.py states verdict thresholds ("at most 5%", "fewer than 80%"): verdicts, not figures; "confirmed / not confirmed by rule 6" would be safer.
- **F.** Criteria, sides and A/B source lines agree with verified.json; "Second version" labels match `EARLIER.change`. Overclaims: M2, SHOULD 6.
- **G.** `python3 tests/screens_smoke.py` ends with **SCREENS SMOKE OK**. make_spec and make_text rebuild both files byte-identical (git status stays clean). Most important gap: SHOULD 7.

## What I ran

The diff; ver.py, record(), replay(), site_data(), status(), app.js read; old-vs-new worktree (removed) on measures and hashes; formula check of sg/opm; ledger simulation /tmp/check_v2/rec_sim.py (cases i, ii on a legacy ledger, iv, A->B->C->A); the smoke test.

## What I could not check

The 5% check per Hohn code and the version 2 verdicts (private tables); the real encrypted ledger; deploy timing; the full tests/run_tests.py suite.

---

## What was done about it (lead, 2026-12-23, before the new versions ran on the site)

- **M1, done (ranges and text).** Insurance = the companies that underwrite risk (6311-6323, 6331-6399); health plans
  (6324) and insurance brokers (6411) stay in. The car industry = car and truck makers, parts, tyres, motorcycles
  (3711, 3714, 3011, 3751); makers of truck bodies, trailers and motor homes stay in. Airlines now include charter
  (4522). Telephone carriers = 4812 and 4813 (he says wireless; the code does not separate it). Electric and gas
  utilities now include power producers (4991). The page says where the codes draw the line, and that retail
  includes online retail. Every exclusion was checked again against the private industry table by the rule of spec
  section 6: each is confirmed. The hash of `v_hoh` changed (4b92e43a... of the commit checked -> 4955c0af...) before
  the screen ever ran on the site; the test pin follows; the rehearsal was repeated.
- **M2, done.** Title "Faster sales growth last year"; "year after year" removed.
- **SHOULD 1, done.** `screens/run.py` `_quarters()`: with a ledger summary, a replay quarter is tagged live record
  only when the ledger holds a list of that day sealed under the current rules (site payload and status text).
- **SHOULD 2, done.** An `earlier` entry counts the snapshots and formations of its own rules only.
- **SHOULD 3, done.** Comment: the version number is part of the hash, so the rules cannot return to an earlier hash.
- **SHOULD 4, done.** The status text names the replaced rules; the new versions went on the site on 2026-12-23,
  eight days before the first formation.
- **SHOULD 5, done.** The edge behaviour of `sg` and `opm` is written into the module docstring and spec 10a.
- **SHOULD 6, done.** One-lines of `v_kan`, `v_hoh` and `v_nyg` corrected ("few loss years", "a share count held
  down", "larger companies ... than most of their sector", cash margin named); the exclusion sentence reads "or".
- **SHOULD 7, done.** Tests added: a ledger written before screens-1.2.1 (snapshots without a recipe hash) followed
  by a change of the rules on the same scan day and a second run that day; a second change; the live tag after a
  change; the status text.
- **E, done.** `sectors.py` says "confirmed by the rule of spec section 6" instead of restating a threshold.
- Checked by the lead after the corrections: `tests/screens_smoke.py` ends with SCREENS SMOKE OK; the sixteen
  existing figures are identical to the code before version 2 on 114 sample cases; `make_spec.py` and
  `make_text.py` rebuild both data files exactly.


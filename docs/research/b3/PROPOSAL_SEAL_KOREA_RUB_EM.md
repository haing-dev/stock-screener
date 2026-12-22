# Proposal (session lead): mark Korea bond futures, rouble codes and EM yield codes as set aside

Date 2026-12-22. Proposed by the session lead; NOT approved by the lead. A referee that did not propose it rules.
Nothing below has been changed. Facts: docs/research/b3/SEAL_GAP_KOREA_2026-12-21.md (builder) and the recheck in
docs/research/b3/CHECK_B3_DATACHECK_V1.md (checker; it verified the facts and corrected its own first statement).

## 1. The user's word
On 2026-12-21 the lead asked: "Want me to put the Korean bond futures and the rouble and emerging-market yield codes to
a referee for adding to the set-aside lists, which changes the locked data lists?" The user answered on 2026-12-22:
"sure, please pull what's needed,". The lead reads this as her yes to that change if a referee approves it. The
referee rules whether that is enough for 7.14 item 6 (a change of locked data).

## 2. The gap
- Korea government bonds are one of the 45 set-aside markets (tools/bbgq/untouched_markets.csv, rows GVSK3YR /
  GVSK10YR). The Korea bond FUTURES are another instrument of the same market and are in both locks without the
  held-back flag: Bloomberg lock v2 KE1 Comdty, KAA1 Comdty; LSEG lock v5 HP:KTBc1, HP:10TBc1 (LKTBc1 is empty).
- tools/lseg/lseg_untouched.csv has no pattern for rouble codes or for EM 10-year yield codes (none pulled yet), so a
  later LSEG replacement pull for B3 would arrive visible.
- What was ever printed about the four series: dates and counts, and in tools/bbgq/results/bbg_visit_merge_v1.txt
  line 525 three flag counts over design years (KE1 JUMP(1); KAA1 SHORT, STALE(2), NONPOS(12)). No price, return or
  result. No engine run and no registered spec reads these codes (the lead searched gm/, tools/lseg/*.csv and
  docs/research/specs for the four codes: no hit).

## 3. What is proposed
1. Add to tools/bbgq/untouched_markets.csv the two rows, and to tools/lseg/lseg_untouched.csv the three patterns, as
   written in section 3 of SEAL_GAP_KOREA_2026-12-21.md (the referee checks each pattern against the codes already in
   LSEG lock v5: it must flag KTBc1 and 10TBc1 and must not flag any series a registered spec or the engine reads).
2. Rebuild both locks on the PC with the unchanged reader code (Bloomberg lock v3, LSEG lock v6); the only allowed
   differences from v2 / v5 are the config hash and the held-back flag of these rows; the build reports print the
   row-level difference as counts and codes. The new lock files (metadata only) go to docs/research/bbg and
   docs/research/lseg. No table is opened by anything but the registered readers' own build.
3. The B3 stage-1 job gets a new version with the new registered lock ids (the queued v2 runs on v2 / v5 and stays
   valid for what it counts); its seal_warning lines for these codes must then be empty.
4. Record of exposure, kept in B3's registration: the three flag counts named above were seen before the seal was
   closed; B3's run reports Korea bonds with that note.
5. Before any LSEG pull or probe of a rouble, EM-yield or Korea futures code, step 2 must be done.
6. Count: the lead's view, for the referee to judge: this closes a hole in the seal; it changes locked data (hence
   the user's yes) but no rule, measure, pass mark or verdict, and it follows no strategy result, so it does not add
   to the running count of rule changes made after a result. If the referee counts it, the count and the record page
   change accordingly.

## 4. Questions for the referee
- Are the patterns right and complete (other instruments of the 45 markets that sit unflagged in either lock: check
  the EXTRA and seal_warning logic of the stage-1 job against both catalogs' code lists in the repo's metadata)?
- May the locks be rebuilt now, while the stage-1 job v2 is queued or has just run, or must the rebuild wait for
  its report?
- Is the user's answer the yes that 7.14 item 6 needs?
- Counted or not.

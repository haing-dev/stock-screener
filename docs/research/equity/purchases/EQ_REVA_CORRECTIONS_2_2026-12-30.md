# Correction round 2 for `eq_reva` (2026-12-30)

Builder: Opus. Branch `agents/eq-reva-1.0.1` (head 64101976), commit and push after every step (`[skip actions]`).
Read first `docs/research/equity/purchases/CHECK_EQ_REVA_1.0.1_2026-12-30.md` (on main). `eq_rev.py` stays byte for
byte; no figure of T2 or of the industry block may change. Version after this round: `eq_reva-1.0.2`.

1. **Purchases without measures in the invented data.** At least one invented investor of the report test has
   profile-set purchases WITHOUT measures beside 20 or more with them. For that investor compare, line by line with
   what `eq_rev` itself prints for the same purchases: the counts line, the profile-set line, the sectors line (its
   sector shares, the share in the registered universe, both size shares), every T2 row and the whole industry block
   (its count line and every row). A fault that feeds the set with all purchases to any of these must fail.
2. **Guards and mappings, each with its own check:** fewer T2 rows than measures ("T2 rows: n of m read" raised); the
   investor list put back after an error inside the `with` (raise inside it, in `pull` and in `_build`); the job
   named for a missing set of each prefix (`ref_`, `rc_s34sec_`, `rc_`, `rev_`, unknown); the seal-cut line of
   `eq_rev.load_inputs` present in the report; the header's group label.
3. **A planted fault counts only when a behaviour check catches it:** the planted-fault run rewrites the entry's
   `code_sha256` to `seal_check.code_hash` of the changed file before each run (or runs with the seal section off),
   and reports for each fault the check that caught it. All earlier faults are run again this way; say how many of
   the 46 were caught by a behaviour check. Add the lead's three and the reader's four uncaught ones from the check
   note; every one must be caught.
4. **R3.** `report`: an investor with several filer numbers of which only some have rows prints one more line,
   "filer numbers with rows: n of m" (counts, never a number), before the profile; `pull` already prints it for the
   group.
5. **R4, R8 to R11.** The as-built note's PC step names the hash of the file as it is after this round (say "the
   whole-file sha256 printed in the report's header", and give it); the header also prints `eq_rev`'s whole-file
   sha256; a guard that refuses prints one line of reason through `out` before it raises (no figure in it); the
   as-built note says that a run of this version takes a fresh job name and that a stored but empty 13F set must be
   deleted by the lead before a new pull.
6. Seal entry, SEAL_LOG line and lock rewritten by the tools; `eq_reva_smoke`, `eq_rev_smoke`, `eq_wf_smoke` and the
   seal check of every `eq_` job pass. Report counts only: head, hashes, test counts, faults caught (by behaviour
   checks) and missed, anything not done or done differently.

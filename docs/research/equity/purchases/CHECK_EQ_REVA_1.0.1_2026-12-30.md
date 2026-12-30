# Independent re-read of `eq_reva` 1.0.1 (2026-12-30)

Reader: Sonnet, on a private snapshot of branch `agents/eq-reva-1.0.1` at 64101976 with three defects planted by the
lead (the seal pin rewritten to match, so that only behaviour checks could catch them) and not told to the reader.
FOUND: 2 OF 3. Found: the investor list of `eq_rev` not put back after an error; a missing `rc_s34sec_` set sent to
the wrong job. MISSED: the sectors line computed over all profile-set purchases instead of those with measures (a
printed figure). The reader looked at that line and judged it right; the test cannot see the difference because in the
invented data every profile-set purchase has measures. This check therefore counts only in part, and the gap it shows
is the first point of correction round 2. The reader planted 8 faults of its own: 4 caught, 4 not.

The six points of correction round 1: all built as written; the as-built note's PC step still quotes the hash of
1.0.0. The builder's planted faults: 46 of 46, but the lead's trials showed that a fault in a line no behaviour check
covers is caught only by the code-hash pin.

## Real findings

| id | severity | what |
|---|---|---|
| R6 + the missed plant | B (test) | No invented investor has a profile-set purchase without measures: the sectors line, the size shares and the industry block are never compared with `eq_rev`'s own output where the two sets differ. |
| R7 | B (test) | Nothing makes `eq_rev` print fewer T2 rows than there are measures: the guard "T2 rows: n of m read" is never triggered. |
| R1 (as a test gap) | B (test) | The error path of the investor-list swap is not tested (the code on the branch is right). |
| R2 (as a test gap) | B (test) | The job named for a missing `ref_`, `rc_s34sec_`, `rc_` and `rev_` set is not tested for each prefix (the code on the branch is right). |
| reader's faults 7, 8 | B (test) | The seal-cut line can be dropped and the header's group label changed without a failing check. |
| R3 | C | An investor with several filer numbers of which only some have rows prints no warning (the counts line gives the number of filer numbers, not how many have rows). |
| R4 | C | `EQ_REVA_AS_BUILT.md`, "On the PC": the hash to compare the lib file with is the one of 1.0.0. |
| R8 to R11 | D | The header prints `eq_rev`'s version, not its hash; a guard that refuses prints no reason into the result; the v1 job files pass the seal with 1.0.1; a stored but empty 13F set is never pulled again. |

Not checked by the reader: real data; `eq_rev_smoke`, `eq_wf_smoke`; the line-by-line equality of 1.0.0 and 1.0.1 (it
needs the repository's history, which the snapshot did not carry; the builder reports 432 of 432 lines equal).

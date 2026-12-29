# Correction round 1 for `eq_reva` (2026-12-29)

Builder: Opus. Start from main (eq_reva 1.0.0 is merged there), own branch `agents/eq-reva-1.0.1`, commit and push
after every step (`[skip actions]`). Read first `docs/research/equity/purchases/CHECK_EQ_REVA_1.0.0.md`,
V04_REGISTRATION A22 items 3 and 4, `EQ_REVA_AS_BUILT.md`. `eq_rev.py` stays byte for byte. No figure of table T2 or
of the industry block may change: show it with a test that prints the same rows from 1.0.0 and 1.0.1 on the
invented data.

1. **Per filer number (F4).** `pull`: after the pull print how many of the group's filer numbers have at least one
   row ("filer numbers with rows: n of m") and say "ALL PULLS COMPLETE" only when every number has rows and every
   needed set is present; otherwise name what is left (a count of numbers without rows, never another filer).
   `report`: an investor whose filer numbers have no row prints "NO 13F ROWS FOR THESE FILER NUMBERS: nothing can be
   said" instead of "below 20".
2. **One look per stored set (F6).** Each needed set is tried once per pull; after the pull only `reva_s34` again.
3. **The frozen list against the inventory (F7).** The test reads `docs/research/equity/inventory/
   frozen_investors.csv` (`mgrnos`, or `known_mgrnos` where that is empty) and compares every added investor's
   numbers with the module's list; no number typed in the test.
4. **Test gaps.** A check that triggers each guard (a number in an outcome column of the purchase table; a number
   in each of T2's five later-price columns, one at a time; an `eq_rev.py` with the right version string and one
   changed byte); every field of the counts line against an independent count; the order of the two numbers of the
   profile-set line; exactly 20 purchases with measures (printed) and 19 (not); the share in the registered universe
   with missing values; the limits text; the budget. At least 15 new planted faults of your own caught.
5. **As-built note.** Every line the report prints beside T2 and the industry block, by name, with the reason
   (item F8); the seal pattern and A22 item 2 (item F11).
6. Version `eq_reva-1.0.1`; seal entry, SEAL_LOG line and lock rewritten by the tools; `eq_reva_smoke`,
   `eq_rev_smoke`, `eq_wf_smoke` and the seal check of every `eq_` job pass. Report counts only: head, hashes, test
   counts, faults caught and missed.

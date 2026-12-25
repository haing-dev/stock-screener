#!/usr/bin/env python3
"""Referee's arithmetic on the 80% rule and the carrying rule (proposal v1.5, sections 5 and 6). Counts only:
the desk of 175 (scan 2026-06-30), 146 companies with a pack (proposal section 1), and the pilot's as-run note
(of the 42 largest companies, 2 had no pack)."""

DESK, PACKS = 175, 146
TOP, TOP_NO_PACK = 42, 2

print("A. Who has no pack")
rest = DESK - TOP
rest_no = (DESK - PACKS) - TOP_NO_PACK
print("  the 42 largest: %d without a pack (%.0f%%); the other %d: %d without a pack (%.0f%%)" % (
    TOP_NO_PACK, 100.0 * TOP_NO_PACK / TOP, rest, rest_no, 100.0 * rest_no / rest))

half_big, half_small = 88, 87
rate_rest = (rest - rest_no) / rest
packs_big = (TOP - TOP_NO_PACK) + (half_big - TOP) * rate_rest
packs_small = PACKS - packs_big
print("  packs in the larger half of the desk about %.0f of %d, in the smaller half about %.0f of %d" % (
    packs_big, half_big, packs_small, half_small))

print("\nB. The 80% rule as proposed: a J signal 'can be computed' with outputs for 80% of the packs")
need = -(-PACKS * 8 // 10)
print("  80%% of %d packs = %d companies = %.0f%% of the desk" % (PACKS, need, 100.0 * need / DESK))
for label, big in (("calls in order of size, largest first", min(packs_big, need)),
                   ("calls in an order that does not know size", need * packs_big / PACKS)):
    small = need - big
    print("  %-42s: larger half covered %.0f%%, smaller half covered %.0f%%" % (
        label, 100.0 * big / half_big, 100.0 * small / half_small))
print("  a first live round has about %d calls (146 judge, 29 second judge, 146 figures only, 175 name only, 8 decoys);"
      " the cap is 400 a workflow run, so the first run stops part way" % (146 + 29 + 146 + 175 + 8))
print("  T008 has about %d calls (the same, a second name-only seat, 20 decoys)" % (146 + 29 + 146 + 175 + 175 + 20))

print("\nC. How old can an output in use be (in monthly scans)")
days = 460
print("  proposal, same pack hash, judge / second judge / figures only: no limit but the 10-K rule of %d days = %d scans"
      % (days, days // 30))
print("  proposal, name only: 12 scans; proposal, output of an earlier pack while the new pack has none: 6 scans")
print("  referee: same pack hash 6 scans for every seat (the output's own scan and 5 more); output of an earlier pack"
      " 3 scans")
print("  a pack changes with every 10-Q or 10-K, about every 3 scans; so the cap of 6 binds only for a company that"
      " misses a report")

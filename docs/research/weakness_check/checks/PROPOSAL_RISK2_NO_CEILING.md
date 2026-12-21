# Proposal: risk version without the cost ceiling (second shadow line)

Proposed 2026-12-21 by the session lead, who proposes and does not approve (TESTING_PROTOCOL 7.14 item 6c). For the
referee. Nothing below is registered until the referee's text is in gm/CHANGES.md. No code is written and no number of
this version exists yet. The user's word for a new registration: 2026-12-20 ("go ahead" to the lead's step "register
the risk version without the cost ceiling as a second shadow line").

## 1. Why

The risk package gm-3.0.0-risk (gm/CHANGES.md, registered 2026-12-10) bundled three rules: F1 volatility floor, F2 cost
ceiling, F3 the 5x limit counted in 10-year equivalents. Its one deciding run held the three risk checks and failed
the return check (1975-2010 Sharpe 1.429 -> 1.284, lower bound -0.263 against -0.10). The described lines, which the
entry forbade choosing between, showed where the fall sits: F1 alone 1.211 / 1.510, F2 alone 1.113 / 1.421, F3 alone
1.256 / 1.567 (1975-1989 / 1990-2010; frozen book 1.219 / 1.578). F2's own registered reason said it was "a
convention, not a finding", and the review did not show that the positions F2 removes lose money.

The two faults the review found in the plumbing remain in the frozen book: the 5x limit counts face value and cut the
book in 65% of the months of 2011-2026 (it ran at 7.2% volatility against a 10% target), and pinned markets are sized
as safe (January 1999, one position, -9.9% of capital). F3 answers the first and F1 the second.

## 2. What is proposed

ONE new version, "gm-3.1.0-risk2" = variant(A1_INCUMBENT, vol_floor, gross_weights) with F1 and F3 EXACTLY as
registered in items 2 and 4 of the gm-3.0.0-risk entry (same numbers, same groups, same code tools/gm_risk/risk.py
1.0.0, already built and checked), and no cost_ceiling key. Nothing is fitted and no number is new.

It is chosen AFTER seeing the first package's result, with the F1 / F2 / F3-alone lines in view. The proposal says so
in every label. It can never be called tested on history. Its only test is its live months, and the set-aside markets
if that run's own registration reports it.

It changes no registered rule: the frozen book stays the headline and the book of record; the first 'risk' line stays
as it is, with its label. This is a change made in sight of results: running count 12 -> 13.

## 3. One deciding run (labels only)

Same job, same definitions, same measures as item 6 of the first entry, with "candidate" = gm-3.1.0-risk2:
RISK (i) largest single-market loss, (ii) limit binding in both eras, (iii) cost per unit of risk; RETURN =
gm.stats.paired_sr_test on 1975-01..2010-12, holds if 'identical' or lb95 > -0.10. Design run sealed; the 2011-2026
lines from a second run with seal=None, described only. No F-alone line is run again (they exist).

Inputs: the registered manifest tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt (239 files). The cloud container that held
that store is gone; the store restored from branch macro-data differs in 67 Yahoo monthly files and lacks two files
(one of them licensed, PC only). So the job runs ON THE PC, where the free-input store of the frozen record lives, and
stops if any file's sha256 differs from the manifest. If the PC store does not match the manifest either, the run does
not happen and the lead comes back with a new entry for the inputs; no substitute store is used silently. The
incumbent is re-run in the same job; its 1975-2010 Sharpe must print 1.429 (to three decimals) or the run is void.

What is already known and cannot be un-seen: (i) and (ii) held for the bundle and F1 / F3 are the rules that produce
them, so they are expected to hold and are not evidence; the return figure of F1 + F3 together is not known.

## 4. Consequences, proposed

a. RISK holds and RETURN holds -> a twelfth line "risk2" of the live strategy record, labelled "shadow: chosen in
   December 2026 after the first risk package's result; no test behind it". Shown beside the frozen book and the
   first risk line under the sentence "Rules written in December 2026 after seeing 1975-2026; these months are not a
   test." No planning Sharpe, no health bands, no weekly estimate.
b. RISK holds, RETURN does not -> the same line, labelled "shadow: lowered the 1975-2010 Sharpe by more than the 0.10
   margin; chosen after the first package's result".
c. Any of (i)-(iii) fails -> no live line; closed as "did not do what it is for".
d. In every case: never called tested; a switch of the headline book needs what item 7a of the first entry needs (a
   registered live checkpoint of at least 120 live months and the user's yes, or a new numbered sub-section of
   TESTING_PROTOCOL section 7 with a referee and the user's yes).
e. First live month: the earning month after the registration is complete (referee's text committed). If that is on
   or before 2026-12-31, the first live month is 2027-01 (position decided at the 2026-12 month-end); otherwise
   2027-02. Earlier months are shown as "before the rules were written".
f. GATE R reference for the live line: the candidate's monthly net series 2011-01..2026-09 from the seal=None run,
   saved with the run record (path and sha256 printed), same thresholds as the first line. The reference comes from
   the PC store, the live line runs on refreshed free data without the licensed file, so a pass is not guaranteed; a
   fail is shown as such ("held, not verified") and changes nothing else.
g. No third version. If risk2 disappoints, no further combination of F1 / F2 / F3 or new number is registered on the
   history of 1975-2026; a further risk change waits for live evidence (the two shadow lines) or for a fault of a new
   kind. Proposed so that the candidate list cannot grow by one after every result.
h. The site's record page states the running count: 13.

## 5. Order

(1) referee's review of this proposal; (2) entry in gm/CHANGES.md = the referee's text; (3) builder: config + PC job
(self-contained, input check, incumbent check) + the twelfth line in tools/gm_live/record.py with a test that the
eleven existing lines stay bit-identical; (4) independent code check; (5) the PC run; (6) independent check of the
run; (7) consequence applied; dry run of the live workflow; switch on.

## 6. Questions for the referee

1. Is a second, labels-only deciding run acceptable when two of its three risk checks are known to hold by
   construction? Or should the line simply be registered as a described shadow line with no run-dependent label?
2. Is item 4g (no third version on this history) strong enough, and is it the right place to bind it?
3. Does anything in the first entry (item 5: "F1, F2 and F3 alone ... are never chosen between"; consequence 7d)
   forbid this registration even with the user's word and a new entry, rather than only forbid it inside that entry?
4. First live month (4e): is "registration complete" the right clock, given the code and run follow it?
5. Should the set-aside run (B3), if the user allows it later, report risk and risk2 as described lines? The proposal
   leaves that to B3's own registration.

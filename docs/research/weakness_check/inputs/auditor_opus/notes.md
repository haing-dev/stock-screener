# Auditor 2 (Opus), phase 2: notes

**Blindness.** CLAUDE.md, loaded automatically before phase 1, already named most results. I reported this at phase 1.
In phase 2 I read only pack_phase2_opus/ and pack/phase1/, and nothing else.

**Which twelve.** Fifteen phase-1 items tied at priority 6. To break the tie I used, in order: priority, then impact,
then confidence, then the order of phase1.csv. That gave A01, A02, A03, A04, A05, A07, A08, A09, A10, A11, A12 and A15.
This left A14 and A16 unprobed even though they fall in my Fable area (impact 3, confidence medium). The record does
speak to them. Card 1 R3 never fired in 36 years, and card 4 R1 (the year-end window) was the only Incubator card rule
that held up in 2011-2026. I cite both facts only under A15 and N01. A16 still needs its own probe.

**Scores.** For probed items, impact, evidence gap and priority are left exactly as recorded in phase 1. The
phase2_result column carries what changed. N01 is the only new item, and it is scored fresh.

**What got in the way.**
- **Print rules hide the deciding values.**
  - Worst-month levels and dates are not printed, so I could not see which month decided S3 for Trend (A11).
  - The holdout does not print the rule-5-qualified parts alone, or per-year returns (A03).
  - I rebuilt the with/without-2022 and fragility figures from the 63 printed quarters. The quarterly-based Sharpe is
    0.40 against the monthly C1 of 0.3734, so those figures are approximations. They are used only as sensitivities
    (p2/recalc_holdout.py).
- **The two CHANGES files have different line numbers.** gm/CHANGES.md in the record is the full file. The phase-1 pack
  held a "registration only" version. Record quotes cite the full file; phase-1 quotes cite the pack files.
- **The changed holdout criteria cannot be recovered.** The criteria in force before "changed ... (user decision
  2026-11-01)" are in neither CHANGES file. Recovering them needs git history (A01).
- **One label, four values.** The reports print +0.26, +0.54, +1.38 and +1.78 under the same "7.8 item 2" label,
  depending on which trial rows existed at the time. A reader cannot tell which one is meant without the row counts
  (A08).
- **Long trial-row lines.** The TRIAL ROW JSON lines in gm_postb2_v1.txt are very long, so any grep that hits them
  costs a lot of tokens.
- **A key fact sits only in a coding note.** The fact that F0 makes card 4 R2 and R4 unjudgeable "whatever the data"
  appears only in a coding note inside a run entry. It is not in any check or batch review (N01).
- **No token meter.** The token counts I give are estimates.

**Verification.** Every quoted segment in findings.csv (170 in all) was checked by script against its cited file
lines, with 0 mismatches (p2/check_findings_quotes.py). Recalculations use only printed numbers.

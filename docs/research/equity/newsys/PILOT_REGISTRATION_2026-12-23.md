# Judgment pilot, hard technology: registration (written 2026-12-23, before any pack, forecast or outcome)

Asked by the user on 2026-12-23: try AI judgment on what figures do not show (dominance, pricing power, management,
timing), "but back test carefully on the judgement call from past data"; use different models for different purposes.

This is a PILOT. It decides nothing, promotes nothing, gives no label and is not a try under P1 (no screen, no recipe,
no 2010-2025 return). It says what is worth building and how large a real test must be.

## 1. Why this design
An AI model has read the news up to its knowledge cut-off, so a test of its judgment on years before that date is
contaminated: it may simply remember what happened. The only clean past is the time AFTER the cut-off. The models
used here state a cut-off around mid-2026, so the months July to December 2026 are clean for them, if they are held
to information dated 30 June 2026 or earlier. Part A measures how large the contamination is; part B is the clean test.

## 2. Set
- Field: companies of the Triage panel at scan 2026-06-30 whose SIC code is in the hard-technology ranges of
  tools/equity/verified/sectors.py rule ZLA, price $5 or more, $2m or more traded a day, market value known.
- Test set: the 40 largest by market value on that scan for which a pack can be built (a 10-K filed in the 18 months to
  2026-06-30 with a readable business section). Going down the list in order of size; no other choice.
- Pack per company, built by script on a GitHub runner from SEC filings filed on or before 2026-06-30: excerpts of the
  latest 10-K (business, risk factors, management's discussion) and of a later 10-Q if there is one (fixed word
  limits), and a table of figures as filed (annual and quarterly sales growth and operating margin) with five ranks
  inside the field (size, earnings yield, price to sales, 12-month price change, fall from the 12-month high).
  No price or return after 2026-06-30 is in a pack. Company names are shown (a filing cannot be masked).

## 3. Arms (every forecaster works alone, from the files only, no web, no other tool than reading and writing files)
- A1 memory probe, past: name and ticker only, all field companies, as of 2024-12-31: chance that the stock's return
  over the next 12 months was above the field's median. Models: Fable, Opus, Sonnet.
- A2 memory probe, clean window: the same, as of 2026-06-30, to the last scan of the panel.
- B1 text + figures: full packs, 40 companies in 5 batches of 8, models Fable, Opus, Sonnet (one run each).
- B2 repeat: Opus a second time on batches 1 and 2 (16 companies), a fresh agent.
- B3 figures only: the table of figures without the text, 40 companies, Sonnet and Opus.
Batches are in order of size rank modulo 5, so every batch spans large and small.

## 4. What each forecaster writes per company (B arms)
Scores 1 to 5 with one sentence quoted from the pack (30 words at most) for each: dominance (market position and
barriers), pricing power, management and capital allocation, cycle position (5 = early in an upturn, 1 = late or
peaking). Three chances (0.02 to 0.98):
- p_beat: total return from the 2026-06-30 scan to the last scan of the panel is above the median of the 40;
- p_accel: sales growth against a year earlier in the newest quarter reported by mid-December 2026 is higher than in
  the newest quarter reported by 2026-06-30;
- p_margin: the operating margin of that newest quarter is higher than in the same quarter a year earlier.

## 5. Sealing and scoring
- Forecast files are committed to main before any outcome is computed; the scoring run prints their sha256.
- Outcomes are computed only on the runner (Triage returns, SEC facts filed after 2026-06-30, the 13F conviction
  holdings of the Triage cache). Only aggregate statistics come back; no company's outcome is printed. So the lead
  cannot look at an outcome and then change a forecast or the brief.
- Quotes are checked by script against the pack (share found word for word).
- Statistics, per arm and for the equal-weight average of the three B1 models: rank correlation of each chance with its
  outcome (90% interval by resampling companies 2,000 times), hit rate, Brier score against a constant forecast at the
  realised base rate, mean excess return of the top third minus the bottom third by p_beat; rank correlation of each
  score with the return and with the count of new conviction holdings (13F positions of 3% or more of a
  high-conviction owner's book, period 2026-09-30, not held at 2026-06-30). Agreement: rank correlation of every
  chance and score between models, between the two Opus runs, and between text and figures-only arms.
- Simple baselines by script: 12-month price change at 2026-06-30 as the forecast of p_beat; last change in sales
  growth (with reversed sign) as the forecast of p_accel.

## 6. How the result is read (fixed now)
- Memory: if A1 is far above chance and A2 is not, a back-test of AI judgment on named companies before the cut-off
  is not usable, and the clean window is confirmed clean. If A2 is also above chance (rank correlation interval
  excludes zero), the window is not clean for that model and its B result is set aside.
- Reliability: a judgment score is usable as a figure only if two runs of one model agree (rank correlation 0.6 or
  more); models count as partly independent views if they agree less with each other than a model with itself.
- Skill: with 40 companies over one half-year the interval of a rank correlation is about +/- 0.26. The pilot cannot
  show skill and cannot rule it out. A result is 'worth a full test' if the text arms beat the figures-only arm and
  the baselines on at least two of the three chances; 'no sign' otherwise. Neither is a verdict.
- The full test, if built, is registered separately, on other sectors and dates of the clean window and then live.

## 7. Known limits (before running)
One sector, one half-year, 40 companies, outcomes that move together. The forecasters run in this chat's agent
harness: 'no web' is an instruction, checked only by their own report and by probe A2. CLAUDE.md is loaded into every
agent and holds the Triage re-run figure of the hard-technology screen to November 2026 (a sector-level fact, no
company). The model's own training may include some June 2026 news. The clean window for hard technology is used once
by this pilot; later briefs tested on it would be tuned.

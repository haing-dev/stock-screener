# Proposal D5 (session lead, 2026-12-12): a month counts as verified only when its daily sources reach its last trading days

Status: PROPOSAL for the referee. Not registered, no code, not in force. The referee's corrected text is what gets
registered in gm/CHANGES.md, before any code (TESTING_PROTOCOL 7.14 item 6: the lead proposes, never approves).

## The fault (evidence in docs/research/global_macro/live_gate_2026-12-11/)

- gm/panel.py `_csv()` turns a file of daily observations into monthly values with `groupby(month).last()`: the
  month's value is the LAST observation dated in that month that the file holds on the day of the run.
- `fx_usd_value()` takes a currency's month-end value from the Fed's H.10 daily series first (gm.panel.DEX, 17
  series) and from Yahoo, stooq only where the Fed has no observation for that month (`first()`).
- In the downloads of 3 and 7 December 2026 those Fed series ended on 2026-11-23. November's "month-end" exchange
  rate was therefore the rate of 23 November. The record wrote the returns of 2026-11 down as official for Carry
  (-0.65%) and Value (+0.10%), and as "held, not verified" for book, base, Trend and Economic trend only because six
  commodities had no price. With the full month (run of 12 December): Carry -0.08%, Value +0.59%.
- Proof (read-only run 48975093918, fx_run_48975093918.md): for BRL, MXN, KRW, CAD, JPY the return recorded on 7
  December equals the return from the 30 October observation to the 23 November observation, plus the carry, within
  0.01 point (BRL -8.54%; to 30 November -1.75%). The ledger's 1-month returns of 2026-11 moved for the 13 currency
  markets and for every currency-hedged stock market by the mirror amount, and for bd_au_10y (+2.31% -> +2.08%).
- The run of the 10th is there to catch late data ("the 10th catches late data"). It restates when it passes; this
  month it failed its positions gate (D4). Nothing in a run of the 4th says that a month was closed early.

## Proposed rule

1. DAILY MONTH-END SOURCES = every input file from which gm/panel.py takes a month's value as the last observation
   dated in that month out of daily observations: (a) the Fed's H.10 exchange rates gm.panel.DEX; (b) the H.15
   Treasury yields DGS2, DGS5, DGS10, DGS30; (c) the central-bank / ministry yield files read by cb_yield();
   (d) the stooq daily files read by S(). The list is built by code from gm/panel.py's own tables. A test wraps the
   panel's readers (in the test only), lists every file the panel reads, and fails when a file with daily
   observations is neither in the list nor exempted by name with a reason. Not in the list: the 78 Yahoo monthly
   files (data entry D4 and its settled rule) and Yahoo's daily D_ files (D4's own condition for the 16 futures).
2. CUTOFF of month t = c(t), the second-to-last NYSE trading day of t (the run's ^GSPC daily dates, the engine's own
   calendar).
3. A file is COMPLETE for month t when (i) it has no observation dated in t (the panel then takes the month from its
   next source), or (ii) its last observation dated in t is on or after c(t), or (iii) it holds an observation dated
   after t (the source has moved past the month, so its last observation in t is final). Otherwise it is EARLY for t.
4. WINNER. For each market the panel's own order of sources decides which file gives month t: the first in that
   order with an observation dated in t. Only the winner must be complete; an early fallback that the panel does not
   use is ignored. Markets per file come from gm/panel.py's tables: a currency's Fed series -> that currency's fx
   market and every stock market quoted in that currency (the hedge uses fx_usd_value); DGSn -> bd_us_n; a country's
   yield file -> its bond and note markets; a stooq file -> the markets that read it.
5. EFFECT, in tools/gm_live/record.py only (month_checks): for a line computed from the panel (book, base, trend,
   carry, econ, value, risk) and earning month t, if any market the line held into t (position decided at t-1 not
   zero) has an EARLY winner in t, the row is "held, not verified" with the reason "daily source ends early in <t>:
   <market> (<file> to <date>), ...". A health flag (id early_source, level on, all lines) names the files and their
   last dates and says that the positions decided for t used them and are restated when the month is complete.
   Card lines, S&P 500 and cash keep their own rules.
6. Later runs: when the month is complete and a value or status changes, the usual restatement row is appended (old
   row kept), by the existing rules (A1, A2).
7. REPORT: every run prints, for the earning month, the table of daily month-end sources: file, last observation
   dated in t, cutoff, complete / EARLY, markets; it is kept with the run's report.
8. NOT CHANGED: every file under gm/ (frozen), the decision-month rule, the positions gate, GATE R, D3, D4 and its
   store, the weekly estimate, the card lines, any verdict, pass mark or locked data.
9. OLD BESIDE NEW: (a) the months on record under the rule with today's files (2026-10 and 2026-11: complete, so
   official, as recorded); (b) a test world in which the Fed files are cut at 2026-11-23, as on 7 December: all
   seven panel lines "held, not verified" for 2026-11, Carry and Value included. The downloads of 7 December were
   not kept, so that run itself cannot be repeated.
10. Running count of rule changes after a result: 12 (11 + this entry). No deciding verdict, pass mark or locked
    data changes, so the user's yes is not required; the user is told.
11. Order: registration (referee's text) -> build by an Opus builder -> independent code check -> dry run on the
    runner that writes nothing -> switch on, before the scheduled run of 2027-01-04.

## Questions the referee is asked to settle (with its own runs where a number decides)

a. Scope: all daily month-end sources (same reading rule, same class of fault) or the Fed's exchange rates only
   (the one case proven)?
b. The cutoff and clause 3 (iii): how often, on the frozen inputs 1975-2026, is a daily file's last observation of a
   month earlier than the second-to-last NYSE day although the file is complete (local holidays)? Is one day of
   tolerance right, and is (iii) safe?
c. Winner only (point 4) or any source a market can read?
d. Hold the returns and flag the positions (point 5), or withhold the decision itself until the sources are complete
   (the decision month falls back, as when fewer than 90% of markets have a return)?
e. "Held" until complete (proposed), or let the panel fall through to its next source for an early month (Yahoo's
   settled monthly bar from the store)? The second gives a dated month-end at once but changes which source wins for
   the newest month, away from the frozen method.
f. Anything in D4 (the store's invariant, "prices behind official rows are in the store") or in amendments A1-A9 of
   the strategy record that this rule collides with.

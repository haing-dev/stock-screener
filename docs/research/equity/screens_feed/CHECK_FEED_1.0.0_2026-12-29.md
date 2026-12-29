# Independent re-read of the screens feed and the 13F comparison (feed-1.0.0, filings-1.0.0), 2026-12-29

Reader: Sonnet, a fresh agent, on a private copy of branch `agents/screens-feed-1.0.0` at bbe2a046 in which the lead
had planted three defects the reader was not told about (list returns that skip a missing month instead of stopping;
the last filer of a list winning over the first; the new-buys list without the 1% floor). The builder's own tests
passed with all three in place.

**Planted defects found: 3 of 3.** The check counts.

## Real findings (none of them planted), by severity

| id | where | what |
|---|---|---|
| F4 (A) | `filings.py`, list B | Members are kept only if they are in the LATEST panel: a company bought and later delisted or acquired drops out, which flatters the list's return. |
| F5 (A) | `filings.py`, list O | Cut to `top_n`, while the replay's list S is held by `PORTFOLIO_N`: for `kan` and `v_kan` O is not "the companies of S that he holds". |
| F6 (B) | `filings.py`, books | Amendments filed later (restatements, new holdings) are in the book that lists B and O use from the original's filing day: look-ahead. |
| F7 (B) | `tests/screens_feed_smoke.py` | The planted-fault run for `feed.py` proves nothing: the unchanged copy already fails (its data paths point at the copy's folder), so every fault "is caught". With the paths repaired 27 of 29 are caught. |
| F8 (B) | both tests | 20 of the reader's 26 own faults were not caught (list in the reader's report: dates of `prev_period`, the survivorship filter, chance as a maximum, AES-128 accepted, company ids in the hold's notes, and others). |
| F10 | `screens.yml` | `SEC_USER_AGENT` and `OPENFIGI_API_KEY` set for the whole job, so the package install and the deploy step see them. Main does not have this. |
| F11 (C) | `filings.py` | A filing whose period is not a quarter-end, or is empty, stops the whole comparison. |
| F12 (C) | `filings.py`, books | Dropped without a count: an amendment without a type; a notice followed by a restatement that holds the book; combination reports read as the whole book. |
| F13 (C) | `filings.py`, changes | Share splits read as "added" or "cut"; no mark, no limit line. |
| F14 (C) | `filings.py` | When the look-ups stop early, positions turn "outside" and the catch rate degrades without a warning in the block. |
| F16 (C) | `feed.py` | `build` changes the lists it is given (harmless today). |
| F17 (C) | `screens.yml` (as on main) | The live run's public status prints each list's replay returns, the held screen's included; the feed holds them, the status does not. |
| F18 (C) | `run.py` | The new write of the marks file is not guarded: a failure there would stop the live run before the site and the record. |
| F19 (D) | `feed.py` | Part (b) of the hold (single companies) acts on nothing in today's payload: no company row carries a return. A list of one company is a single company's return and is not covered. |
| F21 (D) | `feed.py`, `feed_open.py` | No minimum key size; the opened payload is written with default permissions. |
| F22, F23 (D) | notes | The as-built note miscounts the planted faults; the lists' past periods are not marked as replay. |

Checked and found right: what a purchase is (new position by company, at least 1% of the book); the scan that marks
it (the quarter-end scan before the quarter, the engine's own marks); chance; the floor of 20; added and cut; options
rows left out; the unit switch; the container and its key id; part (a) of the hold by the period's end; status texts
without names; every new step of the live workflow fails soft; nothing but the existing step writes the sealed ledger.

Not checked by the reader: real SEC pages and real data; the unchanged pinned files against a baseline; a run of
the workflows. The standing key opens the rehearsal feed with the lead's private key (checked by the lead).

## What follows
A correction round (brief: `build_briefs/CORRECTIONS_1_2026-12-29.md`), re-read by a second reader with its own
planted faults, then the merge. Until then the artifact shows the checked parts only (holdings marks, purchases,
changes, counts); lists B and O are left out of the page.

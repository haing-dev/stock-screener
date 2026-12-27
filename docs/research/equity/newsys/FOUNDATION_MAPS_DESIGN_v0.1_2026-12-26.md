# Foundation knowledge for the biotech and chain tracks: how to build it and keep it current (design v0.1)

26 December 2026. Written by the lead. **Design only: nothing here is registered, built or run.** It answers the
user's question on tracks 2 and 3 of SHORT_HORIZON_EXPLORATION_2026-12-26.md: forecasts in biotech need the biology,
the revenue potential and the competing drugs; forecasts on the AI and power build-out need the value chain; how
would that understanding be built and updated?

## 1. The idea

Build each field as a **map**, not a report: a set of small statements, each with a type, a source, a date and a
prediction that can be scored. Then keeping it current is not re-reading everything. It is handling what changed:
a new document or figure confirms a statement, changes it, or contradicts it. And the forecasts made from the map
are its test: when they settle, the statements they rested on gain or lose trust.

## 2. One form for both fields

Three layers, kept apart because they age at different speeds:

| Layer | Changes | Biotech | AI hardware and power chain |
|---|---|---|---|
| Structure | yearly | disease -> target and mechanism -> drug -> trial -> company; rivals by disease and by mechanism | product steps from chip to grid; who can do each step, with shares; physical ratios; lead times; substitutes |
| State | monthly | trial status and dates, enrolment, approvals, sales by drug, cash | capacity, backlog, lead times, prices, monthly sales, stocks of goods |
| Events | dated | results, FDA letters, label changes, patent rulings, price rules, financings | spending plans, export rules, tariffs, outages, long contracts, court rulings |

Every statement carries: what it says, its type, the source and the quote or figure, **true from**, **learned on**,
**last confirmed**, and a trust score. "Learned on" lets the map be rebuilt as it stood on any past day, which a fair
scoring of forecasts needs. "Last confirmed" lets a statement turn grey when nobody has confirmed it for too long.

## 3. The biotech map

Sources, all free: the trial registry (designs, dates, sponsors), FDA files (approvals, labels, patent and
exclusivity lists), Open Targets (evidence that a target matters in a disease, human genetics first), ChEMBL (which
drug hits which target), papers and conference abstracts, company filings (pipeline tables, cash, partners),
Medicare spending by drug (real prices and volumes), the user's 431 healthcare transcripts.

For every programme with a dated event in the next six months, one **dossier** with the same eight parts:

1. **Biology.** How strong is the evidence that this target matters in this disease, and has this mechanism ever
   worked in people?
2. **Trial.** Design, endpoint (one regulators accept?), comparator, size against the effect seen in the phase
   before.
3. **Rivals.** Approved drugs and programmes for the same disease or mechanism, with phase and expected dates: who
   reads out first, what the standard of care is.
4. **Revenue.** Patients x share treated x price x share won, as a range, anchored on real launches of similar
   drugs.
5. **Legal.** Patents and exclusivity dates, challenges, price-negotiation timing.
6. **Company.** Cash runway, how much of its value hangs on this programme, partner terms.
7. **Usual rate.** How often programmes of this phase, field and kind succeed (published tables), and the reasons
   to move away from it.
8. **Priced in.** Market value against the risk-weighted value, the share price's run-up, the market's own odds
   where a prediction market exists.

Parts 2, 3, 5, 6 and 7 are filled mostly by script from structured data. Parts 1, 4 and 8 need reading and
judgment and are written by the AI with quotes.

## 4. The chain map

The unit is the **step**, not the company: accelerator chips, foundry wafers, advanced packaging, memory, servers,
networking and optics, cooling, power inside the building, the building, grid equipment, generation, fuel. Companies
hang on steps with a role and a share.

Each link between steps carries: the physical ratio (how much of B one unit of A needs), the usual delay, capacity
and announced additions with dates, how concentrated the suppliers are, and whether a substitute exists. A
**chokepoint score** follows from concentration, lead time and lack of substitutes.

Sources, all free: the customers a company must name in its annual report (10% of sales or more), supplier lists and
annual reports, monthly sales of Taiwan's listed suppliers grouped by step, statements in filings and in the user's
883 AI interviews ("lead time is now N weeks", "capacity doubles by ..."), EIA and grid operators' monthly files,
construction figures, export and tariff notices, court dockets.

First version: the spine only, about 40 steps and 150 companies.

## 5. Ripple rules

Understanding cause and effect means writing it down so that it can be wrong. For each kind of event, one
**template**: which linked items should move, which way, and how fast.

- Biotech examples: a rival succeeds in the same disease; a drug of the same mechanism fails; the FDA asks for more
  manufacturing data; a patent falls; a drug is picked for price negotiation.
- Chain examples: an export rule tightens; a chokepoint adds capacity; the largest buyers cut spending plans; a new
  chip generation needs more power per rack; a single-source plant stops.

When an event arrives, a script walks the map's links from the affected item and opens dated questions for the
expected effects ("will X's orders rise within two quarters"). The templates start from published work and from
what practitioners say in the transcripts, with quotes. They are registered and versioned like every other rule,
and they earn or lose trust by their scored questions.

## 6. How it is built

1. **Scripts** pull everything structured (registry, FDA files, filings data, monthly figures).
2. **Sonnet readers** take the text and extract statements with word-for-word quotes. A script checks every quote
   against the source and drops what it cannot find.
3. **Opus** reads the links a second time, blind to the first reader, and writes the judgment parts of the dossiers
   and the templates.
4. **A blind audit** before first use: a sample of statements with planted errors goes to a reader of another
   model; the map counts as usable when most planted errors are found and the error rate of real statements is low.
5. The user reads the first version and marks what is wrong. Her corrections are stored as sources of the highest
   trust.

The AI's own knowledge is useful here, unlike in forecasting returns: it knows biology and how these chains are laid
out up to mid-2026, so it can draft the skeleton quickly. Two rules bound it: nothing stays in the map without a
source, and anything about the time after its training must come from fetched documents.

## 7. How it stays current

- **Driven by what arrives.** Filings of mapped companies daily; a weekly snapshot of the trial registry, so that a
  moved completion date, a changed endpoint or a cut enrolment becomes a dated event of its own; FDA lists weekly;
  monthly figures as published.
- **Change requests.** The AI never edits the map directly. It proposes a change with its quote; the script checks
  quote and date; a second reader rules where a new statement contradicts an old one. Every change is a commit, so
  the map of any past day can be rebuilt.
- **Expiry.** State facts go grey after a set time without confirmation (a capacity figure after two quarters, a
  trial date after its own passing).
- **Weekly note**, one page per field: what changed, what the map says should follow, which questions were opened.
- **Feedback.** A settled question adds to or takes from the trust of the links and the template it used. Links
  that never predict anything are flagged.
- **Quarterly review.** A fresh reader takes five new documents the map has not seen, lists their claims, and
  reports what share the map already held and what contradicts it. The structure is revised from that, once a
  quarter, not continuously.

## 8. How we would know the understanding is real

1. Ripple questions are scored like every other forecast, against the usual rate and the market's odds.
2. The blind audits with planted errors, repeated on a sample each quarter.
3. The coverage test on unseen documents (section 7).
4. Replays of past shocks are a sanity check only: the model remembers how they ended.

## 9. Scope, order, cost

- Narrow and deep. Biotech: only programmes with an event inside six months, and their rivals. Chain: the spine.
  The maps grow where questions are due, not everywhere.
- First steps, cheap: count the datable biotech events of US-listed companies for February to July; draft the chain
  spine for the user to mark up.
- Rough cost, to be fixed by those two steps: a few million tokens for each map to build, mostly on Sonnet; about
  one to two million a month to keep both current. A dossier costs roughly 0.1M tokens, so the number of events
  decides the biotech bill.
- Where it lives: plain files in the repository (the sources are public), notes in the user's Obsidian vault as for
  the macro work, and pages on the site. Our own odds on named companies stay sealed as on the desk.

## 10. Limits

- A map made by an AI looks more certain than it is. The quote checks and audits catch wrong quotes, not wrong
  judgment; only the scored questions test that.
- Free sources miss things specialists pay for: prescription data, bills of materials, shipping records, expert
  calls. The map will be thinner than a specialist fund's.
- Many chain facts are stated by companies with an interest. The map records who said it.
- The repository is public, so anyone can read the maps.

## In plain terms

I would not try to "learn biotech" or "learn the supply chain" in general. I would write down, piece by piece, what
is connected to what, with the source and the date for every piece, only around the events we are about to
forecast. New filings and figures change single pieces. Each time a forecast settles, we learn which pieces were
right. The map gets better because it is tested, not because it is long.

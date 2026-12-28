# Chain map: first draft of the spine (v0.1, 27 December 2026)

**A draft for the user to mark up. Nothing here is registered, sourced as a map, or used by any forecast.** It is the
first of the two cheap steps named in `../FOUNDATION_MAPS_DESIGN_v0.1_2026-12-26.md` (section 9): "draft the chain
spine for the user to mark up". The registered desk system is not touched.

## What is here

| File | What it is |
|---|---|
| `CHAIN_SPINE_DRAFT_v0.1_2026-12-27.json` | The draft spine: 13 stages, 48 steps, 196 company names, 23 links (12 between stages, 11 between steps), 12 suspected chokepoints, 4 kinds of rule, 4 open questions |
| `../../../../../tools/equity/chain_map/make_board.py` | Turns the spine into the documents of a Whiteboard (layout, counts, layout checks) |

The picture itself is a private Whiteboard in the user's Claude account, titled
**"AI hardware and power chain: draft map v0.1"**. Its content lives in the board, not in this repository; the user's
changes on the board are hers and are not copied back here automatically.

## How to read the draft

- Two streams meet in the data center: **hardware** (chip design and chip-making tools -> chip makers -> packaging ->
  servers and racks, networking and optics) and **power and building** (fuel and generation -> power sellers and grid
  -> site power, cooling, building). Buyers sit behind the data center.
- The unit is the step. A company can sit on several steps (30 names do).
- **Steps, companies and links come from the lead's general knowledge (training up to mid-2026). None is sourced.**
  Listed or private, tickers, shares, physical ratios, delays and capacities are not in the draft.
- Only the chokepoint notes carry a source. Each was seen as a search snippet on 27 December 2026; the pages were not
  read and no quote was checked by script. They are leads, not statements of the map.

## Suspected chokepoints and where each note comes from

| Step | Note on the board | Source seen 27 Dec 2026 |
|---|---|---|
| Lithography | only maker of EUV tools | none yet (general knowledge) |
| Leading-edge foundry | 3 nm capacity is short | TrendForce press release, 30 Apr 2026 |
| High-bandwidth memory | three makers only (2026 shipment shares 46 / 31 / 22%) | Counterpoint Research, Dec 2026 |
| Standard memory and storage | short since late 2025 | TrendForce press release, 13 Feb 2026 |
| Substrate materials | Ajinomoto over 95% of ABF film, Nittobo about 90% of T-glass cloth | Semiconductor Engineering (citing the Wall Street Journal); Tom's Hardware |
| Advanced packaging and test | supply about 20% short of demand in mid-2026 | TrendForce News, 15 Jun 2026 (citing Economic Daily News) |
| Lasers and optical chips | Lumentum ships about 30% below demand | Tom's Hardware (Lumentum's chief executive); TrendForce News, 6 Aug 2026 |
| Large gas turbines | three makers; GE Vernova mostly sold out through 2030 | POWER magazine, 2026 |
| Grid connection | waits of years; FERC orders of 18 June 2026 to six grid operators | Institute for Progress; White & Case alert |
| Large transformers | waits of up to four years | pv magazine USA, 11 May 2026 (analysts from PwC) |
| Switchgear and breakers | larger shortfalls expected | Reuters, 9 Jul 2026 (Wood Mackenzie analyst) |
| Local approval, land and water | at least 75 US projects delayed or blocked in Q1 2026 | SupplyChainBrain, 2026 |

The links are in the JSON file (`chokepoint.source.url`).

One name changed after the lead's training and was caught by the look-up: Siemens Energy has traded as **Omterra**
since 1 December 2026. Other names may have changed since mid-2026 and were not checked.

## Known gaps of the draft

- Links missing from the picture: design software to every chip designer; tools and materials to the memory makers
  and to packaging; gas supply to the large turbines; packaged chips to the network gear.
- No link carries a ratio, a delay, a capacity or a concentration figure, so no chokepoint score can be computed yet.
- "Suspected chokepoint" means only: one dominant supplier, or a shortage or delay reported in 2026.
- Companies outside the United States are named without their exchange; some names are private or parts of groups.

## To rebuild the board's documents

```
python3 tools/equity/chain_map/make_board.py docs/research/equity/newsys/chain_map/CHAIN_SPINE_DRAFT_v0.1_2026-12-27.json OUT_DIR
```

It writes `meta.json` (the board's `board/meta`) and one file per element, prints the counts and refuses nothing: a
layout problem is listed and returns exit code 1. A board that people have changed is never rebuilt from these files:
read it first and write only what changes.

## What comes next (only on the user's word)

Her marks on the board, then sources for each step and link (annual reports, the customers a company must name, her
883 interviews), the listed-or-private flag and tickers, and the link attributes. A registration comes before any
forecast is made from the map.

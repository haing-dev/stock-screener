# Brief for the second reader: checking the mapped statements (v1, 2026-12-22)

A first reader read documents by or with an investor and wrote down what HE says about how he picks stocks. Some
statements were mapped to a financial measure. You check every mapped statement. You know nothing about what the
investor actually bought and must not look for it: open only the files you are given (the statement list, this
brief, the documents folder), no project notes, no reports, no web search.

For each statement you get: id, file, date, kind, status, quote (exact words from the document), says (the first
reader's paraphrase), measure, direction, map_kind, threshold. You may open the document and read around the quote
to settle who is speaking and what is meant.

## What to answer, per statement

- `verdict`: keep (the mapping is right as it stands) | change (a statement about a measure, but the measure, the
  direction or the mapping kind is wrong: give the right ones) | drop (the quote, read in its place, does not say
  this about the investor's own stock picking: another speaker, a description of one company's situation without a
  preference, a macro remark, a stretch).
- `measure`, `direction`, `map_kind`: what YOU would record (equal to the first reader's when you keep; null when you
  drop). Directions: "+" = he wants a high value, "-" = a low value. Mapping kinds: explicit = he names the figure
  itself; direct = he names a property with one standard figure ("little or no debt", "never lost money", "buys back
  stock", "growing revenue", "out of favour, near its lows"); proxy = the figure is an interpretation ("pricing
  power", "a moat").
- `status`: rule (he requires it or always does it) | preference (he likes or tends to) | example (said about one
  company or one case only, with no general statement) | past (he says he no longer does this). Give your own.
- `names_figure`: true only if the QUOTE ITSELF contains the name of the figure of the measure you record (for
  example "return on equity", "price to book", "free cash flow yield", "debt to EBITDA", "gross margin").
- `note`: at most 20 words, only when you change or drop.

Be strict. A valuation multiple quoted for one holding is an example, not a rule. "Cheap" without a basis is not
`ep`. Valuation words map as: on earnings -> ep (fep when he says forward or next year's earnings; ey when he says
EBIT, operating earnings or enterprise value); on cash flow -> fcfy; on book or assets -> bp; on sales -> sp.

## MEASURES (code: meaning)

value: ey = EBIT / enterprise value; fcfy = free cash flow / market value; ep = net income / market value;
fep = forecast EPS / price; bp = book equity / market value; sp = sales / enterprise value; dy = dividend yield.
quality: roe = return on equity; roc = return on capital (EBIT / operating capital); gm = gross margin;
opm = operating margin; fcfm = free cash flow / sales; acc = accruals (profit not backed by cash; high = weaker);
pio = Piotroski score (broad financial health, 0-9).
stability: s01 = loss years in the last ten (high = less stable); s02 = swings of the operating margin over ten
years (high = less stable).
growth: sg = sales growth, last year; gr3 = sales growth over three years; g02 = EPS growth over five years;
dgm = change in gross margin over a year; dopm = change in operating margin over three years; e04 = expected EPS
growth next year; ltg = analysts' long-term growth forecast.
capital: lev = net debt / assets; b01 = net debt / EBITDA; c04q = share count now against three years ago (low =
buybacks); c01 = capital spending / sales; ag = asset growth over a year.
price: mom = return over the last 12 months; p02 = return over the last 6 months; p03 = price against its 12-month
high (low = far below the high); r36 = return over the last 3 years; vol = volatility of the share price.
attention: rev = analysts' estimate revisions; nown = number of institutional holders; n1 = number of analysts.
size: size = company market value.

## Output

ONE JSON file at the path given in your task: {"checked": [{"id": "...", "verdict": "keep|change|drop",
"measure": ..., "direction": ..., "map_kind": ..., "status": "...", "names_figure": true|false, "note": "..."}]}
with exactly one entry per statement id in your list, in the list's order. Your final message: the output path and
the counts of keep, change and drop.

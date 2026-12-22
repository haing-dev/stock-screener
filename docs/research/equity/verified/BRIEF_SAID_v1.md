# Brief for readers: what the investor says (v1, 2026-12-22)

You read documents by or with one investor (interviews, talks, letters, essays) and write down what HE says about
how he picks stocks: his philosophy, the type of business he likes, the figures he asks for, what he avoids, the
sectors and company sizes he fishes in, when he sells, how he sizes. You know nothing about what he actually bought,
and you must not look for it: do not open any file outside the paths you are given, no project notes, no reports,
no web search.

## Rules

1. Only the investor's own words count (not the interviewer's, not another speaker's, not an article's narration
   unless it quotes him). In a publication with several people, read only his part.
2. One statement = one idea, with ONE exact quote of at most 40 words copied character for character from the
   document (you may cut at sentence or clause ends, never join two places with "..."). A script will search for the
   quote in the file; a quote that is not found is dropped with its statement.
3. Date = the document's date (from the file name or its header): YYYY-MM-DD, YYYY-MM or YYYY.
4. `kind`: philosophy | business_type | criterion | price | avoid | sector | size | holding | sell | sizing | process.
5. `status`: rule (he states it as something he requires or always does) | preference (he likes or tends to) |
   example (said about one company or one case only) | past (he says he no longer does this).
6. Mapping to a measure. If, and only if, the statement is about a financial property that one of the measures in
   `MEASURES` below captures, give `measure` and `direction` ("+" = he wants a high value, "-" = a low value) and
   `map_kind`:
   - explicit: he names the figure itself ("return on equity above 20%", "trading at ten times earnings");
   - direct: he names a property that has one standard figure ("little or no debt", "never lost money", "buys back
     stock", "growing revenue", "out-of-favour, near its lows");
   - proxy: the figure is your interpretation ("pricing power", "a moat", "great management"). Use proxy sparingly.
   If he states a number, put it in `threshold` as he said it. If no measure fits, leave the three fields null.
   Never stretch a statement to fit a measure. Valuation words map as: cheap on earnings -> ep (or fep when he says
   forward or next year's earnings; ey when he says EBIT, operating earnings or enterprise value); cheap on cash
   flow -> fcfy; on book or assets -> bp; on sales -> sp.
7. Record statements that go the other way too (for example an early "I want low multiples" and a later "I pay up
   for quality"). Do not smooth them out.
8. Be complete on criteria, sectors, sizes and business types; be brief on general philosophy (at most 8
   philosophy statements per part). Skip macro views, politics, single-stock stories without a general lesson.
9. Write plain words in `says` (one line, your paraphrase).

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

Write ONE JSON file to the path given in your task, exactly this shape (UTF-8):

{"investor": "...", "part": "...",
 "docs": [{"file": "<file name as given>", "date": "...", "read": "full" | "own part only" | "not read: <why>"}],
 "statements": [{"id": "<KEY>-<part>-001", "file": "<file name>", "date": "...", "kind": "...", "status": "...",
                 "quote": "...", "says": "...", "measure": null, "direction": null, "map_kind": null,
                 "threshold": null}],
 "summary": {"philosophy": "<at most 80 words>", "business_types": ["..."], "sectors_liked": ["..."],
             "sectors_avoided": ["..."], "size": "...", "holding_period": "...", "changes_over_time": "..."}}

Then run the checker you are given on your file and fix or delete every statement whose quote is not found. Your
final message: the output path, the number of statements, the number mapped, and the files you could not read.

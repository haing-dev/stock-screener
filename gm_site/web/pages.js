/* ------------------------------------------------------------------ site v4: overview, one page per rule, the portfolio
   (gm/CHANGES.md "Site v4 and the monthly paper portfolio"). Inlined into every page by gm_site/build.py. */
const PAGE = document.body.dataset.page, PRULE = document.body.dataset.rule;
const RT = {
  trend: {name: "Trend", lede: "Buy what has been rising. Sell short what has been falling.",
    idea: ["Big economic shifts, such as a central bank raising rates, a war cutting oil supply or a currency losing trust, take months or years to work through. While they do, prices tend to keep moving the same way. The trend rule does not ask why a market is moving. It asks only which way, and goes with it.",
      "It loses when markets turn sharply and then turn back, because it is always late to a turn. It earns most in long one-way moves, and those often come in crises. That is why it tends to make money when stocks fall hard."],
    measures: [["The market's price change over the past <b>month</b>", "Reacts first when a market turns."],
      ["Its price change over the past <b>3 months</b>", "Checks that a turn is more than noise."],
      ["Its price change over the past <b>12 months</b>", "The main direction. It changes slowly and keeps the rule in long moves."]],
    how: "Each reading is a vote: up for long, down for short. Three votes the same way give a full position; two against one give a third of it. Used in all 61 markets.",
    grade: "The pattern is well documented. Studies find it across a century of prices in stocks, bonds, currencies and commodities, and the rule was written down long before 2011. Why trends exist is still argued: four different explanations compete and none is proven."},
  carry: {name: "Carry", lede: "Own what pays you to hold it. Be short what costs you to hold.",
    idea: ["Some markets pay their owner even if prices never move: a bond that yields more than cash, a currency with a higher interest rate than the dollar, oil that costs less for later delivery than for now. Carry collects that income across many markets at once.",
      "The catch: the markets that pay the most are often the ones that fall hardest in a panic, when everyone wants safety at the same moment. Carry is paid for taking that risk, and it pays it back in bad years."],
    measures: [["<b>Bonds:</b> the bond's yield minus the 3-month interest rate", "A holder is paid for lending for longer."],
      ["<b>Currencies:</b> the country's 3-month rate minus the US rate", "Money earns more in the higher-rate currency while the exchange rate holds."],
      ["<b>Oil and gas:</b> the price for the nearest delivery against the next one", "Buyers pay extra for supply now when a market is tight."]],
    how: "Half of each position follows whether the reading is positive or negative, half follows the market's rank in its group. Not used for stock indexes, metals or crops. In natural gas and gasoline the usual seasonal pattern is taken out first.",
    grade: "Our research rated the case for it as weak but real for currencies and commodities: it is payment for a risk others want to shed. For bonds we found a pattern but no clear reason. Currency carry is the best documented part, in studies written well before 2011."},
  value: {name: "Value", lede: "Inside each group, own the cheapest markets and short the dearest.",
    idea: ["Prices overshoot. A stock market that pays a high dividend for its price, a bond that pays well after inflation, or a currency that has fallen a long way after inflation, is cheap next to its peers. The rule bets that such gaps narrow over the years.",
      "It is slow, and it can be early by years: a cheap market can get cheaper. Because it is long and short inside each group, it does not bet on stocks or bonds as a whole."],
    measures: [["<b>Stock indexes:</b> dividend yield", "A high yield means a low price for the same payout."],
      ["<b>Bonds:</b> the 10-year yield minus inflation over the past 3 years", "What the bond pays after inflation."],
      ["<b>Currencies:</b> the change against the dollar over 5 years, after inflation", "A currency that has fallen far in real terms is cheap."]],
    how: "Markets are ranked inside their group: the cheapest get the largest long positions and the dearest the largest shorts, so each group nets to zero. Not used for commodities.",
    grade: "Our research rated the case for it as weak: nobody has shown who pays for it, and the one place where the figures could be checked, bonds, did not hold up. It has not worked in the years since 2011. It stays in the book only because the book was frozen as a whole; taking it out is a change that could only be judged on future months."},
  econ: {name: "Economic trend", lede: "Take the positions that fit where the economy has been heading over the past year.",
    idea: ["Four readings per country: inflation, the currency, short-term interest rates, and stock prices with credit. Each is measured as its change over the past year, against that country's own history. Rising inflation is bad for bonds and stocks and good for commodities. Rising rates are bad for bonds and stocks and good for the currency. The rule adds up what the four readings say for each market.",
      "The idea is that markets take months to absorb economic news, so these moves keep going for a while. Its weakness is a sudden shock that reverses the past year's direction overnight."],
    measures: [["<b>Inflation</b>, change over a year", "Erodes what stocks and bonds pay, lifts the price of goods."],
      ["<b>The currency</b>, change over a year", "A weaker currency helps exporters and tends to keep falling."],
      ["<b>Short-term interest rates</b>, change over a year", "Tighter money slows the economy and draws money into the currency."],
      ["<b>Stock prices and credit</b>, change over a year", "When investors take risk, risky markets tend to keep gaining."]],
    how: "The same reading can count for one type of market and against another; the table under the record shows which. The four readings are averaged into one position per market.",
    grade: "The sources for this rule date from 2017 and 2023, after our test years began, so even those years are not a clean test of the idea. Our research rated it as a hindsight rule: allowed in the book as a smaller part, never trusted on its history alone."},
};

function wireCtl(){ $$(".ctl button").forEach(b => b.addEventListener("click", () => { const f = document.getElementById(b.dataset.for); f.dataset.mode = b.dataset.m; syncCtl(); drawFig(f); })); syncCtl(); }
let EX = 0;
function recordFigs(rule, nm){
  const mk = !!DT, full = D.months[0].slice(0, 4) + " to " + D.months[D.months.length - 1].slice(0, 4);
  const lg = `<div class="lg"><span><i class="sw b"></i>${rule === "book" ? "Macro book" : esc(nm)}</span><span><i class="sw s"></i>S&amp;P 500</span><span class="sc">Held: short <i data-c="-1"></i><i data-c="-.4"></i><i data-c="0"></i><i data-c=".4"></i><i data-c="1"></i> long</span></div>`;
  const ctl = id => mk ? `<div class="ctl" role="group" aria-label="Detail"><button type="button" data-for="${id}" data-m="group">By group</button><button type="button" data-for="${id}" data-m="market">Every market</button></div>` : "";
  const what = rule === "book" ? "the book" : "the rule";
  return `<figure class="ex"><p class="ex-h"><b>Exhibit ${++EX}.</b> ${esc(nm)} against the S&amp;P 500, ${full}</p><p class="ex-s">What $1 became, on a scale where equal steps are equal percentage gains, and under it what ${what} held each month. Both lines include interest on cash${rule === "book" ? "" : "; the rule runs on its own, after trading costs"}.</p>${lg}${ctl("f-" + rule + "-a")}
      <div class="rf" id="f-${rule}-a" data-rule="${rule}" data-span="full" data-mode="${rule === "value" && mk ? "market" : "group"}"></div></figure>
    <figure class="ex"><p class="ex-h"><b>Exhibit ${++EX}.</b> The last five years</p><p class="ex-s">What $100 became, and what ${what} held in each market each month.${mk ? " Point at any square to see why." : ""}</p>${lg}${ctl("f-" + rule + "-b")}
      <div class="rf" id="f-${rule}-b" data-rule="${rule}" data-span="5y" data-mode="${mk && rule !== "book" ? "market" : "group"}"></div></figure>`;
}
function twoPeriods(key){
  const s = D.stats[key], cell = (p, f) => s[p] && s[p].n ? f(s[p]) : "–";
  const row = (lab, f) => `<tr><td>${lab}</td><td class="n">${cell("design", f)}</td><td class="n">${cell("holdout", f)}</td></tr>`;
  const h = D.periods.find(p => p.key === "holdout");
  return `<div class="tw" style="max-width:620px"><table><thead><tr><th></th><th class="n">1975–2010<br><span style="font-weight:400">built on these years</span></th><th class="n">${h ? h.from.slice(0, 4) + "–" + h.to.slice(0, 4) : "2011–"}<br><span style="font-weight:400">never seen while building</span></th></tr></thead><tbody>` +
    row("Return a year above cash", x => pct(x.ann)) + row("Return per unit of risk", x => x.sharpe == null ? "–" : x.sharpe.toFixed(2)) + row("Size of swings", x => pct(x.vol)) + row("Worst fall from a high", x => pct(-Math.abs(x.maxdd), 0)) + `</tbody></table></div>`;
}
function etfCell(key){
  const e = D.etf && D.etf[key]; if (!e) return `<span class="none">–</span>`;
  if (!e.etf) return `<span class="none" title="${esc(e.differs)}">Futures only</span>`;
  return `<span class="tk" title="${esc(e.etf_tracks + ". " + e.differs)}">${esc(e.etf)}</span>${e.match === "same index" || e.match === "same market" || e.match === "same currency" || e.match.startsWith("same") ? "" : ` <span class="none">(close)</span>`}`;
}
function heldNow(){ const L = DT ? DT.months[DT.months.length - 1] : null; return L ? {set: L, held: addMonth(L, 1), i: DTM[L]} : null; }
function ruleHoldings(rule, n){
  const H = heldNow(); if (!H) return "";
  const list = DT.markets.map((d, k) => [k, mPos(rule, k, H.held)]).filter(a => a[1] != null && Math.abs(a[1]) >= 0.0005).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, n);
  if (!list.length) return `<p>No position.</p>`;
  return `<div class="tw"><table class="hold"><thead><tr><th>Market</th><th>Decision</th><th>Why</th><th>Hold it with</th></tr></thead><tbody>` + list.map(([k, x]) => {
    const rs = reason(rule, k, H.held);
    return `<tr><td>${esc(cap1(DT.markets[k].name.replace(/^the /, "")))}</td><td><span class="dc">${dchip(x, SCR[rule])}</span></td><td>${rs ? esc(cap1(rs.short)) : ""}</td><td>${etfCell(DT.markets[k].key)}</td></tr>`; }).join("") + `</tbody></table></div>`;
}
const signTable = () => `<div class="tw"><table class="mt sg"><thead><tr><th>Reading, when it is rising</th><th>Stocks</th><th>Bonds</th><th>The currency</th><th>Commodities</th></tr></thead><tbody>
  <tr><td><b>Inflation</b></td><td class="ag">against</td><td class="ag">against</td><td class="fo">for</td><td class="fo">for</td></tr>
  <tr><td><b>The currency</b> weakening</td><td class="fo">for</td><td class="ag">against</td><td class="ag">against</td><td class="ag">against</td></tr>
  <tr><td><b>Short-term interest rates</b></td><td class="ag">against</td><td class="ag">against</td><td class="fo">for</td><td class="ag">against</td></tr>
  <tr><td><b>Stock prices and credit</b> improving</td><td class="fo">for</td><td class="ag">against</td><td class="fo">for</td><td class="fo">for</td></tr></tbody></table></div><p class="ex-n">Falling readings count the opposite way.</p>`;

function trendVsFunds(){
  const T = D.trend_compare; if (!T) return "";
  const yrs = T.years, lf = T.like_for_like, v = x => x == null ? "–" : (x < 0 ? MINUS : "+") + Math.abs(x).toFixed(1) + "%";
  const W = T.whatif, ours = W[0], s12 = W.find(r => r.name.startsWith("12 months only, slow")), aqr = W.find(r => r.name.startsWith("AQR"));
  const last = (m, w) => w ? ` (to ${MON[+m.slice(5, 7) - 1]})` : "";
  const tab1 = `<div class="tw"><table class="cmp"><thead><tr><th></th>${yrs.map(y => `<th class="n">${y}${y === "2026" ? "<br><span style=\"font-weight:400\">so far</span>" : ""}</th>`).join("")}</tr></thead><tbody>
    <tr class="ours"><td>Our trend rule</td>${yrs.map(y => `<td class="n">${v(lf.ours[y])}</td>`).join("")}</tr>
    <tr><td>Winton Trend Fund</td>${yrs.map(y => `<td class="n">${v(lf.winton[y])}</td>`).join("")}</tr></tbody></table></div>
    <p class="ex-n">Ours: the rule run alone, after trading costs, plus interest on cash, to ${mlong(lf.ours_2026_to)}. Winton: after fees, as published (USD share class), 2026 to ${mlong(lf.winton_2026_to)}. Both include interest on cash. <a href="${esc(lf.winton_source)}">Source</a>.</p>`;
  const tab2 = `<div class="tw"><table class="cmp"><thead><tr><th>Same markets, different rule</th><th class="n">Return per unit of risk<br><span style="font-weight:400">1990–2010</span></th><th class="n">Return per unit of risk<br><span style="font-weight:400">2011–${T.aqr_last.slice(0, 4)}</span></th><th class="n">2022</th><th class="n">2026<br><span style="font-weight:400">to ${MON[+T.aqr_last.slice(5, 7) - 1]}</span></th></tr></thead><tbody>` +
    W.map(r => `<tr${r === ours ? ' class="ours"' : ""}><td>${esc(r.name)}</td><td class="n">${r.build.toFixed(2)}</td><td class="n">${r.test.toFixed(2)}</td><td class="n">${v(r.years["2022"])}</td><td class="n">${v(r.years["2026"])}</td></tr>`).join("") + `</tbody></table></div>
    <p class="ex-n">All before costs, each scaled to the same 10% yearly swings. "Slow sizing" sizes positions by the past three years' swings, "fast" by the past six months'. The AQR index is AQR's published trend-following series, which tracks what trend funds do.</p>`;
  return `<section id="vs-funds"><h2>Why our trend lagged the big trend funds</h2>
    <div class="prose"><p>Trend funds did well in 2022 and again so far in 2026, while our trend rule earned much less. Winton publishes its trend fund's yearly returns (Graham's are not public), so it is the comparison used here. Like for like, with interest on cash on both sides, the gap is real in some years and reversed in others.</p></div>
    <figure class="ex"><p class="ex-h"><b>Exhibit ${++EX}.</b> Year by year, like for like</p>${tab1}</figure>
    <div class="prose"><p>The biggest gap is 2022, the best year for trend following since 2008. To find out why, the table below runs simpler versions of the rule on our own 61 markets, changing one thing at a time.</p></div>
    <figure class="ex"><p class="ex-h"><b>Exhibit ${++EX}.</b> What made the difference</p>${tab2}</figure>
    <div class="prose"><ul class="found">
      <li><b>The speed of the signal.</b> Our rule gives two of its three votes to the past one and three months. Trend funds lean on longer trends. Reading only the 12-month move would have made ${v(s12.years["2022"])} in 2022 instead of ${v(ours.years["2022"])}, and ${s12.test.toFixed(2)} per unit of risk since 2011 instead of ${ours.test.toFixed(2)}, about what AQR's index made (${aqr.test.toFixed(2)}).</li>
      <li><b>Why we had the faster mix.</b> In the years the rule was built on, the faster mix did better: ${ours.build.toFixed(2)} against ${s12.build.toFixed(2)}. That edge did not last. Choosing on past results is exactly the mistake the unseen years are there to catch.</li>
      <li><b>Sizing speed matters little.</b> Reacting faster to changes in volatility barely moves the results.</li>
      <li><b>Inside the book, trend is diluted.</b> It carries 45% of the book's risk and shares position limits with the other rules, so its gains inside the book are smaller again.</li>
      <li><b>Not a fix to apply now.</b> Switching to the slower signal after seeing these years would repeat the mistake in reverse. The slower version can be followed as a challenger and judged only on months from now on.</li></ul></div></section>`;
}

function renderRule(){
  const r = PRULE, t = RT[r]; EX = 0;
  document.title = t.name + " - The Macro Book";
  const H = heldNow(), mt = `<div class="tw"><table class="mt"><thead><tr><th>Reading</th><th>Why it is there</th></tr></thead><tbody>${t.measures.map(([a, b]) => `<tr><td>${a}</td><td>${b}</td></tr>`).join("")}</tbody></table></div><p class="ex-n">${t.how}</p>`;
  const s = D.stats[r], i20 = MI["2020-03"];
  const found = [t.grade,
    `On its own, after costs, it earned ${s.design ? s.design.sharpe.toFixed(2) : "–"} per unit of risk in the years it was built on and ${s.holdout ? s.holdout.sharpe.toFixed(2) : "–"} in the years it never saw.`];
  if (r === "econ" && i20 != null && D.series.econ[i20] != null) found.push(`Its worst month was March 2020, when it lost ${pct(-D.series.econ[i20], 0)} on its own as the pandemic reversed a year of trends overnight.`);
  if (r === "value") found.push("It has added nothing to the book since 2011.");
  $("#page").innerHTML = `<section class="open"><p class="kick"><a href="./">The Macro Book</a></p><h1>${t.name}</h1><p class="sub">${t.lede}</p></section>
    <section><h2>The idea</h2><div class="prose">${t.idea.map(p => `<p>${p}</p>`).join("")}</div></section>
    <section><h2>What it measures</h2>${mt}${r === "econ" ? signTable() : ""}</section>
    <section><h2>Its record</h2><div class="prose"><p>The rule's line against the S&amp;P 500, and under it what the rule held, market by market. ${DT ? "Point at any square to see the readings behind that decision." : ""}</p></div>${recordFigs(r, t.name)}
      <figure class="ex"><p class="ex-h"><b>Exhibit ${++EX}.</b> The two periods</p><p class="ex-s">The rule on its own, after costs. Only the second column is a fair test.</p>${twoPeriods(r)}</figure></section>
    <section><h2>What it holds now</h2>${H ? `<p class="asof">Decided at the end of <b>${mlong(H.set)}</b>, held during ${mlong(H.held)}. The ten largest positions.</p>${ruleHoldings(r, 10)}<p class="ex-n">"Hold it with" names the US-listed fund closest to each market. "(close)" means it tracks a similar but not identical index; point at it for what differs. The book itself trades futures.</p>` : ""}</section>
    <section><h2>What we found</h2><div class="prose"><ul class="found">${found.map(x => `<li>${x}</li>`).join("")}</ul></div></section>
    ${r === "trend" ? trendVsFunds() : ""}`;
  wireCtl();
}

function renderHome(){
  EX = 0; const b = D.stats.book, wq = P.worst_quarters, H = heldNow();
  $("#kpis").innerHTML = `<div><b>${b.holdout.sharpe.toFixed(2)}</b>return per unit of risk, 2011–2026</div><div><b>${pct(b.holdout.ann)}</b>a year above cash, 2011–2026</div><div><b>${pct(-Math.abs(b.holdout.maxdd), 0)}</b>worst fall, 2011–2026</div><div><b>${wq.rows.filter(r => r.book > 0).length} of ${wq.rows.length}</b>of the S&amp;P 500's worst quarters made money</div>`;
  $("#cards").innerHTML = ["trend", "carry", "value", "econ"].map(r => { const s = D.stats[r];
    return `<a class="card" href="${r}.html"><h3>${RT[r].name}</h3><p>${RT[r].lede}</p><div class="k"><span><b>${s.design.sharpe.toFixed(2)}</b>1975–2010</span><span><b>${s.holdout.sharpe.toFixed(2)}</b>2011–2026</span></div><span class="go">Read about ${RT[r].name.toLowerCase()}</span></a>`; }).join("");
  $("#bookFigs").innerHTML = recordFigs("book", "The macro book");
  $$("[data-x]").forEach(el => { el.textContent = String(EX + {res: 1, worst: 2}[el.dataset.x]); });
  renderNowHome(H); renderResults(); fillValues(); wireCtl();
}
function renderNowHome(H){
  const L = latestSet(), useDT = H && L.grp && H.set > L.grp, setM = useDT ? H.set : L.grp, i = PI[L.grp], held = addMonth(setM, 1);
  const net = c => useDT ? DT.markets.reduce((a, d, k) => a + (d.type === c ? (DT.pos.book[H.i * DT.nk + k] || 0) : 0), 0) : D.positions.x[c + "_net"][i];
  const g = TYPES.map(([c, name]) => { const x = net(c); return `<div class="g"><b>${name}</b><i style="background:var(${x == null || Math.abs(x) < 0.002 ? "--mid" : x > 0 ? "--long" : "--short"})"></i>${x == null || Math.abs(x) < 0.002 ? "about flat" : (x > 0 ? "long" : "short") + ", " + sizeWordR(SCG.book, x)}</div>`; }).join("");
  $("#nowCard").innerHTML = `<p class="asof">Decided at the end of <b>${mlong(setM)}</b>, held during ${mlong(held)}. ${liveNote(setM)}</p><div class="gr">${g}</div><p>Currencies are counted against the US dollar: short means the book favours the dollar. <a href="portfolio.html">Every position, with the fund you could hold it through</a>.</p>`;
}
function liveNote(m){ const stale = (new Date().getFullYear() * 12 + new Date().getMonth()) - ((+m.slice(0, 4)) * 12 + (+m.slice(5, 7) - 1));
  const live = DT && DT.live_months ? `Decisions from October 2026 on come from the monthly run. ` : "";
  return live + (stale > 1 ? "This is the latest decision on file; the monthly run adds each new month a few days after month-end." : ""); }

function renderPortfolio(){
  EX = 0; const H = heldNow(); if (!H){ $("#holdings").innerHTML = "<p>The market-by-market positions are not on file yet.</p>"; return; }
  const iPrev = H.i - 1, xs = DT.markets.map((d, k) => DT.pos.book[H.i * DT.nk + k] || 0), tot = xs.reduce((a, x) => a + Math.abs(x), 0) || 1;
  $("#pAsof").innerHTML = `Decided at the end of <b>${mlong(H.set)}</b>, held during ${mlong(H.held)}. ${liveNote(H.set)}`;
  const change = (x, p) => { const z = 0.0005; if (Math.abs(p) < z && Math.abs(x) >= z) return "New"; if (Math.abs(x) < z && Math.abs(p) >= z) return "Closed";
    if (Math.sign(x) !== Math.sign(p)) return x > 0 ? "Switched to long" : "Switched to short"; const r = Math.abs(x) / Math.abs(p); return r > 1.25 ? "Added" : r < 0.8 ? "Cut" : "About the same"; };
  let rows = "";
  for (const [c, name] of TYPES){
    const ks = DT.markets.map((d, k) => k).filter(k => DT.markets[k].type === c && (Math.abs(xs[k]) >= 0.0005 || Math.abs(DT.pos.book[iPrev * DT.nk + k] || 0) >= 0.0005)).sort((a, b) => Math.abs(xs[b]) - Math.abs(xs[a]));
    if (!ks.length) continue;
    const net = ks.reduce((a, k) => a + xs[k], 0);
    rows += `<tr class="grp"><td colspan="6">${name} <span class="none">${Math.abs(net) / tot < 0.02 ? "about flat overall" : (net > 0 ? "net long" : "net short") + ", " + Math.round(Math.abs(net) / tot * 100) + "% of the book's risk"}</span></td></tr>` + ks.map(k => {
      const x = xs[k], p = DT.pos.book[iPrev * DT.nk + k] || 0, rl = RULES.slice(0, 4).map(r => [r.name, mPos(r.id, k, H.held)]).filter(a => a[1] != null && Math.abs(a[1]) >= 0.0005).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]));
      return `<tr><td>${esc(cap1(DT.markets[k].name.replace(/^the /, "")))}</td><td><span class="dc">${dchip(Math.abs(x) < 0.0005 ? 0 : x, SCR.book)}</span></td><td class="n">${Math.abs(x) < 0.0005 ? "–" : (x < 0 ? MINUS : "") + (Math.abs(x) / tot * 100).toFixed(1) + "%"}</td><td>${change(x, p)}</td><td>${etfCell(DT.markets[k].key)}</td><td class="none">${rl.map(([n, v]) => `${n} ${v > 0 ? "long" : "short"}`).join(", ")}</td></tr>`; }).join("");
  }
  $("#holdings").innerHTML = `<div class="tw"><table class="hold"><thead><tr><th>Market</th><th>Position</th><th class="n">Share of risk</th><th>Since last month</th><th>Hold it with</th><th>Rules behind it</th></tr></thead><tbody>${rows}</tbody></table></div>`;
  $("#pFigs").innerHTML = recordFigs("book", "The macro book");
  const b = D.stats.book, M = D.months, c = D.series.cash; let v = 100, vs = 100;
  const i11 = MI["2011-01"]; for (let i = i11; i < M.length; i++){ v *= 1 + (D.series.book[i] || 0) + (c[i] || 0); vs *= 1 + (spxRet(i) || 0); }
  $("#pKpis").innerHTML = `<div><b>${money(v)}</b>$100 in the book from January 2011, with interest on cash</div><div><b>${money(vs)}</b>$100 in the S&amp;P 500 over the same years</div><div><b>${pct(-Math.abs(b.holdout.maxdd), 0)}</b>the book's worst fall in those years</div>`;
  wireCtl();
}
function renderPage(){
  const cur = PAGE === "rule" ? PRULE : PAGE; $$(".nav nav a").forEach(a => { if (a.dataset.p === cur) a.setAttribute("aria-current", "page"); });
  if (PAGE === "rule") renderRule(); else if (PAGE === "portfolio") renderPortfolio(); else renderHome();
}

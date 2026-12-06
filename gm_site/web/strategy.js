/* ------------------------------------------------------------------ site v5: one screen per strategy
   (gm/CHANGES.md "Strategy record ...", item 10). Inlined into every page by gm_site/build.py after pages.js.
   Data: D.series (the frozen record to 2026-09), D.live.returns (the live ledger, newest row of each month and line),
   D.live.week (the Saturday estimate), D.live.health (the health flags), D.live.lines (latest holdings of each line).
   Every figure is computed here from those data; nothing is typed in. */
const TOOLS_LINE = `<b>Tools:</b> futures-style positions, long and short, with leverage. <b>Not built for funds.</b> Paper only: no money is invested.`;
const ST = {
  book: {name: "Macro book", cols: ["book"], one: "Four fixed rules decide once a month whether to be long or short 61 markets: stock indexes, government bonds, currencies and commodities. Trend carries 45% of the risk, carry 25%, value and economic trend 15% each."},
  trend: {name: "Trend", cols: ["trend"], one: "Long the markets that have been rising, short the ones that have been falling, in all 61 markets. Shown here on its own, after its own trading costs."},
  carry: {name: "Carry", cols: ["carry"], one: "Long what pays to hold (higher-yielding bonds and currencies, oil and gas priced lower for later delivery), short what costs to hold. Shown on its own, after its own costs."},
  value: {name: "Value", cols: ["value"], one: "Inside each group of markets, long the cheapest and short the dearest, so each group nets to zero. Shown on its own, after its own costs."},
  econ: {name: "Economic trend", cols: ["econ"], one: "Takes the positions that fit where each economy's inflation, currency, interest rates and stock prices have been heading over the past year. Shown on its own, after its own costs."},
  watch: {name: "On watch", cols: ["c2r1", "c3r2", "c4r1", "c4r5"], one: "Four rules taken from investors' own words. They passed our tests on 1975–2010 but were written down after 2010, so they are only watched: tracked on paper at a small fixed size, never part of the book."},
};
const LNAME = {book: "Macro book", base: "BASE book", trend: "Trend", carry: "Carry", value: "Value", econ: "Economic trend",
  c2r1: "Not paid to hold", c3r2: "Steepener", c4r1: "Year-end window", c4r5: "Disinflation steepener", spx: "S&P 500"};
const LIVE0 = "2026-10";

function liveR(){ return D.live && D.live.returns ? D.live.returns : null; }
function liveCell(col, m){ const L = liveR(); return L && L.lines[col] ? L.lines[col][m] || null : null; }
/* frozen record + live months; each value = the line plus interest on cash (the S&P likewise) */
function combined(col){
  const M = D.months.slice(), r = D.series[col].slice(), c = D.series.cash.slice(), st = D.months.map(() => "frozen");
  const L = liveR();
  if (L) for (const m of L.months){ if (m <= M[M.length - 1]) continue;
    const x = liveCell(col, m), cc = liveCell("cash", m); M.push(m); r.push(x ? x[0] : null); c.push(cc ? cc[0] : null); st.push(x ? x[1] : "missing"); }
  return {M, v: r.map((x, i) => x == null ? null : x + (c[i] || 0)), st};
}
function comp(vals){ const v = vals.filter(x => x != null); return v.length ? v.reduce((a, x) => a * (1 + x), 1) - 1 : null; }
function annual(vals){ const v = vals.filter(x => x != null); if (!v.length) return null; return Math.pow(v.reduce((a, x) => a * (1 + x), 1), 12 / v.length) - 1; }
const cls = x => x == null ? "" : x < 0 ? "neg" : "pos";
const cellP = (x, extra) => `<td class="n ${cls(x)}"${extra || ""}>${x == null ? "–" : spct(x, 1)}</td>`;

function scoreboard(cols){
  const W = D.live && D.live.week, wk = W && W.state === "ok" ? W : null, L = liveR();
  const lastM = L && L.months.length ? L.months[L.months.length - 1] : null;
  const hold = D.periods.find(p => p.key === "holdout");
  const row = (col, nm, isSpx) => {
    const C = combined(isSpx ? "spx" : col), n = C.M.length, iLive = C.M.indexOf(LIVE0);
    const w1 = wk ? (isSpx ? wk.spx && wk.spx.week : wk.lines[col] && wk.lines[col].week) : null;
    const w2 = wk ? (isSpx ? wk.spx && wk.spx.month_so_far : wk.lines[col] && wk.lines[col].month_so_far) : null;
    let lm = null, lmNote = "";
    if (lastM){ const i = C.M.indexOf(lastM); lm = i >= 0 ? C.v[i] : null; const st = C.st[i];
      if (st && st !== "official" && st !== "frozen"){ const x = liveCell(isSpx ? "spx" : col, lastM); lmNote = ` class="held" title="${esc("Held, not verified: " + (x ? x[2] : ""))}"`; } }
    const since = iLive >= 0 ? comp(C.v.slice(iLive)) : null;
    const l12 = comp(C.v.slice(Math.max(0, n - 12)));
    const ix = hold ? C.M.map((m, i) => m >= hold.from && m <= hold.to ? i : -1).filter(i => i >= 0) : [];
    const hy = annual(ix.map(i => C.v[i]));
    return `<tr${isSpx ? ' class="mk"' : ""}><td>${esc(nm)}</td>${cellP(w1)}${cellP(w2)}${lm == null ? `<td class="n">–</td>` : `<td class="n ${lmNote ? "held" : cls(lm)}"${lmNote}>${spct(lm, 1)}${lmNote ? " †" : ""}</td>`}${cellP(since)}${cellP(l12)}${cellP(hy)}</tr>`;
  };
  const head = `<thead><tr><th></th><th class="n">This week<span class="est">*</span></th><th class="n">Month so far<span class="est">*</span></th><th class="n">${lastM ? esc(mlab(lastM)) : "Last month"}</th><th class="n">Since going live<br><span style="font-weight:400">from Oct 2026</span></th><th class="n">Last 12 months</th><th class="n">${hold ? hold.from.slice(0, 4) + "–" + hold.to.slice(0, 4) : "2011–2026"}<br><span style="font-weight:400">a year</span></th></tr></thead>`;
  const body = cols.map(c => row(c, LNAME[c] || c, false)).join("") + row("spx", "S&P 500", true);
  const notes = [];
  notes.push(wk ? `* Estimate for ${esc(mlong(wk.month))} from daily prices to ${esc(wk.latest_day)} (this week from ${esc(wk.week_from)}); it leaves out ${esc(wk.left_out)}. The official figure replaces it after month-end.`
                : `* The weekly estimate is not running yet${W && W.state ? " (" + esc(W.state) + ")" : ""}.`);
  if (L && lastM){ const anyHeld = cols.some(c => { const x = liveCell(c, lastM); return x && x[1] !== "official"; });
    if (anyHeld) notes.push("† Held, not verified: a check on this month did not pass yet (point at the figure for the reason). It is corrected by a later row, never dropped."); }
  else notes.push("No live month is on file yet: the monthly job that records returns has not run.");
  const H = W && W.history && lastM ? W.history[lastM] : null;
  if (H && lastM){ const g = cols.filter(c => H[c] && liveCell(c, lastM)).map(c => `${esc(LNAME[c])}: estimate ${spct(H[c].estimate, 1)} (as of ${esc(H[c].as_of)}), official ${spct(liveCell(c, lastM)[0], 1)} before interest on cash`);
    if (g.length) notes.push(`${esc(mlong(lastM))}, last weekly estimate against the official figure. ${g.join("; ")}.`); }
  notes.push("Returns include interest on cash, as a fund holding the collateral in Treasury bills would earn; the S&P 500 includes dividends. Past results, paper only.");
  return `<div class="sb tw"><table>${head}<tbody>${body}</tbody></table></div><p class="ex-n">${notes.join(" ")}</p>`;
}

/* ---- one chart: $100 grown, Live / 1 year / 5 years / All */
function drawStratAll(){ $$(".sc-chart").forEach(drawStrat); }
function drawStrat(host){
  const W = host.clientWidth; if (!W) return;
  const col = host.dataset.col, rng = host.dataset.range, A = combined(col), B = combined("spx"), n = A.M.length;
  let i0 = 0; const iLive = A.M.indexOf(LIVE0);
  if (rng === "live"){ if (iLive < 0){ host.innerHTML = `<p class="ex-n">No live month on file yet; choose another range.</p>`; return; } i0 = iLive; }
  else if (rng === "1y") i0 = Math.max(0, n - 12); else if (rng === "5y") i0 = Math.max(0, n - 60);
  const ms = A.M.slice(i0), a = [100], b = [100];
  for (let i = i0; i < n; i++){ a.push(a[a.length - 1] * (1 + (A.v[i] == null ? 0 : A.v[i]))); b.push(b[b.length - 1] * (1 + (B.v[i] == null ? 0 : B.v[i]))); }
  const small = W < 600, mL = small ? 44 : 54, mR = small ? 10 : 150, H = small ? 210 : 260, y0 = 12, y1 = H - 26, k = ms.length;
  const xe = j => mL + (W - mL - mR) * (k ? j / k : 0);
  const logy = rng === "all", vals = a.concat(b), lo = Math.min(...vals), hi = Math.max(...vals);
  let ys, ticks;
  if (logy){ const l0 = Math.log10(lo * 0.85), l1 = Math.log10(hi * 1.15); ys = v => y0 + (y1 - y0) * (1 - (Math.log10(v) - l0) / (l1 - l0)); ticks = [30, 100, 300, 1000, 3000, 10000, 30000].filter(t => Math.log10(t) >= l0 && Math.log10(t) <= l1); }
  else { const pad = (hi - lo) * 0.1 || 1; ys = v => y0 + (y1 - y0) * (1 - (v - (lo - pad)) / ((hi + pad) - (lo - pad))); ticks = niceTicks(lo - pad, hi + pad, 4); }
  const nm = LNAME[col] || col;
  let s = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${esc(nm)} against the S&P 500: what $100 became">`;
  for (const t of ticks) s += `<line class="${t === 100 ? "base" : "g"}" x1="${mL}" x2="${W - mR}" y1="${f1(ys(t))}" y2="${f1(ys(t))}"/><text class="ax" x="${mL - 6}" y="${f1(ys(t) + 4)}" text-anchor="end">$${num(Math.round(t))}</text>`;
  const step = Math.max(1, Math.ceil(k / (small ? 4 : 7)));
  ms.forEach((m, j) => { if (k > 24 ? (+m.slice(5, 7) !== 1 || (+m.slice(0, 4)) % Math.max(1, Math.round(step / 12)) !== 0) : j % step !== 0) return; const x = xe(j); if (x > W - mR - 10) return;
    s += `<text class="ax" x="${f1(x)}" y="${y1 + 18}" text-anchor="middle">${k > 24 ? m.slice(0, 4) : MON[+m.slice(5, 7) - 1] + (j === 0 || m.slice(5, 7) === "01" ? " " + m.slice(2, 4) : "")}</text>`; });
  const jl = A.M.indexOf(LIVE0) - i0;
  if (jl > 0 && jl < k){ const xl = xe(jl); s += `<line class="base" x1="${f1(xl)}" x2="${f1(xl)}" y1="${y0}" y2="${y1}" stroke-dasharray="3 3"/><text class="ax" x="${f1(xl + 5)}" y="${y0 + 9}">live</text>`; }
  s += `<path class="ln spx" d="${path(b.map((v, j) => [xe(j), ys(v)]))}"/><path class="ln book" d="${path(a.map((v, j) => [xe(j), ys(v)]))}"/>`;
  if (!small) s += `<text class="va" x="${W - mR + 8}" y="${f1(ys(a[k]) + 4)}" style="fill:var(--ink);font-weight:650">${esc(nm)} $${num0(a[k])}</text><text class="va" x="${W - mR + 8}" y="${f1(ys(b[k]) + (Math.abs(ys(a[k]) - ys(b[k])) < 14 ? 18 : 4))}" style="fill:var(--ink)">S&amp;P 500 $${num0(b[k])}</text>`;
  host.innerHTML = s + `</svg>` + (small ? `<p class="ex-n">${esc(nm)} $${num0(a[k])}, S&amp;P 500 $${num0(b[k])}.</p>` : "");
}
function chartBlock(cols){
  const c0 = cols[0], pick = cols.length > 1 ? `<div class="rng" role="group" aria-label="Rule">${cols.map((c, i) => `<button type="button" data-col="${c}" aria-pressed="${i === 0}">${esc(LNAME[c])}</button>`).join("")}</div> ` : "";
  const r0 = liveR() && liveR().months.length >= 6 ? "live" : "5y";
  return `<figure class="ex" style="margin:26px 0 10px"><p class="ex-h"><b>What $100 became</b>, against the S&amp;P 500</p><p class="ex-s">Including interest on cash. Up to September 2026 this is the frozen record (the rules were built on 1975–2010; 2011–2026 was kept back as the test); later months are the live paper record.</p>
    ${pick}<div class="rng" role="group" aria-label="Range">${[["live", "Live"], ["1y", "1 year"], ["5y", "5 years"], ["all", "All"]].map(([k, l]) => `<button type="button" data-r="${k}" aria-pressed="${k === r0}">${l}</button>`).join("")}</div>
    <div class="legend"><span><i class="b"></i><span class="cn">${esc(LNAME[c0])}</span></span><span><i class="s"></i>S&amp;P 500</span></div>
    <div class="chart sc-chart" data-col="${c0}" data-range="${r0}"></div></figure>`;
}
function wireChart(){
  const host = $(".sc-chart"); if (!host) return;
  $$(".rng button[data-r]").forEach(b => b.addEventListener("click", () => { host.dataset.range = b.dataset.r; $$(".rng button[data-r]").forEach(x => x.setAttribute("aria-pressed", String(x === b))); drawStrat(host); }));
  $$(".rng button[data-col]").forEach(b => b.addEventListener("click", () => { host.dataset.col = b.dataset.col; $$(".rng button[data-col]").forEach(x => x.setAttribute("aria-pressed", String(x === b))); const cn = $(".legend .cn"); if (cn) cn.textContent = LNAME[b.dataset.col]; drawStrat(host); }));
}

/* ---- holdings by market (no fund names) */
function stratHoldings(rule){
  const H = heldNow(); if (!H) return `<p class="ex-n">The market-by-market positions are not on file yet.</p>`;
  const xs = DT.markets.map((d, k) => mPos(rule, k, H.held) || 0), tot = xs.reduce((a, x) => a + Math.abs(x), 0) || 1;
  const why = k => { if (rule === "book"){ const rl = RULES.slice(0, 4).map(r => [r.name, mPos(r.id, k, H.held)]).filter(q => q[1] != null && Math.abs(q[1]) >= 0.0005).sort((p, q) => Math.abs(q[1]) - Math.abs(p[1])); return rl.map(([n_, v]) => `${n_} ${v > 0 ? "long" : "short"}`).join(", "); }
    const rs = reason(rule, k, H.held); return rs ? cap1(rs.short) : ""; };
  const tr = k => `<tr><td>${esc(cap1(DT.markets[k].name.replace(/^the /, "")))}</td><td><span class="dc">${dchip(xs[k], SCR[rule])}</span></td><td class="n">${(xs[k] < 0 ? MINUS : "") + (Math.abs(xs[k]) / tot * 100).toFixed(1)}%</td><td class="none">${esc(why(k))}</td></tr>`;
  const all = DT.markets.map((d, k) => k).filter(k => Math.abs(xs[k]) >= 0.0005).sort((p, q) => Math.abs(xs[q]) - Math.abs(xs[p]));
  const head = `<thead><tr><th>Market</th><th>Position</th><th class="n">Share of risk</th><th>${rule === "book" ? "Rules behind it" : "Why"}</th></tr></thead>`;
  let grp = "";
  for (const [c, name] of TYPES){ const ks = all.filter(k => DT.markets[k].type === c); if (ks.length) grp += `<tr class="grp"><td colspan="4">${name}</td></tr>` + ks.map(tr).join(""); }
  return `<p class="asof">Decided at the end of <b>${mlong(H.set)}</b>, held during ${mlong(H.held)}. The ${Math.min(8, all.length)} largest of ${all.length} positions.</p><div class="tw"><table class="hold">${head}<tbody>${all.slice(0, 8).map(tr).join("") || `<tr><td colspan="4">No position.</td></tr>`}</tbody></table></div>
    ${all.length > 8 ? `<details class="allpos"><summary>All ${all.length} positions by type of market</summary><div class="tw"><table class="hold">${head}<tbody>${grp}</tbody></table></div></details>` : ""}
    <p class="ex-n">Share of risk = how much of the ${rule === "book" ? "book's" : "rule's"} swings come from that position; minus = short. It is not the amount of money.</p>`;
}
const MKN = k => { const i = DT ? DTK[k] : null; return i != null ? cap1(DT.markets[i].name.replace(/^the /, "")) : k; };
function watchHoldings(){
  const Ls = D.live && D.live.lines && D.live.lines.lines;
  if (!Ls) return `<p class="ex-n">What each rule holds is listed after the first run of the new monthly job.</p>`;
  const rows = ST.watch.cols.map(c => { const x = Ls[c]; if (!x) return `<tr><td>${esc(LNAME[c])}</td><td colspan="2">–</td></tr>`;
    const mk = (x.markets || []).filter(q => q[2] == null || q[2] !== 0);
    const what = c === "c4r1" ? (x.on ? "In its year-end window: long the S&P 500" : "Outside its window: no position")
      : mk.length ? mk.map(q => `${q[2] > 0 ? "long" : "short"} ${esc(MKN(q[0]))}`).join(", ") : "No position";
    return `<tr><td>${esc(LNAME[c])}</td><td>${what}</td><td class="none">${esc(mlong(x.held_in))}</td></tr>`; }).join("");
  return `<div class="tw"><table class="hold"><thead><tr><th>Rule</th><th>Holds</th><th>During</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}

/* ---- health flags */
function healthBlock(cols){
  const H = D.live && D.live.health;
  if (!H) return `<p class="ex-n">Health checks start with the first run of the new monthly job.</p>`;
  const fl = H.flags.filter(f => f.line === "all" || cols.includes(f.line));
  const lab = {on: "check", info: "note", waiting: "waiting", off: "ok"};
  return `<p class="asof">Checked ${esc(H.run_utc)} UTC, decision month ${esc(H.decision_month || "–")}.</p><ul class="flags">` +
    fl.map(f => `<li><span class="lv ${esc(f.level)}">${esc(lab[f.level] || f.level)}</span><span>${f.line !== "all" && cols.length > 1 ? "<b>" + esc(LNAME[f.line] || f.line) + ".</b> " : ""}${esc(f.text)}</span></li>`).join("") + `</ul>`;
}

function renderStrategy(key){
  const t = ST[key];
  $("#strat").innerHTML = `<section class="st-open"><p class="kick">Strategies</p><h1>${esc(t.name)}</h1><p class="sub">${esc(t.one)}</p><p class="tools">${TOOLS_LINE}</p></section>
    <section>${scoreboard(t.cols)}${chartBlock(t.cols)}</section>
    <section class="st-grid"><div><h3 style="margin:18px 0 8px">Holdings by market</h3>${key === "watch" ? watchHoldings() : stratHoldings(key)}</div>
      <div><h3 style="margin:18px 0 8px">Health</h3>${healthBlock(t.cols)}</div></section>`;
  $("#moreTitle").textContent = key === "watch" ? "Where these rules come from and how they tested" : key === "book" ? "How the book works and what we found" : "How " + t.name.toLowerCase() + " works and what we found";
  wireChart();
}
function renderWatchMore(){
  const S = {}; (D.strategies || []).forEach(x => S[x.key] = x);
  $("#watchMore").innerHTML = ST.watch.cols.map(c => { const x = S[c] || {};
    return `<section><h2>${esc(LNAME[c])}</h2><div class="prose"><p>${esc(x.description || "")}</p><p class="ex-n">${esc(x.family || "")}. Status: ${esc(x.status || "")}. ${esc(x.status_note || "")}</p></div>${twoPeriods(c)}</section>`; }).join("");
}

/* ---- the short home page used until the monitor's own home page exists */
function renderLanding(){
  const card = k => { const t = ST[k], c = t.cols[0], C = combined(c), iL = C.M.indexOf(LIVE0), h = D.periods.find(p => p.key === "holdout");
    const ix = h ? C.M.map((m, i) => m >= h.from && m <= h.to ? i : -1).filter(i => i >= 0) : [];
    const live = iL >= 0 ? comp(C.v.slice(iL)) : null, hy = annual(ix.map(i => C.v[i]));
    return `<a class="card" href="${k}.html"><h3>${esc(t.name)}</h3><p>${esc(t.one)}</p><div class="k"><span><b>${live == null ? "–" : spct(live, 1)}</b>since going live${t.cols.length > 1 ? " (" + esc(LNAME[c]) + ")" : ""}</span><span><b>${hy == null ? "–" : spct(hy, 1)}</b>a year, 2011–2026</span></div><span class="go">Open</span></a>`; };
  $("#landCards").innerHTML = ["book", "trend", "carry", "value", "econ", "watch"].map(card).join("");
}

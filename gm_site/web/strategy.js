/* ------------------------------------------------------------------ site v5: one screen per strategy
   (gm/CHANGES.md "Strategy record ...", item 10). Inlined into every page by gm_site/build.py after pages.js.
   Data: D.series (the frozen record to 2026-09), D.live.returns (the live ledger, newest row of each month and line),
   D.live.week (the Saturday estimate), D.live.health (the health flags), D.live.lines (latest holdings of each line).
   Every figure is computed here from those data; nothing is typed in. */
const TOOLS_LINE = `<b>Tools:</b> futures-style positions, long and short, with leverage. <b>Not built for funds.</b> Paper only: no money is invested.`;
const ST = {
  book: {name: "Macro book", cols: ["book"], one: null},
  trend: {name: "Trend", cols: ["trend"], one: "Long the markets that have been rising, short the ones that have been falling, in all the book's markets. Shown here on its own, after its own trading costs."},
  carry: {name: "Carry", cols: ["carry"], one: "Long what pays to hold (higher-yielding bonds and currencies, oil and gas priced lower for later delivery), short what costs to hold. Shown on its own, after its own costs."},
  value: {name: "Value", cols: ["value"], one: "Inside each group of markets, long the cheapest and short the dearest, so each group nets to zero. Shown on its own, after its own costs."},
  econ: {name: "Economic trend", cols: ["econ"], one: "Takes the positions that fit where each economy's inflation, currency, interest rates and stock prices have been heading over the past year. Shown on its own, after its own costs."},
  watch: {name: "On watch", cols: ["c2r1", "c3r2", "c4r1", "c4r5"], one: null},
};
const LNAME = {book: "Macro book", base: "BASE book", trend: "Trend", carry: "Carry", value: "Value", econ: "Economic trend",
  c2r1: "Not paid to hold", c3r2: "Steepener", c4r1: "Year-end window", c4r5: "Disinflation steepener", spx: "S&P 500",
  risk: "Risk rules (shadow line)", risk2: "Risk rules, second version (shadow line)"};
const LIVE0 = "2026-10";

/* sentences whose numbers come from the data (check S10) */
function bookOne(){
  const H = heldNow(), n = H ? DT.markets.filter((d, k) => Math.abs(mPos("book", k, H.held) || 0) >= 0.0005).length : null;
  const w = D.book_shares || {}, sh = k => w[k] == null ? "–" : Math.round(w[k] * 100) + "%";
  return `Four fixed rules decide once a month whether to be long or short each market: stock indexes, government bonds, currencies and commodities${n ? ` (${n} markets in the latest decision)` : ""}. Trend carries ${sh("trend")} of the risk, carry ${sh("carry")}, value ${sh("value")} and economic trend ${sh("econ")}.`;
}
function watchOne(){
  const S = {}; (D.strategies || []).forEach(x => S[x.key] = x);
  const cols = ST.watch.cols, nm = c => LNAME[c] || c;
  const passed = cols.filter(c => S[c] && /incubator/i.test(S[c].status || "")), und = cols.filter(c => S[c] && /undecided/i.test(S[c].status || ""));
  return `${cols.length === 4 ? "Four" : cols.length} rules taken from investors' own words, tracked on paper at a small fixed size and never part of the book, because they were written down after 2010. ` +
    (passed.length ? `${passed.length === 2 ? "Two" : passed.length} passed our tests on 1975–2010 (${passed.map(nm).join(", ")}); ` : "") +
    (und.length ? `${und.length === 2 ? "two" : und.length} are on the watch list as undecided, because their own warning sign held in testing (${und.map(nm).join(", ")}).` : "");
}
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
    const wl = wk && !isSpx ? wk.lines[col] : null;
    const w1 = wk ? (isSpx ? wk.spx && wk.spx.week : wl && wl.week) : null;
    const w2 = wk ? (isSpx ? wk.spx && wk.spx.month_so_far : wl && wl.month_so_far) : null;
    const estCell = (x, cov) => { if (x == null) return `<td class="n">–</td>`; if (isSpx || cov === undefined) return cellP(x);
      const low = cov == null || cov < 0.5;
      return `<td class="n ${low ? "held" : cls(x)}" title="Covers ${cov == null ? "none" : Math.round(cov * 100) + "%"} of the risk: markets with a price on the window's last day">${spct(x, 1)}<br><span class="est">covers ${cov == null ? "–" : Math.round(cov * 100) + "%"}</span></td>`; };
    const winCell = (i0) => { if (i0 < 0) return `<td class="n">–</td>`; const v = C.v.slice(i0), st = C.st.slice(i0);
      if (v.some(x => x == null)) return `<td class="n" title="A month in this window has no value yet">n/a</td>`;
      const h = st.some(x => x !== "official" && x !== "frozen"), x = comp(v);
      return `<td class="n ${h ? "held" : cls(x)}"${h ? ' title="Includes a month held, not verified"' : ""}>${spct(x, 1)}${h ? " †" : ""}</td>`; };
    let lm = null, lmNote = "";
    if (lastM){ const i = C.M.indexOf(lastM); lm = i >= 0 ? C.v[i] : null; const st = C.st[i];
      if (st && st !== "official" && st !== "frozen"){ const x = liveCell(isSpx ? "spx" : col, lastM); lmNote = ` class="held" title="${esc("Held, not verified: " + (x ? x[2] : ""))}"`; } }

    const ix = hold ? C.M.map((m, i) => m >= hold.from && m <= hold.to ? i : -1).filter(i => i >= 0) : [];
    const hy = annual(ix.map(i => C.v[i]));
    return `<tr${isSpx ? ' class="mk"' : ""}><td>${esc(nm)}</td>${estCell(w1, wl ? wl.covered_week : undefined)}${estCell(w2, wl ? wl.covered : undefined)}${lm == null ? `<td class="n">–</td>` : `<td class="n ${lmNote ? "held" : cls(lm)}"${lmNote}>${spct(lm, 1)}${lmNote ? " †" : ""}</td>`}${winCell(iLive)}${winCell(Math.max(0, n - 12))}${cellP(hy)}</tr>`;
  };
  const head = `<thead><tr><th></th><th class="n">Last week<span class="est">*</span></th><th class="n">Month so far<span class="est">*</span></th><th class="n">${lastM ? esc(mlab(lastM)) : "Last month"}</th><th class="n">Since going live<br><span style="font-weight:400">from Oct 2026</span></th><th class="n">Last 12 months</th><th class="n">${hold ? hold.from.slice(0, 4) + "–" + hold.to.slice(0, 4) : "2011–2026"}<br><span style="font-weight:400">a year</span></th></tr></thead>`;
  const body = cols.map(c => row(c, LNAME[c] || c, false)).join("") + row("spx", "S&P 500", true);
  const notes = [];
  notes.push(wk ? `* Estimate for ${esc(mlong(wk.month))} from daily prices to ${esc(wk.latest_day)}${wk.week_from ? ` (last week ${esc(wk.week_from)} to ${esc(wk.week_to)})` : ""}; it leaves out ${esc(wk.left_out)}. "Covers" = the share of the risk in markets with a price on the window's last day; below 50% the estimate is greyed. The official figure replaces it after month-end.`
                : `* The weekly estimate is not running yet${W && W.state ? " (" + esc(W.state) + ")" : ""}.`);
  if (L && lastM){ const anyHeld = cols.some(c => L.months.some(m => { const x = liveCell(c, m); return x && x[1] !== "official"; }));
    if (anyHeld) notes.push("† Held, not verified: a check on this month did not pass yet (point at the figure for the reason). It is corrected by a later row, never dropped."); }
  else notes.push("No live month is on file yet: the monthly job that records returns has not run.");
  const H = W && W.history && lastM ? W.history[lastM] : null;
  if (H && lastM){ const g = cols.filter(c => H[c] && liveCell(c, lastM)).map(c => `${esc(LNAME[c])}: estimate ${spct(H[c].estimate, 1)} (as of ${esc(H[c].as_of)}), official ${spct(liveCell(c, lastM)[0], 1)} before interest on cash`);
    if (g.length) notes.push(`${esc(mlong(lastM))}, last weekly estimate against the official figure. ${g.join("; ")}.`); }
  notes.push("Returns include interest on cash, as a fund holding the collateral in Treasury bills would earn" + (cols.length > 1 ? ", so a rule that held nothing still shows the cash rate" : "") + "; the S&P 500 includes dividends. Past results, paper only.");
  return `<div class="sb tw"><table>${head}<tbody>${body}</tbody></table></div><p class="ex-n">${notes.join(" ")}</p>`;
}

/* ---- the eleventh line 'risk' (gm/CHANGES.md risk candidate gm-3.0.0-risk, ADDENDUM items c-d): one line beside the
   frozen book, always under its label and sentence; its saved series 2011-01..2026-09 (D.live.risk), then its own rows
   of the live ledger. No weekly estimate, no health bands, no planning figure. */
function riskBlock(){
  const K = D.live && D.live.risk; if (!K) return "";
  const L = liveR(), lr = L && L.lines.risk ? L.lines.risk : {};
  const M = K.months.slice(), r = K.net.slice(), st = K.months.map(() => "saved"), per = K.months.map(() => "");
  Object.keys(lr).sort().forEach(m => { if (m <= M[M.length - 1]) return; M.push(m); r.push(lr[m][0]); st.push(lr[m][1]); per.push(lr[m][3] || ""); });
  const MI0 = {}; D.months.forEach((m, i) => MI0[m] = i);
  const cash = m => MI0[m] != null ? D.series.cash[MI0[m]] : (liveCell("cash", m) || [null])[0];
  const v = r.map((x, i) => x == null ? null : x + (cash(M[i]) || 0));
  const last = M.length - 1, lastBefore = per[last] && per[last].indexOf("before") === 0, held = st[last] !== "official" && st[last] !== "saved";
  const iL = M.indexOf(K.live_first), hold = D.periods.find(p => p.key === "holdout");
  const ix = hold ? M.map((m, i) => m >= hold.from && m <= hold.to ? i : -1).filter(i => i >= 0) : [];
  const hy = annual(ix.map(i => v[i])), sinceLive = iL >= 0 ? comp(v.slice(iL)) : null;
  const lm = v[last];
  /* S1: the risk side of 2011-2026 against the frozen book on the same months (returns before interest on cash, as the run report) */
  const bk = ix.map(i => { const j = MI0[M[i]]; return j == null || D.series.book[j] == null || r[i] == null ? null : [r[i], D.series.book[j]]; }).filter(x => x);   // returns before interest on cash, as the run report
  const sdv = a => { const m = a.reduce((x, y) => x + y, 0) / a.length; return Math.sqrt(a.reduce((x, y) => x + (y - m) * (y - m), 0) / (a.length - 1)) * Math.sqrt(12); };
  const fall = a => { let l = 1, pk = 1, w = 0; a.forEach(x => { l *= 1 + x; pk = Math.max(pk, l); w = Math.min(w, l / pk - 1); }); return w; };
  const side = bk.length > 12 ? `In ${hold.from.slice(0, 4)}–${hold.to.slice(0, 4)} it took more risk than the frozen book: volatility ${pct(sdv(bk.map(x => x[0])))} against ${pct(sdv(bk.map(x => x[1])))} a year, worst fall ${pct(fall(bk.map(x => x[0])))} against ${pct(fall(bk.map(x => x[1])))} (returns before interest on cash).` : "";
  const lmCell = lm == null ? `<td class="n">–</td>` : `<td class="n ${held ? "held" : cls(lm)}"${held ? ` title="${esc("Held, not verified: " + ((lr[M[last]] || [])[2] || ""))}"` : ""}>${spct(lm, 1)}${held ? " †" : ""}${lastBefore ? `<br><span class="est">before the rules were written</span>` : ""}</td>`;
  return `<div class="sb" style="margin-top:18px"><p class="asof"><b>${esc(LNAME.risk)}</b> <span class="lv-tag">${esc(K.label)}</span></p>
    <p class="ex-n" style="margin:2px 0 4px">In plain words: on the years where the rules were checked, it earned less for the risk it took than the frozen book, by more than the margin allowed.</p>
    <p class="ex-n" style="margin:2px 0 8px">The same book with three sizing and limit rules added in December 2026: a floor on how calm a market is assumed to be, a ceiling on trading costs, and the gross limit counted in 10-year bond equivalents. ${esc(K.note)} The frozen book above stays the book of record.</p>
    <div class="tw"><table><thead><tr><th></th><th class="n">${esc(mlab(M[last]))}</th><th class="n">Since its first live month<br><span style="font-weight:400">from ${esc(mlab(K.live_first))}</span></th><th class="n">${hold ? hold.from.slice(0, 4) + "–" + hold.to.slice(0, 4) : "2011–2026"}<br><span style="font-weight:400">a year</span></th></tr></thead>
    <tbody><tr><td>${esc(LNAME.risk)}</td>${lmCell}<td class="n">${sinceLive == null ? "no live month yet" : spct(sinceLive, 1)}</td>${cellP(hy)}</tr></tbody></table></div>${side ? `<p class="ex-n">${side}</p>` : ""}</div>`;
}

/* ---- the twelfth line 'risk2' (gm/CHANGES.md "risk version gm-3.1.0-risk2", consequence 8e and item 9): shown only
   beside the frozen book and the line 'risk' (no block when the 'risk' block has nothing to show: never alone), under
   label B and the sentence of item 9, word for word from the data (D.live.risk2); MUST 2 of CHECK_RISK2_RUN.md: the two
   figures of the run beside the label, the risk checks named as checks of the build; months from 2011-01 (the saved
   series, then its own rows of the live ledger); its worst month and worst fall beside the frozen book's over the same
   months; nothing of 1975-2010 beyond the label and those two figures; no planning figure, no health band, no estimate
   between month-ends. */
function risk2Block(){
  const K = D.live && D.live.risk2; if (!K || !(D.live && D.live.risk)) return "";
  const L = liveR(), lr = L && L.lines.risk2 ? L.lines.risk2 : {};
  const M = K.months.slice(), r = K.net.slice(), st = K.months.map(() => "saved"), per = K.months.map(() => "");
  Object.keys(lr).sort().forEach(m => { if (m <= M[M.length - 1]) return; M.push(m); r.push(lr[m][0]); st.push(lr[m][1]); per.push(lr[m][3] || ""); });
  const MI0 = {}; D.months.forEach((m, i) => MI0[m] = i);
  const cash = m => MI0[m] != null ? D.series.cash[MI0[m]] : (liveCell("cash", m) || [null])[0];
  const bookR = m => MI0[m] != null ? D.series.book[MI0[m]] : (liveCell("book", m) || [null])[0];
  const v = r.map((x, i) => x == null ? null : x + (cash(M[i]) || 0));
  const last = M.length - 1, lastBefore = per[last] && per[last].indexOf("before") === 0, held = st[last] !== "official" && st[last] !== "saved";
  const iL = M.indexOf(K.live_first), sinceLive = iL >= 0 ? comp(v.slice(iL)) : null, lm = v[last];
  /* worst month and worst fall beside the frozen book's over the same months (returns before interest on cash, as the run report) */
  const pr = M.map((m, i) => { const b = bookR(m); return r[i] == null || b == null ? null : [m, r[i], b]; }).filter(x => x);
  const fall = a => { let l = 1, pk = 1, w = 0; a.forEach(x => { l *= 1 + x; pk = Math.max(pk, l); w = Math.min(w, l / pk - 1); }); return w; };
  const worst = a => a.length ? Math.min(...a) : null;
  const mine = pr.map(x => x[1]), bk = pr.map(x => x[2]);
  const R = K.result || {}, f3 = x => x == null ? "–" : (x < 0 ? "−" : "") + Math.abs(x).toFixed(3), f2 = x => x == null ? "–" : (x < 0 ? "−" : "") + Math.abs(x).toFixed(2);
  const lmCell = lm == null ? `<td class="n">–</td>` : `<td class="n ${held ? "held" : cls(lm)}"${held ? ` title="${esc("Held, not verified: " + ((lr[M[last]] || [])[2] || ""))}"` : ""}>${spct(lm, 1)}${held ? " †" : ""}${lastBefore ? `<br><span class="est">before the rules were written</span>` : ""}</td>`;
  const span = pr.length ? `${esc(mlab(pr[0][0]))} to ${esc(mlab(pr[pr.length - 1][0]))}` : "";
  const cmp = pr.length > 12 ? `<div class="tw"><table><thead><tr><th>Same months, ${span}</th><th class="n">Worst month</th><th class="n">Worst fall from a high</th></tr></thead>
    <tbody><tr><td>${esc(LNAME.book)}</td>${cellP(worst(bk))}${cellP(fall(bk))}</tr><tr><td>${esc(LNAME.risk2)}</td>${cellP(worst(mine))}${cellP(fall(mine))}</tr></tbody></table></div>
    <p class="ex-n">Returns before interest on cash.</p>` : "";
  return `<div class="sb" style="margin-top:18px"><p class="asof"><b>${esc(LNAME.risk2)}</b></p>
    <p class="ex-n" style="margin:2px 0 4px"><span class="lv-tag">${esc(K.label)}</span></p>
    <p class="ex-n" style="margin:2px 0 4px">What the label means: the measured difference in return per unit of risk was ${f3(R.dsr)}; our rule asks for the cautious (95%) lower bound of that difference to stay above ${f2(R.margin)}, and it was ${f3(R.lb95)}. Its two risk checks (a smaller largest loss from any one market, fewer months cut by the borrowing limit) only show that the rules work as built; they are not evidence that it is better.</p>
    <p class="ex-n" style="margin:2px 0 8px">The same book with two of the three sizing and limit rules of the line above: a floor on how calm a market is assumed to be, and the gross limit counted in 10-year bond equivalents; no ceiling on trading costs. ${esc(K.note)} The frozen book above stays the book of record. This line and the one above count as two tries whenever their live months are judged.</p>
    <div class="tw"><table><thead><tr><th></th><th class="n">${esc(mlab(M[last]))}</th><th class="n">Since its first live month<br><span style="font-weight:400">from ${esc(mlab(K.live_first))}</span></th></tr></thead>
    <tbody><tr><td>${esc(LNAME.risk2)}</td>${lmCell}<td class="n">${sinceLive == null ? "no live month yet" : spct(sinceLive, 1)}</td></tr></tbody></table></div>${cmp}</div>`;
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
  const one = key === "book" ? bookOne() : key === "watch" ? watchOne() : t.one;
  $("#strat").innerHTML = `<section class="st-open"><p class="kick">Strategies</p><h1>${esc(t.name)}</h1><p class="sub">${esc(one)}</p><p class="tools">${TOOLS_LINE}</p></section>
    <section>${scoreboard(t.cols)}${key === "book" ? riskBlock() + risk2Block() : ""}${chartBlock(t.cols)}</section>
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
    return `<a class="card" href="${k}.html"><h3>${esc(t.name)}</h3><p>${esc(k === "book" ? bookOne() : k === "watch" ? watchOne() : t.one)}</p><div class="k"><span><b>${live == null ? "–" : spct(live, 1)}</b>since going live${t.cols.length > 1 ? " (" + esc(LNAME[c]) + ")" : ""}</span><span><b>${hy == null ? "–" : spct(hy, 1)}</b>a year, 2011–2026</span></div><span class="go">Open</span></a>`; };
  $("#landCards").innerHTML = ["book", "trend", "carry", "value", "econ", "watch"].map(card).join("");
}

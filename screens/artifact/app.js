/* Investor screens, private Claude artifact. Source part 4 of 4: THE APP (views and wiring).
   Built to the owner's dashboard house rules (private project doc `claude/dashboard_house_rules_2026-12-30.md`):
   one tab, one role, the screen picked from a list; every table opens with its total and the parts sit behind a
   chevron; a button that folds columns sits in the table's own top strip; no text under labels or tables (a unit
   only, in brackets); missing is a dash; Title Case; negatives in parentheses; one look for every input box.
   Figures come from engine.js; this file holds no arithmetic of its own.
   Routes: #overview, #<tab>-<screen with hyphens>   tab = picks | criteria | record | filings | holders */
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
let D = null, S = null, V = "overview";
const UI = {mode: "pass", q: "", show: 60, order: "rank", form: "broad", tog: new Set(), fold: {}, cap: {}, last: null};
const TABS = [["overview", "Overview"], ["picks", "Picks"], ["criteria", "Criteria"], ["record", "Track Record"], ["filings", "Filings"], ["holders", "Held By"]];
const scr = () => D.screens[S];
const rt = (v, s) => `${v}-${String(s).replace(/_/g, "-")}`;
const PARTIAL = "Not every holding could be matched to a company in this run";
const notice = k => (D.notice || {})[k] || "";
const HELD = "Held back until the first scan of the new desk system is sealed";

/* ---------------------------------------------------------------- table parts */
const isOpen = (id, def) => UI.tog.has(id) ? !def : def;
const chev = (id, def, what) => { const o = isOpen(id, def); return `<button class="chev" data-act="tog" data-id="${esc(id)}" aria-expanded="${o}" aria-label="${o ? "Hide" : "Show"} ${esc(what)}">${o ? "\u25be" : "\u25b8"}</button>`; };
const nochev = `<span class="chev sp" aria-hidden="true"></span>`;
const unit = u => u ? `<span class="u">(${esc(u)})</span>` : "";
const th = c => `<th${c.num ? ' class="num"' : ""}${c.t ? ` title="${esc(c.t)}"` : ""}>${esc(c.h)}${unit(c.u)}</th>`;
const mark = why => why ? `<span class="mark" title="${esc(why)}"><i aria-hidden="true">!</i>Not Confirmed</span>` : "";
const flag = (why, out) => `<span class="flag${out ? " out" : ""}" title="${esc(why)}" role="img" aria-label="Not available yet">!</span>`;
const td = (v, cls) => `<td${cls ? ` class="${cls}"` : ""}>${v}</td>`;
const tdn = (v, cls) => td(v, "num" + (cls ? " " + cls : ""));
const lab = (lvl, ch, html, cls) => `<td class="lab l${lvl}${cls ? " " + cls : ""}">${ch}${html}</td>`;
const blank = n => "<td></td>".repeat(n);
const title = (t, u) => `<span class="ttl">${esc(t)}</span>${u ? `<span class="u in">(${esc(u)})</span>` : ""}`;
function table({name, u, why, ctl, strip, cols, head2, body, cls}){
  const st = strip || `<th colspan="${cols.length}"><div class="sr">${title(name, u)}${mark(why)}${ctl || ""}</div></th>`;
  return `<div class="tw${/\bref\b/.test(cls || "") ? " fit" : ""}"><table class="ht${cls ? " " + cls : ""}"><thead><tr class="strip">${st}</tr>${head2 || ""}<tr class="cols">${cols.map(th).join("")}</tr></thead><tbody>${body}</tbody></table></div>`;
}
const moreRow = (id, n, span) => `<tr class="more"><td colspan="${span}"><button class="sbtn" data-act="cap" data-id="${esc(id)}">Show All ${num(n)}</button></td></tr>`;
const pick = (label, key, opts, cur) => `<label class="ctl"><span>${esc(label)}</span><select class="inp" data-set="${key}" aria-label="${esc(label)}">${opts.map(([k, t]) => `<option value="${esc(k)}"${k === cur ? " selected" : ""}>${esc(t)}</option>`).join("")}</select></label>`;
const basis = rows => { rows = rows.filter(Boolean); return !rows.length ? "" : table({name: "Basis", cls: "ref", cols: [{h: "Item"}, {h: "Value"}], body: rows.map(([k, v, u]) => `<tr>${td(esc(k) + unit(u), "lab l0")}${td(v)}</tr>`).join("")}); };
function notes(id, rows){
  rows = rows.filter(r => r && r[1]);
  if (!rows.length) return "";
  return table({name: "Notes", cls: "ref", cols: [{h: "Topic"}, {h: "Note"}], body: `<tr class="total">${lab(0, chev(id, false, "Notes"), "All Notes")}${td(num(rows.length))}</tr>` +
    (isOpen(id, false) ? rows.map(([t, n]) => `<tr>${lab(1, nochev, esc(t))}${td(esc(n), "wrap")}</tr>`).join("") : "")});
}
const res = (good, text) => `<span class="res ${good ? "ok" : "no"}"><span class="ic" aria-hidden="true">${good ? "\u2713" : "\u2715"}</span>${esc(text)}</span>`;
const markHTML = m => m.kind === "pass" ? res(true, m.text) : m.kind === "fail" ? res(false, m.rules.length ? `${m.text}: ${m.rules.join(", ")}` : m.text) : `<span class="quiet">${esc(m.text)}</span>`;
const hwhy = () => notice("holders") || ((D.holders.coverage || {}).partial ? PARTIAL : "");
const invName = i => D.holders.investors[i].investor;
const rec = live => live ? `<span class="tagx">Live Record</span>` : "Replay";
const ret = x => x.held ? `${DASH}${flag(HELD, 1)}` : pc(x.ret);

/* ---------------------------------------------------------------- held by the top investors (shared by two tabs) */
function heldTable(hm, id, multi){
  const cols = [{h: "Company"}, {h: "Ticker"}, multi ? {h: "On the Lists", u: "screen and rank"} : {h: "Rank", num: 1}, {h: "Companies", num: 1}, {h: "Investors", num: 1}, {h: "Largest Holder"}, {h: "Weight", u: "share of the filed book", num: 1}];
  let body = `<tr class="total">${lab(0, chev(id, true, "Groups"), multi ? "All Companies on the Lists" : "All Passers")}${blank(2)}${tdn(num(hm.n))}${tdn(num(hm.investors))}${blank(2)}</tr>`;
  if (isOpen(id, true)) hm.groups.forEach((g, gi) => {
    const gid = `${id}:${g.id}`, def = gi === 0;
    body += `<tr class="grp">${lab(1, g.rows.length ? chev(gid, def, g.label) : nochev, esc(g.label))}${blank(2)}${tdn(num(g.rows.length))}${tdn(g.id === "none" ? "" : num(g.investors))}${blank(2)}</tr>`;
    if (!g.rows.length || !isOpen(gid, def)) return;
    const cap = UI.cap[gid] ? g.rows.length : 40;
    g.rows.slice(0, cap).forEach(x => {
      const cid = `${gid}:${x.co.c}`, top = x.holders[0];
      body += `<tr>${lab(2, x.holders.length ? chev(cid, false, "Holders") : nochev, esc(cname(x.co.n)))}${td(esc(x.co.t || ""))}${multi ? td(x.lists.map(([k, r]) => `${esc(tc(D.screens[k].label))} ${r}`).join(", ")) : tdn(x.lists[0][1])}<td></td>${tdn(x.holders.length ? num(x.holders.length) : "")}${td(top ? esc(invName(top[0])) : "")}${tdn(top ? wt(top[1]) : "")}</tr>`;
      if (x.holders.length && isOpen(cid, false)) x.holders.forEach(h => { body += `<tr class="sub">${lab(3, nochev, esc(invName(h[0])))}${blank(5)}${tdn(wt(h[1]))}</tr>`; });
    });
    if (g.rows.length > cap) body += moreRow(gid, g.rows.length, cols.length);
  });
  return table({name: multi ? "Companies Held by the Top Investors" : "Passers Held by the Top Investors", why: hwhy(), cols, body});
}

/* ---------------------------------------------------------------- overview */
function viewOverview(){
  const M = overviewModel(D), HH = hasHolders(D), anyF = M.rows.some(r => r.investor);
  const cols = [{h: "Screen"}, {h: "Kind"}, {h: "Investor"}, {h: "Rules", num: 1}, {h: "Pass Today", u: "companies", num: 1},
    ...(HH ? [{h: "Held by Top Investors", u: "companies", num: 1}, {h: "Held at 1% or More", u: "companies", num: 1}] : []),
    ...(anyF ? [{h: "In the Investor's Own 13F", u: "companies", num: 1}] : []), {h: "Paper Lists Formed", num: 1}];
  let body = `<tr class="total">${lab(0, chev("ov:scr", true, "Screens"), "All Screens")}${blank(3)}${tdn(num(M.total.pass))}${HH ? tdn(num(M.total.held)) + tdn(num(M.total.big)) : ""}${anyF ? blank(1) : ""}${blank(1)}</tr>`;
  if (isOpen("ov:scr", true)){
    body += M.rows.map(r => `<tr>${lab(1, nochev, `<a href="#${rt("picks", r.key)}">${esc(tc(r.label))}</a>`)}${td(esc(tc(r.sub)))}${td(r.investor ? esc(r.investor) : DASH)}${tdn(num(r.rules))}${tdn(num(r.pass))}${HH ? tdn(num(r.held)) + tdn(num(r.big)) : ""}${anyF ? tdn(num(r.own)) : ""}${tdn(num(r.lists))}</tr>`).join("");
    body += M.off.map(r => `<tr>${lab(1, nochev, `${esc(tc(r.label))}${flag(r.why || "Not running yet")}`)}${td(esc(tc(r.sub)))}${td(DASH)}${tdn(DASH).repeat(cols.length - 3)}</tr>`).join("");
  }
  let inv = "";
  if (HH){
    const I = investorsModel(D), ic = [{h: "Investor"}, {h: "Fund"}, {h: "Scope"}, {h: "Read"}, {h: "Quarter End"}, {h: "Filed"}, {h: "Positions", num: 1}, {h: "In the US Panel", u: "positions", num: 1}, {h: "Book Value", u: "USD billions", num: 1}];
    let ib = `<tr class="total">${lab(0, chev("ov:inv", true, "Investors"), "All Investors")}${blank(2)}${td(`${num(I.total.read)} of ${num(I.total.n)}`)}${blank(2)}${tdn(num(I.total.positions))}${tdn(num(I.total.in_panel))}${tdn(bn(I.total.value))}</tr>`;
    if (isOpen("ov:inv", true)) ib += I.rows.map(r => `<tr>${lab(1, nochev, esc(r.name))}${td(esc(r.fund))}${td(r.scope)}${r.read
      ? td(res(true, "Read")) + td(dt(r.period)) + td(dt(r.filed)) + tdn(num(r.positions)) + tdn(num(r.in_panel)) + tdn(bn(r.value))
      : td(`${DASH}${flag("The filer could not be told apart by name")}`) + td(DASH) + td(DASH) + tdn(DASH).repeat(3)}</tr>`).join("");
    inv = table({name: "Top Investors and the Filings Read", why: hwhy(), cols: ic, body: ib});
  }
  const any = M.rows.length ? D.screens[M.rows[0].key].live : null;
  $("#app").innerHTML = table({name: "Screens", cols, body}) + (HH ? heldTable(M.held, "ov:held", true) : "") + inv +
    basis([["Updated", esc(dtm(D.updated))], any && ["Accounts Filed Through", dt(any.scan)], any && ["Prices", dt(any.price_day)], HH && ["Latest 13F Quarter", dt(D.holders.quarter)],
      any && ["First Paper List", dt(any.first_formation)], ["Versions", esc([D.version, D.feed && D.feed.version, HH && D.holders.version].filter(Boolean).join(", "))]]) +
    notes("n:ov", [["Status", D.about.status_long], ["Held By", HH ? hwhy() : ""], ...(HH ? (D.holders.limits || []).map(x => ["13F Filings", x]) : [])]);
}

/* ---------------------------------------------------------------- picks */
function viewPicks(){
  const s = scr(), L = s.live, all = L.companies, pass = passers(L), near = nearOf(L), q = UI.q.trim().toLowerCase();
  let rows = q ? all.filter(c => (c.t || "").toLowerCase().startsWith(q) || (c.n || "").toLowerCase().includes(q)) : UI.mode === "pass" ? pass : UI.mode === "near" ? near : all;
  const orders = [["mc", "Market Value"], ...(L.orders || []).map(([k, t]) => [k, tc(t)]), ...(L.score ? [["q", tc(L.score.order || "score")]] : [])];
  if (!orders.some(o => o[0] === UI.order)) UI.order = "rank";
  if (UI.order !== "rank") rows = [...rows].sort((a, b) => (b[UI.order] ?? -1e18) - (a[UI.order] ?? -1e18));
  const ids = L.rules, rc = L.cols, sc = L.score, miss = !!q || UI.mode !== "pass", fixed = miss ? 6 : 5;
  const cols = [{h: "Rank", num: 1}, {h: "Company"}, {h: "Ticker"}, {h: "Sector"}, ...(miss ? [{h: "Misses"}] : []), {h: "Market Value", u: "USD billions", num: 1},
    ...rc.map(c => ({h: tc(c.h), u: full(c.s), t: ruleOf(s, c.id).plain})), ...(sc ? [{h: tc(sc.h), u: full(sc.s), t: sc.tip, num: 1}] : [])];
  const runs = []; rc.forEach(c => { const g = runs[runs.length - 1]; if (g && g[0] === c.grp) g[1]++; else runs.push([c.grp, 1]); });
  const head2 = `<tr class="grps"><th colspan="${fixed}"></th>${runs.map(([g, n]) => `<th colspan="${n}">${esc(tc(g))}</th>`).join("")}${sc ? "<th></th>" : ""}</tr>`;
  const ctl = pick("Show", "mode", [["pass", `Pass All Rules (${num(pass.length)})`], ["near", `Miss by One (${num(near.length)})`], ["all", `Every Company (${num(all.length)})`]], UI.mode) +
    pick("Order", "order", [["rank", "List Rank"], ...orders], UI.order) +
    `<label class="ctl"><span>Find</span><input class="inp" type="search" id="q" placeholder="Name or Ticker" value="${esc(UI.q)}" aria-label="Find a Company"></label>`;
  let body = `<tr class="total"><td></td>${td(`Pass All ${ids.length} Rules: ${num(L.n_pass)} of ${num(L.n_eligible)}`, "lab l0")}${blank(fixed - 2)}${ids.map(id => td(L.rule_pass && L.rule_pass[id] != null ? num(L.rule_pass[id]) : DASH)).join("")}${sc ? "<td></td>" : ""}</tr>`;
  body += rows.slice(0, UI.show).map(c => {
    const fl = failsOf(L, c), cid = `co:${S}:${c.c}`, open = isOpen(cid, false);
    const why = c.rank ? "" : c.house ? `Outside the Screen: ${tc(c.ex || "industry")}` : fl.length <= 2 ? fl.map(id => tc(ruleOf(s, id).title)).join(", ") : `${fl.length} Rules`;
    const top = c.rank && L.top_n && c.rank <= L.top_n ? `<span class="tagx" title="${esc(L.top_note || "")}">Top ${L.top_n}</span>` : "";
    const cells = ids.map((id, i) => { const good = c.f[i] === "1", t = cellText(c.v[i]);
      return `<td><span class="cell ${good ? "ok" : t.main === DASH && !t.aux ? "no na" : "no"}"><span class="ic" aria-hidden="true">${good ? "\u2713" : "\u2715"}</span><span>${esc(t.main)}</span>${t.aux ? `<small>${esc(t.aux)}</small>` : ""}<span class="sro">${good ? "passes" : "fails"}</span></span></td>`; }).join("");
    return `<tr class="row" data-act="tog" data-id="${esc(cid)}">${tdn(c.rank || "")}${lab(0, chev(cid, false, "Rules"), `${esc(cname(c.n))}${top}`, "co")}${td(esc(c.t || ""))}${td(esc(c.sec || ""))}${miss ? td(why ? `<span class="res no">${esc(why)}</span>` : "") : ""}${tdn(bn(c.mc))}${cells}${sc ? tdn(c.q == null ? DASH : `<span class="qbar"><i style="width:${Math.round(c.q * 100)}%"></i></span>${Math.round(c.q * 100)}`) : ""}</tr>` +
      (open ? detailRow(s, L, c, cols.length) : "");
  }).join("");
  if (!rows.length) body += `<tr><td></td>${td(DASH, "lab l0")}${blank(cols.length - 2)}</tr>`;
  if (rows.length > UI.show) body += `<tr class="more"><td colspan="${cols.length}"><button class="sbtn" data-act="more">Show ${Math.min(60, rows.length - UI.show)} More</button><span class="quiet">${num(UI.show)} of ${num(rows.length)}</span></td></tr>`;
  const ch = s.record && s.record.changes;
  $("#app").innerHTML = table({name: "Picks", ctl, cols, head2, body, cls: "picks"}) +
    basis([["Accounts Filed Through", dt(L.scan)], ["Prices", dt(L.price_day)], !s.no_y10 && ["10-Year Treasury Yield", `${pc(L.y10, 2)} on ${dt(L.y10_day)}`], ["Stock Set", `${num(L.n_eligible)} Companies`],
      ["First Paper List", dt(L.first_formation)], ch && [`New since ${dt(ch.since)}`, ch.new.length ? ch.new.map(esc).join(", ") : DASH], ch && [`Dropped since ${dt(ch.since)}`, ch.dropped.length ? ch.dropped.map(esc).join(", ") : DASH]]) +
    notes(`n:pk:${S}`, [["Looks For", s.one_line], ["Stock Set", s.universe], ["Order", s.ranking], ["Reading the List", s.picks_note || "Industries come from SEC industry codes, which class a few companies differently from the back-test. The size cut-off is set by count, about where the 1,500th-largest US company falls. This is a paper screen, not advice."]]);
}
function detailRow(s, L, c, span){
  const rows = L.rules.map((id, i) => { const good = c.f[i] === "1", t = cellText(c.v[i]);
    return `<tr>${td(esc(tc(ruleOf(s, id).title)), "lab l0")}${td(`${esc(t.main)}${t.aux ? `<small>${esc(t.aux)}</small>` : ""}`)}${td(res(good, good ? "Pass" : "Fail"))}${td(esc(c.d[i]), "wrap")}</tr>`; }).join("");
  const facts = [["Share Price", usd(c.px)], ["Latest Fiscal Year", dt(c.fy)], ...((c.notes || []).length ? [["Data Notes", DASH, c.notes.join("; ")]] : [])]
    .map(([k, v, n]) => `<tr>${td(esc(k), "lab l0")}${td(v)}<td></td>${td(n ? esc(n) : "", "wrap")}</tr>`).join("");
  const sec = `<tr>${td("SEC Filings", "lab l0")}${blank(2)}${td(`<a href="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=${encodeURIComponent(c.c)}&type=10-K" target="_blank" rel="noopener noreferrer">Annual Reports at the SEC</a>`)}</tr>`;
  return `<tr class="detail"><td colspan="${span}"><div class="in"><table class="ht inner"><thead><tr class="cols">${[{h: "Rule"}, {h: "Value"}, {h: "Result"}, {h: "Detail"}].map(th).join("")}</tr></thead><tbody>${rows}${facts}${sec}</tbody></table></div></td></tr>`;
}

/* ---------------------------------------------------------------- criteria */
function viewCriteria(){
  const s = scr(), L = s.live, id = `cr:${S}`;
  const cols = [{h: "Rule"}, {h: "Group"}, {h: "Requires"}, {h: "Number"}, {h: "Source"}, {h: "Pass Today", u: "companies", num: 1}, {h: "Share", u: "of the stock set", num: 1}];
  const share = n => `<span class="qbar"><i style="width:${Math.round(100 * n / L.n_eligible)}%"></i></span>${pc(n / L.n_eligible, 0)}`;
  let body = `<tr class="total">${lab(0, chev(id, true, "Rules"), `All ${s.rules.length} Rules`)}${blank(4)}${tdn(num(L.n_pass))}${tdn(share(L.n_pass))}</tr>`;
  if (isOpen(id, true)) body += s.rules.map(r => { const n = L.rule_pass ? L.rule_pass[r.id] : null, rid = `${id}:${r.id}`;
    return `<tr>${lab(1, r.why ? chev(rid, false, "Reason") : nochev, esc(tc(r.title)))}${td(esc(tc(r.group)))}${td(esc(r.plain), "wrap")}${td(esc(r.number))}${td(`<span class="src">${r.src ? esc(tc(r.src)) : r.source === "his words" ? "His Number" : "Our Reading"}</span>`)}${tdn(num(n))}${tdn(n == null ? DASH : share(n))}</tr>` +
      (r.why && isOpen(rid, false) ? `<tr class="sub">${lab(2, nochev, "Reason")}<td></td><td class="wrap" colspan="5">${esc(r.why)}</td></tr>` : ""); }).join("");
  const blind = (s.blind || []).length ? table({name: "Not Seen by the Screen", cls: "ref", cols: [{h: "Rule Not Computable"}], body: s.blind.map(b => `<tr>${td(esc(b), "lab l0 wrap")}</tr>`).join("")}) : "";
  $("#app").innerHTML = table({name: "Rules", cols, body}) + blind +
    notes(`n:cr:${S}`, [["Looks For", s.one_line], ["Stock Set", s.universe], ["Order", s.ranking], ["Holding", s.form], ["Not Seen", s.blind_note], ["Labels", (s.labels || []).join(". ")]]);
}

/* ---------------------------------------------------------------- track record */
function chartSVG(h, form, W){
  const slim = W < 620, G = growth(h, form), n = h.years.length, H = slim ? 300 : 380, ml = slim ? 36 : 46, mr = slim ? 42 : 190, mt = 14, mb = 30, gapY = slim ? 15 : 30;
  const max = Math.max(...G.flatMap(g => g.v)), step = max > 800 ? 250 : max > 400 ? 100 : 50, top = Math.ceil(max / step) * step;
  const x = i => ml + (W - ml - mr) * i / n, y = v => mt + (H - mt - mb) * (1 - v / top);
  let g = "";
  for (let t = 0; t <= top; t += step) g += `<line class="${t ? "grid" : "axis"}" x1="${ml}" x2="${W - mr}" y1="${y(t)}" y2="${y(t)}"/><text x="${ml - 8}" y="${y(t) + 4}" text-anchor="end">${num(t)}</text>`;
  h.years.forEach((yr, i) => { if (slim ? i % 4 === 3 : (i % 2 === 1 || i === n - 1)) g += `<text x="${x(i + 1)}" y="${H - 8}" text-anchor="middle">${yr}</text>`; });
  g += `<text x="${x(0)}" y="${H - 8}" text-anchor="middle">Start</text>`;
  const ends = G.map(s => ({s, y: y(s.v[n])})).sort((a, b) => a.y - b.y);
  for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < gapY) ends[i].y = ends[i - 1].y + gapY;
  const over = ends[ends.length - 1].y - (H - mb - 4); if (over > 0) ends.forEach(e => e.y -= over);
  [...G].reverse().forEach(s => { g += `<path d="${s.v.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("")}" fill="none" stroke="var(--${s.cls})" stroke-width="${s.cls === "s1" ? 3 : 2}" stroke-linejoin="round" stroke-linecap="round"/>`; });
  G.forEach(s => { g += `<circle cx="${x(n)}" cy="${y(s.v[n])}" r="4.5" fill="var(--${s.cls})" stroke="var(--card)" stroke-width="2"/>`; });
  ends.forEach(e => { g += slim ? `<text class="endv" x="${x(n) + 9}" y="${e.y + 4}">${num(Math.round(e.s.v[n]))}</text>`
    : `<line x1="${x(n) + 6}" x2="${x(n) + 14}" y1="${y(e.s.v[n])}" y2="${e.y - 4}" stroke="var(--line2)"/><text class="endv" x="${x(n) + 18}" y="${e.y - 2}">${num(Math.round(e.s.v[n]))}</text><text x="${x(n) + 18}" y="${e.y + 12}">${esc(e.s.name)}</text>`; });
  g += `<line class="cross" id="cross" y1="${mt}" y2="${H - mb}" x1="0" x2="0" style="display:none"/><rect id="hit" x="${ml}" y="${mt}" width="${W - ml - mr}" height="${H - mt - mb}" fill="transparent"/>`;
  return {svg: `<svg class="chart" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Value of 100 invested at the start of ${h.years[0]}, by year, for the screen, the market, similar stocks and a plain quant portfolio">${g}</svg>`, G, x, n, ml, mr, W, slim};
}
/* a dot (or a diamond) on a range, on one scale with a zero line */
function rangeSVG(lo, hi, a, b, dot, tick, label){
  const W = 150, x = v => 6 + (W - 12) * (v - lo) / (hi - lo);
  return `<svg class="rng" viewBox="0 0 ${W} 16" width="${W}" height="16" role="img" aria-label="${esc(label)}"><line class="axis" x1="${x(0)}" x2="${x(0)}" y1="1" y2="15"/>
    <line x1="${x(Math.max(lo, a))}" x2="${x(Math.min(hi, b))}" y1="8" y2="8" stroke="var(--line2)" stroke-width="5" stroke-linecap="round"/>${tick == null ? "" : `<line x1="${x(tick)}" x2="${x(tick)}" y1="2" y2="14" stroke="var(--ink)" stroke-width="2"/>`}
    ${tick == null ? `<circle cx="${x(dot)}" cy="8" r="4.5" fill="var(--ink)" stroke="var(--card)" stroke-width="2"/>` : `<rect x="${x(dot) - 4.5}" y="3.5" width="9" height="9" transform="rotate(45 ${x(dot)} 8)" fill="var(--s1)" stroke="var(--card)" stroke-width="2"/>`}</svg>`;
}
function chartWidth(){ const a = $("#app"), cs = getComputedStyle(a), pad = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0);
  return Math.max(300, Math.round((a.clientWidth || 900) - pad - 30)); }
function viewRecord(){
  const s = scr(), h = s.history, A = D.about, L = s.live, R = replayModel(s);
  const first = (L && L.first_formation) || s.first_formation || D.first_formation, forms = ((s.record || {}).formations || []).length;
  let out = "", C = null, K = null;
  if (h){
    const form = UI.form, y0 = h.years[0], y1 = h.years[h.years.length - 1], G = growth(h, form), o = h.series[form === "inv" ? "broad" : "inv"], showY = !UI.fold["bt:years"];
    const lines = [G[0], {name: form === "inv" ? "All Passers" : `${h.N}-Stock Version`, y: o.y, ann: o.ann, fall: o.fall, end: o.end}, G[1], G[2], G[3]];
    const cols = [{h: "Line"}, ...(showY ? h.years.map(y => ({h: String(y), num: 1})) : []), {h: "Return a Year", num: 1}, {h: "Worst Fall", u: "from a peak", num: 1}, {h: "Value of 100", u: `at the end of ${y1}`, num: 1}];
    const ver = pick("Version", "form", [["broad", "All Passers"], ["inv", `${h.N} Stocks`]], form), btn = `<button class="sbtn" data-act="fold" data-id="bt:years">${showY ? "Hide" : "Show"} Years</button>`;
    const strip = showY ? `<th><div class="sr">${title("Back-Test", "after trading costs")}</div></th><th colspan="${h.years.length}"><div class="sr">${btn}${ver}</div></th><th colspan="3"></th>`
      : `<th colspan="4"><div class="sr">${title("Back-Test", "after trading costs")}${btn}${ver}</div></th>`;
    const body = lines.map((l, i) => `<tr${i ? "" : ' class="total"'}>${lab(0, `<i class="sw"${l.cls ? ` style="background:var(--${l.cls})"` : ""}></i>`, esc(l.name))}${showY ? l.y.map(v => tdn(pc(v, 0))).join("") : ""}${tdn(pc(l.ann))}${tdn(pc(l.fall, 0))}${tdn(num(l.end, 0))}</tr>`).join("");
    C = chartSVG(h, form, chartWidth()); K = checksModel(h, form);
    const gapRows = K.gaps.map(r => `<tr>${td(esc(r.check), "lab l0")}${td(esc(r.period))}${td(esc(r.against))}${tdn(pc(r.v), tone(r.v))}${tdn(pc(r.lo))}${tdn(pc(r.hi))}${td(rangeSVG(K.span[0], K.span[1], r.lo, r.hi, r.v, null, `${r.period} against ${r.against}`))}${td(`<span class="res ${r.reading.cls === "pos" ? "ok" : r.reading.cls === "neg" ? "no" : "flat"}">${r.reading.text}</span>`)}</tr>`).join("");
    const rollRows = K.roll.map(r => `<tr>${td(esc(r.against), "lab l0")}${tdn(num(r.n))}${tdn(pc(r.ahead, 0))}${tdn(pc(r.worst), tone(r.worst))}${tdn(pc(r.median), tone(r.median))}${tdn(pc(r.best), tone(r.best))}${tdn(pc(r.last), tone(r.last))}${tdn(`${num(r.last_place)} of ${num(r.n)}`)}${td(rangeSVG(K.rspan[0], K.rspan[1], r.worst, r.best, r.last, r.median, `Against ${r.against}`))}</tr>`).join("");
    out += table({cols, strip, body, cls: "years"}) +
      `<div class="tw card"><div class="sr strip">${title(`Value of 100 Invested at the Start of ${y0}`, "back-test, after trading costs")}</div>${C.slim ? `<div class="legend">${C.G.map(g => `<span><i style="background:var(--${g.cls})"></i>${esc(g.name)}</span>`).join("")}</div>` : ""}${C.svg}</div>` +
      table({name: "Yearly Gap Checks", cls: "list", cols: [{h: "Check"}, {h: "Period"}, {h: "Against"}, {h: "Yearly Gap", num: 1}, {h: "Low", u: "likely range", num: 1}, {h: "High", u: "likely range", num: 1}, {h: "Range"}, {h: "Reading"}], body: gapRows}) +
      table({name: "Five-Year Stretches", u: "yearly gap", cls: "list", cols: [{h: "Against"}, {h: "Stretches", num: 1}, {h: "Ahead", u: "share of stretches", num: 1}, {h: "Worst", num: 1}, {h: "Typical", num: 1}, {h: "Best", num: 1}, {h: `2021\u2013${y1}`, num: 1}, {h: `Rank of 2021\u2013${y1}`, num: 1}, {h: "Range"}], body: rollRows}) +
      ((A.funnel || []).length ? table({name: tc(A.funnel_title || "Investors Counted"), cls: "list", cols: [{h: "Step"}, {h: "Count", num: 1}, {h: "Note"}], body: A.funnel.map(f => `<tr>${td(esc(tc(f.label)), "lab l0")}${tdn(num(f.n))}${td(esc(f.note), "wrap")}</tr>`).join("")}) : "");
  }
  if (R){
    const id = `rp:${S}`, cols = [{h: "List Formed"}, {h: "Held Until"}, {h: "Record"}, {h: "Status"}, {h: "Stocks", num: 1}, {h: "The List", u: "return", num: 1}, {h: "All Large US Companies", u: "return", num: 1}, {h: "S&P 500 Fund", u: "return", num: 1}];
    const rv = (q, k) => q.held && q[k] == null ? `${DASH}${flag(HELD, 1)}` : pc(q[k]);
    let body = `<tr class="total">${lab(0, chev(id, true, "Quarters"), "Whole Period")}${td(dt(R.total.to))}${blank(3)}${tdn(pc(R.total.picks))}${tdn(pc(R.total.univ))}${tdn(pc(R.total.spy))}</tr>`;
    if (isOpen(id, true)) body += R.quarters.map(q => `<tr>${lab(1, nochev, dt(q.from))}${td(q.complete ? dt(q.to) : dt(q.through))}${td(rec(q.live))}${td(q.complete ? "Complete" : q.through ? "In Progress" : DASH)}${tdn(num(q.n))}${tdn(rv(q, "picks"))}${tdn(rv(q, "univ"))}${tdn(rv(q, "spy"))}</tr>`).join("");
    out += table({name: "Replay, Quarter by Quarter", u: "before trading costs", cols, body});
  }
  $("#app").innerHTML = out +
    basis([["Rules Frozen", dt(s.frozen || (h && h.frozen))], ["First Paper List", dt(first)], ["Lists Recorded", num(forms)], ["First Reading", "After 12 Lists"],
      h ? ["Back-Test Years", `${h.years[0]}\u2013${h.years[h.years.length - 1]}`] : ["Back-Test", DASH], K && ["Calendar Years Ahead of the Market", `${num(K.years_ahead[0])} of ${num(K.years_ahead[1])}`], h && ["Back-Test Data", "WRDS: CRSP, Compustat, I/B/E/S"]]) +
    notes(`n:rc:${S}`, [["Status", A.status_long], !h && ["Back-Test", s.no_history || "The back-test of this screen has not been run. Until it has, there is nothing to say about its past."],
      ...(h ? (A.checks || []).map(c => [tc(c.t), c.d]) : []), K && ["Style Effects", `The gap after style effects is what is left once the return from simply holding ${K.tilts.length ? K.tilts.join(" and ") : "the market"} is taken out. Index funds sell those tilts cheaply.`],
      h && ["Counting", A.funnel_verdict], h && ["In Progress", A.in_progress], h && ["Lines", "Similar stocks hold the same sectors as the list. The plain quant portfolio buys cheap, rising, profitable companies with improving estimates."],
      R && ["Replay", `The frozen rules re-run at each quarter-end the public data covers, using only accounts filed by that day, each list held to the next quarter-end${R.note ? ` (${R.note})` : ""}. Lists formed before ${dt(first)} came before the rules were frozen: a check, not the live record. The whole period is the quarters compounded on this page.`]]);
  if (C) bindChart(h, C);
}
function bindChart(h, C){
  const hit = $("#hit"), cross = $("#cross"), tip = $("#tip");
  if (!hit || !hit.ownerSVGElement) return;
  const svg = hit.ownerSVGElement, hide = () => { tip.hidden = true; cross.style.display = "none"; };
  hit.onpointermove = e => { const r = svg.getBoundingClientRect(), px = (e.clientX - r.left) * C.W / r.width;
    const i = Math.max(0, Math.min(C.n, Math.round((px - C.ml) / ((C.W - C.ml - C.mr) / C.n))));
    cross.setAttribute("x1", C.x(i)); cross.setAttribute("x2", C.x(i)); cross.style.display = "";
    tip.innerHTML = `<b>${i ? `End of ${h.years[i - 1]}` : `Start of ${h.years[0]}`}</b>` + C.G.map(g => `<div class="r"><span><i style="background:var(--${g.cls})"></i>${esc(g.name)}</span><span>${num(Math.round(g.v[i]))}</span><span>${i ? pc(g.y[i - 1], 0) : ""}</span></div>`).join("");
    tip.hidden = false;
    const x = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8), y = Math.max(8, e.clientY - tip.offsetHeight - 12);
    tip.style.left = Math.max(8, x) + "px"; tip.style.top = y + "px"; };
  hit.onpointerleave = hide;
}

/* ---------------------------------------------------------------- filings */
function viewFilings(){
  const s = scr(), M = filingsModel(D, S), why = notice("filings") || (M.partial ? PARTIAL : ""), fid = `fl:${S}`;
  if (M.none){ $("#app").innerHTML = basis([["Investor", esc(M.investor)], ["Latest Filing", DASH]]) + notes(`n:fl:${S}`, M.limits.map(x => ["13F Filings", x])); return; }
  const coRow = (lvl, x) => `<tr>${lab(lvl, nochev, esc(cname(x.co.n)))}${td(esc(x.co.t || ""))}${tdn(x.co.rank)}<td></td>${tdn(wt(x.w))}</tr>`;
  let b1 = `<tr class="total">${lab(0, chev(`${fid}:p`, true, "Groups"), "All Passers")}${blank(2)}${tdn(num(M.passers))}${tdn(wt(M.weight))}</tr>`;
  if (isOpen(`${fid}:p`, true)) [["in", "In the Latest Filing", M.inF, true], ["out", "Not in the Latest Filing", M.out, false]].forEach(([g, label, rows, def]) => {
    const gid = `${fid}:p:${g}`, cap = UI.cap[gid] ? rows.length : 40;
    b1 += `<tr class="grp">${lab(1, rows.length ? chev(gid, def, label) : nochev, label)}${blank(2)}${tdn(num(rows.length))}${tdn(g === "in" ? wt(M.weight) : "")}</tr>`;
    if (rows.length && isOpen(gid, def)) b1 += rows.slice(0, cap).map(x => coRow(2, x)).join("") + (rows.length > cap ? moreRow(gid, rows.length, 5) : "");
  });
  const name = r => esc(cname(r.n || r.t || DASH));
  const HM = holdingsModel(D, S);
  let t1b = "";
  if (HM){
    let bh = `<tr class="total">${lab(0, chev(`${fid}:h`, true, "Groups"), "All Positions")}${blank(2)}${tdn(num(HM.positions))}${tdn(wt(HM.weight))}${blank(2)}</tr>`;
    if (isOpen(`${fid}:h`, true)) HM.groups.forEach(g => { const gid = `${fid}:h:${g.id}`, cap = UI.cap[gid] ? g.rows.length : 40;
      bh += `<tr class="grp">${lab(1, g.rows.length ? chev(gid, false, g.label) : nochev, g.label)}${blank(2)}${tdn(num(g.rows.length))}${tdn(g.rows.length ? wt(g.weight) : "")}${blank(2)}</tr>`;
      if (g.rows.length && isOpen(gid, false)) bh += g.rows.slice(0, cap).map(r => { const m = markOf(s, r);
        return `<tr>${lab(2, nochev, name(r))}${td(esc(r.t || ""))}${td(esc(r.sector || ""))}<td></td>${tdn(wt(r.weight))}${tdn(num(r.shares))}${td(m.kind === "fail" && m.rules.length ? `<span class="res no">${esc(m.rules.join(", "))}</span>` : "")}</tr>`; }).join("") + (g.rows.length > cap ? moreRow(gid, g.rows.length, 7) : ""); });
    t1b = table({name: "Holdings in the Latest Filing", u: HM.scan ? `marked on the screen of ${dt(HM.scan)}` : "", why, cols: [{h: "Company"}, {h: "Ticker"}, {h: "Sector"}, {h: "Positions", num: 1}, {h: "Weight", u: "share of the filed book", num: 1}, {h: "Shares", num: 1}, {h: "Rules Failed"}], body: bh});
  }
  let b2 = `<tr class="total">${lab(0, chev(`${fid}:b`, true, "Quarters"), "All Quarters")}${blank(2)}${tdn(num(M.buys.n))}${tdn(num(M.buys.inside))}${tdn(num(M.buys.passed))}${blank(2)}</tr>`;
  if (isOpen(`${fid}:b`, true)) M.quarters.forEach(q => { const qid = `${fid}:b:${q.q}`;
    b2 += `<tr class="grp">${lab(1, q.n ? chev(qid, false, "Positions") : nochev, dt(q.q))}<td></td>${td(dt(q.filed))}${tdn(num(q.n))}${tdn(num(q.inside))}${tdn(num(q.passed))}${tdn(q.n ? wt(q.weight) : "")}<td></td></tr>`;
    if (q.n && isOpen(qid, false)) b2 += q.rows.map(r => `<tr>${lab(2, nochev, name(r))}${td(esc(r.t || ""))}${blank(4)}${tdn(wt(r.weight))}${td(markHTML(markOf(s, r)))}</tr>`).join(""); });
  let t3 = "";
  if (M.changes){
    let b3 = `<tr class="total">${lab(0, chev(`${fid}:c`, true, "Groups"), "All Changes")}<td></td>${tdn(num(M.changes.n))}${blank(3)}</tr>`;
    if (isOpen(`${fid}:c`, true)) M.changes.groups.forEach(g => { const gid = `${fid}:c:${g.id}`, cap = UI.cap[gid] ? g.rows.length : 25;
      b3 += `<tr class="grp">${lab(1, g.rows.length ? chev(gid, false, g.label) : nochev, g.label)}<td></td>${tdn(num(g.rows.length))}${blank(3)}</tr>`;
      if (g.rows.length && isOpen(gid, false)) b3 += g.rows.slice(0, cap).map(r => `<tr>${lab(2, nochev, name(r))}${td(esc(r.t || ""))}<td></td>${tdn(wt(r.weight))}${tdn(sharesText(g.id, r) + (r.split ? flag("Looks like a share split, not a purchase or a sale", 1) : ""))}${td(markHTML(markOf(s, r)))}</tr>`).join("") + (g.rows.length > cap ? moreRow(gid, g.rows.length, 6) : ""); });
    t3 = table({name: "Changes in the Latest Quarter", u: `${dt(M.changes.period)} against ${dt(M.changes.against)}`, why, cols: [{h: "Change"}, {h: "Ticker"}, {h: "Positions", num: 1}, {h: "Weight", u: "sold: before the sale", num: 1}, {h: "Shares", u: "change", num: 1}, {h: "On the Screen before the Quarter"}], body: b3});
  }
  const LS = M.lists, O = {}; (LS.O || []).forEach(x => { O[x.from] = x; });
  const to = x => x.to ? dt(x.to) : dt(x.through);
  const t4 = (LS.B || []).length || (LS.O || []).length ? table({name: "Paper Lists", u: "equal weight, before trading costs", why, cls: "list", cols: [{h: "From"}, {h: "To"}, {h: "Record"}, {h: "The Screen's List", u: "stocks", num: 1}, {h: "Return", num: 1}, {h: "In the Filing", u: "stocks", num: 1}, {h: "Return", num: 1}],
      body: (LS.S || []).map(x => { const o = O[x.from]; return `<tr>${td(dt(x.from), "lab l0")}${td(to(x))}${td(rec(x.live || (o && o.live)))}${tdn(num(x.n))}${tdn(ret(x))}${tdn(o ? num(o.n) : DASH)}${tdn(o && o.n ? ret(o) : DASH)}</tr>`; }).join("")}) +
    ((LS.B || []).length ? table({name: "New Buys of Each Filing", u: "held from its filing day to the next", why, cls: "list", cols: [{h: "Quarter End"}, {h: "Filed"}, {h: "Held From"}, {h: "Held To"}, {h: "Record"}, {h: "New Buys", num: 1}, {h: "Return", num: 1}],
      body: LS.B.map(x => `<tr>${td(dt(x.filing), "lab l0")}${td(dt(x.filed))}${td(dt(x.from))}${td(dt(x.through))}${td(rec(x.live))}${tdn(num(x.n))}${tdn(x.n ? ret(x) : DASH)}</tr>`).join("")}) : "") : "";
  const c = M.catch;
  $("#app").innerHTML = table({name: "Passers in the Latest Filing", why, cols: [{h: "Company"}, {h: "Ticker"}, {h: "Rank", num: 1}, {h: "Companies", num: 1}, {h: "Weight", u: "share of the filed book", num: 1}], body: b1}) + t1b +
    table({name: "New Positions of 1% or More", why, cols: [{h: "Quarter"}, {h: "Ticker"}, {h: "Filed"}, {h: "Positions", num: 1}, {h: "Inside the Stock Set", num: 1}, {h: "Passed This Screen", num: 1}, {h: "Weight", u: "share of the filed book", num: 1}, {h: "On the Screen before the Purchase"}], body: b2}) + t3 + t4 +
    basis([["Investor", esc(M.investor)], M.filer && ["Filer", esc(M.filer.sec_name || M.filer.name)], ["Quarter End", dt(M.latest.period)], ["Filed", dt(M.latest.filed)], M.latest.amendments != null && ["Amendments", num(M.latest.amendments)], M.latest.last_amended && ["Last Amended", dt(M.latest.last_amended)], ["Positions", num(M.book.positions)], ["Book Value", bn(M.book.value), "USD billions"],
      ["Matched to a Company", pc(M.book.matched_share, 0)], ["In the Screens' Panel", pc(M.book.panel_share, 0)], ["Quarters Judged", num((c.quarters || []).length)], ["Pass Rate", pc(c.rate, 0)], ["Pass Rate by Chance", pc(c.chance, 0)],
      ["Positions Needed for a Rate", num(c.min)], M.changes && ["Screen Day for the Changes", dt(M.changes.scan)]]) +
    notes(`n:fl:${S}`, [["Check", why], c.why_none && ["Pass Rate", `No rate: ${c.why_none}.`], ["Reading", "This tab describes; it does not test the screen. Each new position is set against the screen as it stood at the quarter-end before the purchase."], ["Shares", "Added means at least 20% more shares; a share split can look like an addition or a cut."], ...M.limits.map(x => ["13F Filings", x])]);
}

/* ---------------------------------------------------------------- held by */
function viewHolders(){
  const I = investorsModel(D);
  $("#app").innerHTML = heldTable(heldModel(D, [S]), `hb:${S}`, false) +
    basis([["Latest 13F Quarter", dt(D.holders.quarter)], ["Investors Read", `${num(I.total.read)} of ${num(I.total.n)}`]]) +
    notes(`n:hb:${S}`, [["Check", hwhy()], ...(D.holders.limits || []).map(x => ["13F Filings", x])]);
}

/* ---------------------------------------------------------------- shell */
const VIEW = {overview: viewOverview, picks: viewPicks, criteria: viewCriteria, record: viewRecord, filings: viewFilings, holders: viewHolders};
const hasTab = (k, s) => k === "filings" ? !!(D.filings && D.filings[s]) : k === "holders" ? hasHolders(D) : true;
function draw(keep){
  const y = keep ? scrollY : 0;
  VIEW[V]();
  if (keep) scrollTo(0, y);
}
function route(){
  const m = location.hash.replace(/^#/, "").match(/^([a-z]+)-(.+)$/), key = m ? m[2].replace(/-/g, "_") : null, live = liveKeys(D);
  if (m && live.includes(key) && VIEW[m[1]] && m[1] !== "overview"){ S = key; V = hasTab(m[1], key) ? m[1] : "picks"; UI.last = key; }
  else { S = null; V = "overview"; }
  const target = k => { const want = S || UI.last || live[0]; return hasTab(k, want) ? want : live.find(x => hasTab(k, x)); };
  $(".tabs").innerHTML = TABS.filter(([k]) => k === "overview" || target(k)).map(([k, t]) => `<a href="#${k === "overview" ? "overview" : rt(k, target(k))}"${k === V ? ' aria-current="page"' : ""}>${t}</a>`).join("");
  const bar = $("#bar");
  bar.hidden = !S;
  bar.innerHTML = S ? `<label class="ctl"><span>Screen</span><select class="inp" id="screen" aria-label="Screen">${live.filter(k => hasTab(V, k)).map(k => `<option value="${k}"${k === S ? " selected" : ""}>${esc(tc(D.screens[k].label))}</option>`).join("")}</select></label><span class="from">${esc(scr().from)}</span>` : "";
  $("#tip").hidden = true;
  draw(false);
}
function onClick(e){
  if (e.target.closest("a")) return;
  const t = e.target.closest("[data-act]");
  if (!t) return;
  const a = t.dataset.act, id = t.dataset.id;
  if (a === "tog"){ if (UI.tog.has(id)) UI.tog.delete(id); else UI.tog.add(id); }
  else if (a === "fold") UI.fold[id] = !UI.fold[id];
  else if (a === "cap") UI.cap[id] = true;
  else if (a === "more") UI.show += 60;
  else return;
  draw(true);
}
function onChange(e){
  const t = e.target;
  if (t.id === "screen"){ UI.q = ""; UI.mode = "pass"; UI.show = 60; UI.order = "rank"; location.hash = "#" + rt(V, t.value); return; }
  const k = t.dataset && t.dataset.set;
  if (!k) return;
  UI[k] = t.value;
  if (k === "mode"){ UI.q = ""; UI.show = 60; UI.order = "rank"; }
  draw(true);
}
function onInput(e){
  if (e.target.id !== "q") return;
  UI.q = e.target.value; UI.show = 60;
  draw(true);
  const n = $("#q"); if (n && n.focus){ n.focus(); n.setSelectionRange(n.value.length, n.value.length); }
}
async function start(){
  const r = await fetch("payload.json");
  if (!r.ok) throw new Error("payload " + r.status);
  D = await r.json();
  $("#shell").hidden = false;
  $("#status").innerHTML = `<i aria-hidden="true">!</i>${esc(tc(D.about.status))}`;
  $("#status").title = D.about.status_long || "";
  $("#foot").textContent = `Updated ${dtm(D.updated)}. Company figures from SEC filings (as filed), prices via Massive, 10-year Treasury yield from FRED, holdings from the SEC's 13F filings. Paper screens for research; not investment advice.`;
  const app = $("#app");
  app.onclick = onClick; app.onchange = onChange; app.oninput = onInput; $("#bar").onchange = onChange;
  addEventListener("hashchange", () => { route(); scrollTo(0, 0); });
  route();
  let rw = innerWidth, rt0 = 0;
  addEventListener("resize", () => { clearTimeout(rt0); rt0 = setTimeout(() => { if (innerWidth !== rw){ rw = innerWidth; if (V === "record") draw(true); } }, 150); });
}
start().catch(e => { $("#shell").hidden = false; $("#app").innerHTML = table({name: "Data", cls: "ref", cols: [{h: "Item"}, {h: "Value"}], body: `<tr>${td("Payload", "lab l0")}${td(`${DASH}${flag(e.message)}`)}</tr>`}); });

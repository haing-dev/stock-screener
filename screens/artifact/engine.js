/* Investor screens, private Claude artifact. Source part 3 of 4: THE ENGINE.
   Pure functions only: the formats of the house rules and every figure the page derives from the feed payload.
   No page access, so `node screens/artifact/check.js` runs it against a payload and compares it with the feed's own lines.
   House rules applied here: missing is a dash; negatives in parentheses; thousands separators; one scale a table
   (market and book values in USD billions); Title Case for labels; words in full. */
"use strict";
const DASH = "\u2013";
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const LOWER = new Set("a an and as at by for from in of on or per the to with after before during since until through against than into over under".split(" "));
const FULL = {"Op.": "Operating", "yrs": "years", "yr": "year", "vs": "against", "pts": "points"};
const full = s => String(s ?? "").split(" ").map(w => FULL[w] || w).join(" ");
const capWord = w => w.split("-").map(p => p.replace(/^([("'\u201c]?)([a-z])/, (m, a, b) => a + b.toUpperCase())).join("-");
/* Title Case: every word capitalised but the short joining words inside a label; a word's other letters stay (13F, US, EPS). */
function tc(s){
  const ws = full(s).trim().split(/\s+/).filter(Boolean);
  return ws.map((w, i) => (i && i < ws.length - 1 && LOWER.has(w.toLowerCase())) ? w.toLowerCase() : capWord(w)).join(" ");
}
const grp = (x, d = 0) => Number(x).toLocaleString("en-US", {minimumFractionDigits: d, maximumFractionDigits: d});
const ok = v => v != null && Number.isFinite(Number(v));
const num = (v, d = 0) => !ok(v) ? DASH : v < 0 ? `(${grp(-v, d)})` : grp(v, d);
const pc = (v, d = 1) => !ok(v) ? DASH : v < 0 ? `(${grp(-v * 100, d)}%)` : `${grp(v * 100, d)}%`;
const wt = w => !ok(w) ? DASH : pc(w, w > 0 && w < 0.001 ? 2 : 1);            // a position's share of a filed book
const bn = v => !ok(v) ? DASH : num(v / 1e9, 1);                               // USD billions: one scale a table
const usd = v => !ok(v) ? DASH : `$${grp(v, 2)}`;
const dt = s => { if (!s) return DASH; const [y, m, d] = String(s).slice(0, 10).split("-").map(Number); return `${d} ${MON[m - 1]} ${y}`; };
const dtm = s => { const m = String(s || "").match(/^(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)(?::\d\d)?\s*(UTC|Z)?$/); return m ? `${dt(m[1])}, ${m[2]} UTC` : (s ? String(s) : DASH); };
const tone = v => !ok(v) || v === 0 ? "" : v > 0 ? "pos" : "neg";               // a difference: good news green, bad news red
const ord = n => { const s = ["th", "st", "nd", "rd"], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); };
const cname = s => String(s || "").replace(/\s*\/[A-Z]{2,}\/?\s*$/, "").replace(/\b([A-Z])([A-Z&'.]+)\b/g, (m, a, b) => m.length <= 3 ? m : a + b.toLowerCase());

/* The engine's cell text ("−3.2% (45)", "+17% / n/a") in the house formats: {main, aux}; aux is the figure the engine
   gives in brackets (a place among sector peers, or a gap). */
const fixText = s => String(s ?? "").replace(/n\/a/g, DASH).replace(/\u2212(\$?\d[\d.,]*(?:%|x|B|M|T| pts| yrs)?)/g, "($1)")
  .replace(/(^|[\s(\/])-(\$?\d[\d.,]*(?:%|x|B|M|T| pts| yrs)?)/g, "$1($2)").replace(/\+(?=[$\d])/g, "")
  .replace(/(?<![\d.,])(\d{4,})(?=(?:\.\d+)?(?:%|x\b| pts))/g, m => grp(Number(m)));
function cellText(v){
  const s = String(v ?? "").trim();
  if (!s) return {main: DASH, aux: ""};
  const m = s.match(/^(.*\S)\s*\(([^()]*)\)$/);
  return m ? {main: fixText(m[1]), aux: fixText(m[2])} : {main: fixText(s), aux: ""};
}

/* ---------------------------------------------------------------- screens */
const liveKeys = D => D.order.filter(k => D.screens[k] && D.screens[k].live);
const offKeys = D => D.order.filter(k => D.screens[k] && !D.screens[k].live);
const passers = L => L.companies.filter(c => c.rank).sort((a, b) => a.rank - b.rank);
const failsOf = (L, c) => L.rules.filter((id, i) => c.f[i] !== "1");
const nearOf = L => L.companies.filter(c => !c.house && !c.rank && failsOf(L, c).length === 1).sort((a, b) => (b.q ?? -1) - (a.q ?? -1));
const ruleOf = (s, id) => s.rules.find(r => r.id === id) || {title: id, plain: "", group: ""};

/* ---------------------------------------------------------------- who holds a company (block `holders` of the feed) */
const hasHolders = D => !!(D.holders && D.holders.companies);
const holdersOf = (D, c) => hasHolders(D) ? (D.holders.companies[c] || []).slice().sort((a, b) => b[1] - a[1]) : [];
const BIG = 0.01;                                                                // "1% of the book or more"
/* The passers of one screen or of several, in three groups: held at 1% or more, held under 1% only, held by none. */
function heldModel(D, keys){
  const on = new Map();
  keys.forEach(k => passers(D.screens[k].live).forEach(c => { if (!on.has(c.c)) on.set(c.c, {co: c, lists: []}); on.get(c.c).lists.push([k, c.rank]); }));
  const all = [...on.values()].map(x => ({...x, holders: holdersOf(D, x.co.c)}));
  const byTop = (a, b) => (b.holders.length ? b.holders[0][1] : -1) - (a.holders.length ? a.holders[0][1] : -1) || (a.co.n < b.co.n ? -1 : 1);
  const inv = rows => { const s = new Set(); rows.forEach(x => x.holders.forEach(h => s.add(h[0]))); return s.size; };
  const big = all.filter(x => x.holders.some(h => h[1] >= BIG)).sort(byTop);
  const small = all.filter(x => x.holders.length && !x.holders.some(h => h[1] >= BIG)).sort(byTop);
  const none = all.filter(x => !x.holders.length).sort((a, b) => (a.lists[0][1] - b.lists[0][1]) || (a.co.n < b.co.n ? -1 : 1));
  return {n: all.length, investors: inv(all), groups: [
    {id: "big", label: "Held at 1% or More", rows: big, investors: inv(big)},
    {id: "small", label: "Held under 1% Only", rows: small, investors: inv(small)},
    {id: "none", label: "Held by None", rows: none, investors: 0}]};
}
function investorsModel(D){
  const H = D.holders, rows = H.investors.map((v, i) => ({i, name: v.investor, fund: String(v.fund || "").replace(/\s*\(whole firm\)\s*$/i, ""),
    scope: v.firm_wide ? "Whole Firm" : "Fund", read: !!v.period, period: v.period, filed: v.filed, positions: v.positions, in_panel: v.in_panel, value: v.value}))
    .sort((a, b) => (b.read - a.read) || ((b.value || 0) - (a.value || 0)));
  const read = rows.filter(r => r.read), sum = k => read.reduce((a, r) => a + (r[k] || 0), 0);
  return {rows, total: {n: rows.length, read: read.length, positions: sum("positions"), in_panel: sum("in_panel"), value: sum("value")}};
}

/* ---------------------------------------------------------------- overview */
function overviewModel(D){
  const keys = liveKeys(D), HH = hasHolders(D);
  const rows = keys.map(k => { const s = D.screens[k], L = s.live, F = D.filings && D.filings[k], hm = HH ? heldModel(D, [k]) : null;
    return {key: k, label: s.label, sub: s.sub, investor: F ? F.investor : null, rules: L.rules.length, pass: L.n_pass, eligible: L.n_eligible,
      held: hm ? hm.groups[0].rows.length + hm.groups[1].rows.length : null, big: hm ? hm.groups[0].rows.length : null,
      own: F && F.latest ? passers(L).filter(c => (F.held_today || {})[c.c] > 0).length : null,
      lists: ((s.record || {}).formations || []).length, first: L.first_formation}; }).sort((a, b) => b.pass - a.pass);
  const all = HH ? heldModel(D, keys) : null;
  const distinct = new Set(); keys.forEach(k => passers(D.screens[k].live).forEach(c => distinct.add(c.c)));
  return {rows, total: {pass: distinct.size, held: all ? all.groups[0].rows.length + all.groups[1].rows.length : null, big: all ? all.groups[0].rows.length : null},
    off: offKeys(D).map(k => ({key: k, label: D.screens[k].label, sub: D.screens[k].sub, why: (D.screens[k].pending || {}).text || ""})), held: all};
}

/* ---------------------------------------------------------------- one investor's 13F filings against his screen */
function markOf(s, r){
  if (!r.c) return {kind: "nopanel", text: "Not in the US Panel"};
  if (!r.inside) return {kind: "outside", text: "Outside the Stock Set"};
  if (r.pass) return {kind: "pass", text: "Passed"};
  return {kind: "fail", text: "Failed", rules: (r.fails || []).map(id => tc(ruleOf(s, id).title))};
}
function filingsModel(D, k){
  const s = D.screens[k], L = s.live, F = D.filings[k];
  if (!F.latest) return {investor: F.investor, none: true, limits: F.limits || []};
  const ps = passers(L), ht = F.held_today || {};
  const inF = ps.filter(c => ht[c.c] > 0).map(c => ({co: c, w: ht[c.c]})).sort((a, b) => b.w - a.w);
  const out = ps.filter(c => !(ht[c.c] > 0)).map(c => ({co: c, w: null}));
  const c = F.catch || {}, byQ = new Map();
  (c.quarters || []).forEach(q => byQ.set(q, []));
  (F.purchases || []).forEach(r => { if (!byQ.has(r.q)) byQ.set(r.q, []); byQ.get(r.q).push(r); });
  const quarters = [...byQ.entries()].sort((a, b) => a[0] < b[0] ? 1 : -1).map(([q, rs]) => ({q, filed: rs.length ? rs[0].filed : null,
    rows: rs.slice().sort((a, b) => (b.weight || 0) - (a.weight || 0)), n: rs.length, weight: rs.reduce((a, r) => a + (r.weight || 0), 0),
    inside: rs.filter(r => r.c && r.inside).length, passed: rs.filter(r => r.c && r.inside && r.pass).length}));
  const ch = F.changes, groups = !ch ? [] : [["new", "New"], ["added", "Added"], ["cut", "Cut"], ["sold", "Sold"]].map(([id, label]) =>
    ({id, label, rows: (ch[id] || []).slice().sort((a, b) => (b.weight || 0) - (a.weight || 0))}));
  return {investor: F.investor, latest: F.latest, book: F.book, passers: ps.length, inF, out, weight: inF.reduce((a, x) => a + x.w, 0),
    catch: c, quarters, buys: {n: quarters.reduce((a, q) => a + q.n, 0), inside: quarters.reduce((a, q) => a + q.inside, 0), passed: quarters.reduce((a, q) => a + q.passed, 0)},
    changes: ch ? {period: ch.period, against: ch.against, scan: ch.scan, groups, n: groups.reduce((a, g) => a + g.rows.length, 0)} : null,
    lists: F.lists || {}, limits: F.limits || [], partial: !!(F.coverage && F.coverage.partial), filer: (F.filers || []).find(f => f.status === "resolved") || null};
}
/* the whole latest book, by its mark on the screen at the filing's own quarter-end scan (block `holdings` of the feed):
   the feed gives the count and the sum of the weights; the page only groups the rows */
function holdingsModel(D, k){
  const s = D.screens[k], H = (D.filings[k] || {}).holdings;
  if (!H || !Array.isArray(H.rows)) return null;
  const G = {pass: {id: "pass", label: "Passed This Screen", rows: []}, fail: {id: "fail", label: "Failed This Screen", rows: []},
    outside: {id: "outside", label: "Outside the Stock Set", rows: []}, nopanel: {id: "nopanel", label: "Not in the US Panel", rows: []}};
  H.rows.forEach(r => G[markOf(s, r).kind].rows.push(r));
  const groups = Object.values(G).map(g => ({...g, rows: g.rows.slice().sort((a, b) => (b.weight || 0) - (a.weight || 0)), weight: g.rows.reduce((a, r) => a + (r.weight || 0), 0)}))
    .sort((a, b) => b.weight - a.weight || b.rows.length - a.rows.length);
  return {period: H.period, scan: H.scan, positions: H.positions, weight: H.weight_sum, groups};
}
/* how a share count changed: {text, x} (x = the multiple, for 10 times or more) */
const sharesText = (g, r) => g === "new" || g === "sold" || r.shares_change == null ? DASH : r.shares_change >= 10 ? `${Math.round(r.shares_change)} Times` : pc(r.shares_change - 1, 0);

/* ---------------------------------------------------------------- track record */
/* the replay's whole period: the quarters compounded (the page's own arithmetic; the feed gives the quarters only) */
function replayModel(s){
  const rp = s.live && s.live.replay && s.live.replay.quarters && s.live.replay.quarters.length ? s.live.replay : null;
  if (!rp) return null;
  const done = rp.quarters.filter(q => q.picks != null), cmp = k => done.length ? done.reduce((a, q) => a * (1 + (q[k] ?? 0)), 1) - 1 : null;
  const last = done[done.length - 1];
  return {quarters: rp.quarters, note: rp.note, total: {from: done.length ? done[0].from : null, to: last ? (last.through || last.to) : null, picks: cmp("picks"), univ: cmp("univ"), spy: cmp("spy")}};
}
const SER = [["s1", "This Screen"], ["s2", "US Market"], ["s3", "Similar Stocks"], ["s4", "Plain Quant Portfolio"]];
function growth(h, form){
  return [form, "mkt", "secm", "book"].map((k, i) => { const y = h.series[k].y, v = [100]; y.forEach(r => v.push(v[v.length - 1] * (1 + r)));
    return {k, cls: SER[i][0], name: i === 0 ? (form === "inv" ? `This Screen, ${h.N} Stocks` : "This Screen, All Passers") : SER[i][1], v, y, ann: h.series[k].ann, fall: h.series[k].fall, end: h.series[k].end}; });
}
const reading = (lo, hi) => lo > 0 ? {text: "Above Zero", cls: "pos"} : hi < 0 ? {text: "Below Zero", cls: "neg"} : {text: "Not Told from Zero", cls: ""};
const TILT = [null, "smaller companies", "cheap companies", "profitable companies", "cautious spenders", "recent winners"];
function checksModel(h, form){
  const sp = k => h.split[`${form}_${k}`], al = k => h.alpha[`${form}_${k}`];
  const iv = (check, period, against, a) => ({check, period, against, v: a[0], lo: a[0] - 2 * a[1], hi: a[0] + 2 * a[1]});
  const av = (period, a) => { const se = a.t ? Math.abs(a.a / a.t) : 0; return {check: "After Style Effects", period, against: "Style Portfolios", v: a.a, lo: a.a - 2 * se, hi: a.a + 2 * se}; };
  const y0 = h.years[0], y1 = h.years[h.years.length - 1];
  const gaps = [iv("Chosen Years", `${y0}\u20132020`, "Similar Stocks", sp("secm").before), iv("Chosen Years", `2021\u2013${y1}`, "Similar Stocks", sp("secm").inside),
    iv("Chosen Years", `${y0}\u20132020`, "US Market", sp("mkt").before), iv("Chosen Years", `2021\u2013${y1}`, "US Market", sp("mkt").inside),
    av(`${y0}\u2013${y1}`, al("all")), av(`${y0}\u20132020`, al("before")), av(`2021\u2013${y1}`, al("inside"))].map(r => ({...r, reading: reading(r.lo, r.hi)}));
  const lo = Math.min(0, ...gaps.map(r => r.lo)), hi = Math.max(0, ...gaps.map(r => r.hi)), p = (hi - lo) * .06;
  const roll = [["US Market", h.roll[`${form}_mkt`]], ["Similar Stocks", h.roll[`${form}_secm`]]].map(([against, r]) => ({against, ...r}));
  const rlo = Math.min(0, ...roll.map(r => r.worst)), rhi = Math.max(0, ...roll.map(r => r.best)), rp = (rhi - rlo) * .06;
  const b = al("all").b || [], tilts = b.map((v, i) => [v, TILT[i]]).filter(([v, t]) => t && v >= 0.25).sort((a, c) => c[0] - a[0]).map(([, t]) => t);
  return {gaps, span: [lo - p, hi + p], roll, rspan: [rlo - rp, rhi + rp], tilts, years_ahead: h.years_ahead[`${form}_mkt`]};
}

if (typeof module !== "undefined") module.exports = {DASH, tc, full, num, pc, wt, bn, usd, dt, dtm, tone, ord, cname, fixText, cellText, liveKeys, offKeys, passers, failsOf, nearOf, ruleOf,
  hasHolders, holdersOf, heldModel, investorsModel, overviewModel, markOf, filingsModel, holdingsModel, sharesText, replayModel, growth, reading, checksModel, BIG, SER};

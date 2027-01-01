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
const wt = w => !ok(w) ? DASH : pc(w, w < 0.001 ? 2 : 1);                     // a position's share of a filed book; two decimals under 0.1%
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
/* The short name of a screen, used wherever the page names one (tags, lists, lines): what the screen looks for, in
   one to three plain words, not the investor's name (the owner's word of 2026-12-31; the investor stays in the line
   beside the screen list and in the name's tooltip). A screen without a short name keeps its label. */
const SHORT = {kan: "Compounders", nyg: "Big Discounts", v_nyg: "Cash Cows", v_rob: "Small Value", v_zla: "Quality Tech", v_kan: "Quality Growth", v_hoh: "Moats", v_blo: "Deep Value",
  v_grb: "Good and Cheap", v_pil: "Cheap Financials", v_dav: "Growth On Sale"};
const sname = (D, k) => SHORT[k] || tc(String((D.screens[k] || {}).label || k));
const swho = (D, k) => String((D.screens[k] || {}).from || "");                  // whose rules a screen follows, for a tooltip
const passers = L => L.companies.filter(c => c.rank).sort((a, b) => a.rank - b.rank);
const failsOf = (L, c) => L.rules.filter((id, i) => c.f[i] !== "1");
const ruleOf = (s, id) => s.rules.find(r => r.id === id) || {title: id, plain: "", group: ""};

/* ---------------------------------------------------------------- picks: every company that misses at most two rules */
const MISS_MAX = 2;
const missLabel = (m, n) => m === 0 ? `Pass All ${n} Rules` : m === 1 ? "Miss One Rule" : m === 2 ? "Miss Two Rules" : m === 3 ? "Miss Three or More Rules" : "Outside the Screen";
/* The table's groups, by the number of rules a company misses: none, one, two. A search (opt.q: the start of a ticker
   or a part of a name) looks through every company, so two more groups can appear: three or more missed, and outside
   the screen (an excluded industry). Passers stand in list order; the others by the list's own score, highest first;
   opt.order names another figure to rank every group by, highest first; opt.order "funds" (with opt.funds = the
   funds model) ranks each group by who holds its companies (byFunds), starting from that standing order. */
function picksModel(L, opt){
  const q = String((opt && opt.q) || "").trim().toLowerCase(), order = (opt && opt.order) || "rank", nr = L.rules.length;
  const hit = c => !q || String(c.t || "").toLowerCase().startsWith(q) || String(c.n || "").toLowerCase().includes(q);
  const G = [0, 1, 2, 3, 4].map(m => ({m, id: "m" + m, label: missLabel(m, nr), rows: []}));
  L.companies.forEach(c => { const m = c.house ? 4 : Math.min(failsOf(L, c).length, 3); if ((m > MISS_MAX && !q) || !hit(c)) return; G[m].rows.push(c); });
  const name = (a, b) => (a.n < b.n ? -1 : a.n > b.n ? 1 : 0), byScore = (a, b) => (b.q ?? -1) - (a.q ?? -1) || name(a, b);
  const base = order === "rank" || order === "funds";
  G.forEach(g => { g.rows.sort(!base ? (a, b) => (b[order] ?? -1e18) - (a[order] ?? -1e18) || name(a, b) : g.m === 0 ? (a, b) => a.rank - b.rank : byScore);
    if (order === "funds" && opt.funds) g.rows = byFunds(g.rows, opt.funds); });
  const groups = G.filter(g => g.m <= MISS_MAX || g.rows.length);
  return {groups, n: groups.reduce((a, g) => a + g.rows.length, 0), all: groups.flatMap(g => g.rows)};
}

/* ---------------------------------------------------------------- the top funds that hold the picks (block `holders` of the feed) */
const hasHolders = D => !!(D.holders && D.holders.companies);
const HC = 0.02;                                                                 // high conviction: a fund holds the stock at 2% of its filed book or more
const qlabel = d => /^\d{4}-\d{2}/.test(String(d || "")) ? `Q${Math.ceil(Number(String(d).slice(5, 7)) / 3)}/${String(d).slice(2, 4)}` : "";   // "2026-09-30" -> "Q3/26"
const fundName = v => String(v.fund || v.investor || "").replace(/\s*\(whole firm\)\s*$/i, "");
/* The matrix: one column a fund that holds at least one company of `rows`, in order of the funds' own performance, the
   best first (`perf.rank` of each investor, set at build time from the private ranking; the feed's own order where
   no ranking is given). An investor the ranking leaves out (`out` = the reason: a quantitative fund, private equity,
   a systematic macro fund) has no column and is not counted. w[c] = the fund's weight in company c (any company of
   the block, so a company found by a search shows its holders too); a[c] = the part of its book the fund added to
   that company in the latest quarter, where the feed gives it (fifth figure of a holding; `adds` says whether any
   is given). No sum over companies is offered: shares of different books do not add up to anything the owner reads. */
function fundsModel(D, rows){
  if (!hasHolders(D)) return null;
  const H = D.holders, P = H.perf || null;
  const F = H.investors.map((v, i) => ({i, investor: v.investor, fund: fundName(v), firm: !!v.firm_wide, period: v.period || null, out: v.out || null, n: 0, w: {}, a: {},
    rank: v.perf && ok(v.perf.rank) ? v.perf.rank : null, ret: v.perf && ok(v.perf.r4) ? v.perf.r4 : null}));
  let adds = false;
  Object.keys(H.companies).forEach(c => H.companies[c].forEach(h => { const f = F[h[0]]; if (!f || f.out || !ok(h[1])) return; f.w[c] = (f.w[c] || 0) + h[1];
    if (ok(h[4])){ f.a[c] = (f.a[c] || 0) + h[4]; adds = true; } }));
  rows.forEach(c => F.forEach(f => { if (f.w[c.c] != null) f.n++; }));
  const In = F.filter(f => !f.out), ranked = In.length > 0 && In.every(f => f.rank != null);
  const cols = In.filter(f => f.n).sort((a, b) => ranked ? a.rank - b.rank || a.i - b.i : a.i - b.i);
  return {cols, ranked, adds, perf: P, quarter: H.quarter || null, qlabel: qlabel(H.quarter), read: In.filter(f => f.period).length, funds: In.length,
    held: rs => rs.filter(c => cols.some(f => f.w[c.c] != null)).length};
}
/* a matrix cell: the fund's share of its book in the company and, in brackets, what it added in the latest quarter */
const heldText = (f, c, ql) => { const w = f.w[c]; if (w == null) return DASH; const a = f.a[c]; return wt(w) + (ok(a) && a > 0 ? ` (+${wt(a)}${ql ? " " + ql : ""})` : ""); };
/* Rows ranked by who holds them, so the matrix is crowded at the top: the companies of the first fund come first, its
   largest position on top; then those of the second fund that the first does not hold; and so on. A company none of
   the funds holds keeps its place after them. Equal keys keep the order the rows came in. */
function byFunds(rows, FM){
  const n = FM.cols.length, key = c => { for (let j = 0; j < n; j++){ const w = FM.cols[j].w[c.c]; if (w != null) return [j, w]; } return [n, 0]; };
  return rows.map((c, i) => ({c, i, k: key(c)})).sort((a, b) => a.k[0] - b.k[0] || b.k[1] - a.k[1] || a.i - b.i).map(x => x.c);
}

/* ---------------------------------------------------------------- summary: the stocks of every screen, by who holds them with conviction */
/* how a company stands in one screen: its list rank when it passes every rule, else the rules it misses */
function screenResult(D, k, cik){
  const s = D.screens[k], L = s.live, ix = L._ix || (L._ix = L.companies.reduce((o, c) => { o[c.c] = c; return o; }, {})), c = ix[cik];
  const name = sname(D, k);
  if (!c) return {key: k, name, state: "none"};
  if (c.rank) return {key: k, name, state: "pass", rank: c.rank};
  if (c.house) return {key: k, name, state: "out", why: c.ex || "industry"};
  const fl = failsOf(L, c);
  return {key: k, name, state: "miss", miss: fl.length, rules: fl.map(id => ruleOf(s, id).title)};
}
/* One row a company that passes every rule of at least one running screen. hc = the top funds that hold it at 2% of
   their book or more; held = the top funds that hold it at all; add = those that added to it or opened it in the
   latest quarter (0 while the feed gives no additions); max = the largest share any of them holds. Ranked by hc,
   then add, then max, then held, then the number of screens passed, then the name. `only` = one screen's key: the
   rows are then that screen's companies alone (total = the count over every screen; the fund columns stay those of
   every screen, so they do not move when a screen is chosen). */
function summaryModel(D, only){
  const keys = liveKeys(D), by = {};
  keys.forEach(k => passers(D.screens[k].live).forEach(c => { const o = by[c.c] || (by[c.c] = {c: c.c, n: c.n, t: c.t, sec: c.sec, mc: c.mc, screens: []}); o.screens.push({key: k, rank: c.rank}); }));
  const rows = Object.values(by), FM = fundsModel(D, rows);
  rows.forEach(r => { r.hc = 0; r.held = 0; r.add = 0; r.max = 0;
    if (FM) FM.cols.forEach(f => { const w = f.w[r.c]; if (w == null) return; r.held++; if (w >= HC) r.hc++; if (w > r.max) r.max = w; if (ok(f.a[r.c]) && f.a[r.c] > 0) r.add++; }); });
  rows.sort((a, b) => b.hc - a.hc || b.add - a.add || b.max - a.max || b.held - a.held || b.screens.length - a.screens.length || (a.n < b.n ? -1 : a.n > b.n ? 1 : 0));
  const pick = only && keys.includes(only) ? only : null, shown = pick ? rows.filter(r => r.screens.some(x => x.key === pick)) : rows;
  return {rows: shown, FM, n: shown.length, total: rows.length, only: pick, hc: shown.filter(r => r.hc > 0).length, screens: keys.length,
    tags: keys.map(k => ({key: k, name: sname(D, k), n: rows.filter(r => r.screens.some(x => x.key === k)).length}))};
}

/* ---------------------------------------------------------------- track record: each screen's replay, year by year */
/* the replay's quarters of one screen (the feed gives the quarters only) */
function replayModel(s){
  const rp = s.live && s.live.replay && s.live.replay.quarters && s.live.replay.quarters.length ? s.live.replay : null;
  return rp ? {quarters: rp.quarters, note: rp.note} : null;
}
/* A calendar year = the quarters whose holding period ends in it, compounded (the page's own arithmetic). The last
   `n` calendar years up to the latest one the replay reaches. A year no screen has a quarter in is empty (any: false);
   a year that is not over carries the day it runs to. A cell: v = the return, q = quarters in it; held = a quarter of
   it is held back by the feed (no figure then); short = fewer quarters than the column has. Rows: the latest
   complete year first decides the order, biggest first. */
function yearsModel(D, n){
  const keys = liveKeys(D), per = {}; let last = null, first = null, note = "";
  keys.forEach(k => { const R = replayModel(D.screens[k]), P = per[k] = {}; if (!R) return; note = note || R.note || "";
    R.quarters.forEach(q => { const end = q.to || q.through; if (!first || q.from < first) first = q.from; if (!end) return;
      const y = Number(String(end).slice(0, 4)), o = P[y] || (P[y] = {v: 1, q: 0, held: false, miss: false, through: null, open: false, live: false});
      if (q.picks == null){ if (q.held) o.held = true; else o.miss = true; return; }
      o.v *= 1 + q.picks; o.q++; if (!q.complete) o.open = true; if (q.live) o.live = true; if (!o.through || end > o.through) o.through = end; if (!last || end > last) last = end; }); });
  if (!last) return {years: [], rows: [], first, last, note};
  const y1 = Number(last.slice(0, 4)), years = Array.from({length: n}, (_, i) => y1 - n + 1 + i).map(y => { const cs = keys.map(k => per[k][y]).filter(Boolean);
    const q = cs.reduce((a, c) => Math.max(a, c.q), 0), through = cs.reduce((a, c) => (c.through && (!a || c.through > a) ? c.through : a), null);
    return {y, any: cs.some(c => c.q > 0 || c.held), q, through, full: q >= 4 && !cs.some(c => c.open) && through === `${y}-12-31`}; });
  const rows = keys.map(k => ({key: k, label: D.screens[k].label, name: sname(D, k), cells: years.map(Y => { const c = per[k][Y.y];
    return !c || (!c.q && !c.held) ? {v: null, q: 0, held: false, short: false} : {v: c.held || c.miss ? null : c.v - 1, q: c.q, held: c.held, short: !c.held && c.q < Y.q}; })}));
  let si = -1; years.forEach((Y, i) => { if (Y.full) si = i; }); if (si < 0) years.forEach((Y, i) => { if (Y.any) si = i; });
  if (si >= 0) rows.sort((a, b) => (b.cells[si].v ?? -1e18) - (a.cells[si].v ?? -1e18));
  return {years, rows, first, last, note, ranked: si >= 0 ? years[si].y : null};
}

if (typeof module !== "undefined") module.exports = {DASH, tc, full, num, pc, wt, bn, usd, dt, dtm, tone, ord, cname, fixText, cellText, liveKeys, SHORT, sname, swho, passers, failsOf, ruleOf,
  MISS_MAX, missLabel, picksModel, hasHolders, HC, qlabel, fundName, fundsModel, heldText, byFunds, screenResult, summaryModel, replayModel, yearsModel};

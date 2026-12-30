/* Checks of the private artifact's page code, after the owner's dashboard house rules (section 8, "Build and verify"):
     node screens/artifact/check.js            the source files on an invented payload (no real company; runs anywhere)
     node screens/artifact/check.js OUT_DIR    a build (screens/artifact/build.py) with its real payload; prints counts only
   1. the formats of the engine (missing is a dash, negatives in parentheses, Title Case, one scale);
   2. the engine against the feed's own lines (passers, purchases counted, holders against the filings block);
   3. every tab of every screen on a stand-in for the browser, each chevron opened, one check per house rule. */
"use strict";
const fs = require("fs"), vm = require("vm"), path = require("path");
const E = require("./engine.js");
const dir = process.argv[2] || null;
let bad = 0, n = 0;
const t = (name, cond, extra) => { n++; if (!cond){ bad++; console.log("FAIL", name, extra === undefined ? "" : JSON.stringify(extra)); } };
const eq = (name, a, b) => t(name, a === b, [a, b]);

/* ------------------------------------------------------------ 1. formats */
eq("pc negative in parentheses", E.pc(-0.516), "(51.6%)");
eq("pc plain", E.pc(0.5, 0), "50%");
eq("pc missing is a dash", E.pc(null), E.DASH);
eq("pc NaN is a dash", E.pc(NaN), E.DASH);
eq("num thousands", E.num(1234567), "1,234,567");
eq("num negative", E.num(-51.6, 1), "(51.6)");
eq("num missing", E.num(undefined), E.DASH);
eq("bn one scale", E.bn(2527376800), "2.5");
eq("bn thousands", E.bn(4.0123e12), "4,012.3");
eq("wt small", E.wt(0.0004), "0.04%");
eq("wt usual", E.wt(0.15), "15.0%");
eq("dt", E.dt("2026-09-30"), "30 Sep 2026");
eq("dt missing", E.dt(null), E.DASH);
eq("dtm", E.dtm("2026-12-30 04:22 UTC"), "30 Dec 2026, 04:22 UTC");
eq("usd", E.usd(74.92), "$74.92");
eq("tc joining words", E.tc("held by top investors"), "Held by Top Investors");
eq("tc first and last", E.tc("at a fair price"), "At a Fair Price");
eq("tc keeps capitals", E.tc("In the investor's own 13F"), "In the Investor's Own 13F");
eq("tc hyphen", E.tc("back-test of the 3-year record"), "Back-Test of the 3-Year Record");
eq("tc words in full", E.tc("Op. margin"), "Operating Margin");
eq("tc last word", E.tc("held by"), "Held By");
eq("tc out", E.tc("Industries he stays out of"), "Industries He Stays Out Of");
eq("full unit", E.full("sales / EPS, 5 yrs"), "sales / EPS, 5 years");
eq("cell n/a", E.cellText("n/a").main, E.DASH);
eq("cell minus", E.cellText("\u22123.2 pts").main, "(3.2 pts)");
eq("cell plus dropped", E.cellText("+17% / +26%").main, "17% / 26%");
eq("cell pair with a gap", JSON.stringify(E.cellText("10.1% (\u22125.0)")), JSON.stringify({main: "10.1%", aux: "(5.0)"}));
eq("cell with a place", JSON.stringify(E.cellText("\u221212.5% (45)")), JSON.stringify({main: "(12.5%)", aux: "45"}));
eq("cell mixed", E.cellText("+99% / n/a").main, `99% / ${E.DASH}`);
eq("cell money", E.cellText("$9.9B (72)").main, "$9.9B");
eq("cell thousands", E.cellText("\u22121716.2% (9)").main, "(1,716.2%)");
eq("cell year kept", E.cellText("since 2021").main, "since 2021");
eq("cell words", E.cellText("Outside semiconductors and technology hardware").main, "Outside semiconductors and technology hardware");
eq("cell empty", E.cellText("").main, E.DASH);
eq("tone", [E.tone(0.1), E.tone(-0.1), E.tone(0), E.tone(null)].join("|"), "pos|neg||");
eq("reading", [E.reading(0.01, 0.05).text, E.reading(-0.05, -0.01).text, E.reading(-0.01, 0.02).text].join("|"), "Above Zero|Below Zero|Not Told from Zero");
eq("shares", [E.sharesText("new", {}), E.sharesText("added", {shares_change: 1.25}), E.sharesText("cut", {shares_change: 0.7}), E.sharesText("added", {shares_change: 12.2})].join("|"), `${E.DASH}|25%|(30%)|12 Times`);

/* ------------------------------------------------------------ an invented payload (no real company or investor) */
function synth(){
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const mk = (key, nr, npass, total) => {
    const rules = Array.from({length: nr}, (_, i) => ({id: `r${i}`, group: i < 2 ? "Business" : "Price", title: i % 2 ? "cash yield against price" : "a long record", plain: "An invented rule.", number: "above the median", source: i % 2 ? "his words" : "our reading", why: "An invented reason."}));
    const companies = Array.from({length: total}, (_, i) => { const pass = i < npass, f = pass ? "1".repeat(nr) : i < npass + 5 ? "1".repeat(nr - 1) + "0" : "0".repeat(nr);
      return {c: String(7000 + i), t: "Q" + String(i).padStart(3, "0"), n: `INVENTED ${String(i).padStart(3, "0")} CORP`, sec: "Machinery", mc: 5e8 + rnd() * 3e11, px: 6 + rnd() * 300, fy: "2026-03-31", q: i % 11 === 0 ? null : rnd(),
        rank: pass ? i + 1 : null, house: !pass && i % 40 === 0, ex: "Insurance", f, v: rules.map((r, j) => ["18 yrs", "\u22123.2% (45)", "n/a", "+17% / +26%", "$9.9B (72)"][(i + j) % 5]), d: rules.map(() => "An invented sentence with \u22121.0 pts in it."), notes: i % 9 ? [] : ["no debt found"]}; });
    return {label: key === "aa" ? "Steady compounders" : "Invented two", sub: key === "aa" ? "at a fair price" : "says and does", from: "From an invented investor's stated rules (Invented Capital)", one_line: "An invented line.", universe: "An invented stock set.", form: "Held a quarter.", ranking: "By match.",
      rules, blind: ["Pricing power above inflation"], blind_note: "Some rules cannot be computed.", labels: ["An invented label"], frozen: "2026-12-08",
      live: {scan: "2026-11-30", price_day: "2026-12-28", y10: 0.0504, y10_day: "2026-12-28", n_eligible: total - 3, n_pass: npass, rule_pass: Object.fromEntries(rules.map((r, i) => [r.id, npass + 5 + i])), rules: rules.map(r => r.id), first_formation: "2026-12-31",
        top_n: 3, top_note: "Top", score: {h: "Match", s: "to his criteria", order: "match", tip: "tip"}, orders: [["gap", "cash-yield gap"]], cols: rules.map((r, i) => ({id: r.id, h: i % 2 ? "Cash yield" : "Op. margin", s: i % 2 ? "vs price" : "5 yrs", grp: r.group})), companies,
        replay: {note: "before trading costs", quarters: [{from: "2026-06-30", to: "2026-09-30", through: "2026-09-30", complete: true, live: false, n: 9, picks: 0.031, univ: -0.022, spy: 0.04}, {from: "2026-09-30", to: null, through: "2026-11-30", complete: false, live: false, n: 9, picks: -0.012, univ: 0.01, spy: 0.02},
          {from: "2026-12-31", to: null, through: null, complete: false, live: true, n: 9, picks: null, univ: null, spy: null, held: true}]}},
      record: {changes: {since: "2026-11-30", new: ["Q001"], dropped: []}, formations: []}};
  };
  const yrs = Array.from({length: 16}, (_, i) => 2010 + i), ser = () => ({ann: 0.12, fall: -0.25, end: 600.4, y: yrs.map((_, i) => (i % 5 === 3 ? -0.08 : 0.14))});
  const pairs = {}; ["broad", "inv"].forEach(f => ["mkt", "secm", "book"].forEach(k => { pairs[`${f}_${k}`] = 1; }));
  const hist = {N: 10, years: yrs, frozen: "2026-12-08", series: {broad: ser(), inv: ser(), mkt: ser(), secm: ser(), book: ser()},
    split: Object.fromEntries(Object.keys(pairs).map(k => [k, {before: [-0.004, 0.012, 132], inside: [0.08, 0.02, 60]}])),
    alpha: Object.fromEntries(["broad", "inv"].flatMap(f => ["all", "before", "inside"].map(k => [`${f}_${k}`, {a: k === "inside" ? -0.04 : 0.01, t: k === "inside" ? -3 : 0.8, b: [1, 0.4, 0.1, 0.3, 0, 0]}]))),
    roll: Object.fromEntries(Object.keys(pairs).map(k => [k, {ahead: 0.56, best: 0.08, last: 0.03, last_place: 37, median: 0.002, n: 133, worst: -0.027}])), years_ahead: Object.fromEntries(Object.keys(pairs).map(k => [k, [10, 16]]))};
  const D = {version: "screens-test", updated: "2026-12-30 04:22 UTC", order: ["aa", "bb", "cc"], about: {status: "Paper screens. Unproven.", status_long: "An invented status.", funnel: [{n: 10, label: "investors read", note: "every transcript"}, {n: 2, label: "screens that picked the investor's own purchases", note: "seven did not"}],
      checks: [{t: "Written with hindsight", d: "An invented check."}], funnel_title: "Two screens out of ten investors", funnel_verdict: "No result clears the bar."}, feed: {version: "feed-test"},
    screens: {aa: mk("aa", 4, 9, 80), bb: mk("bb", 3, 60, 120), cc: {label: "Invented three", sub: "says and does", from: "x", rules: [], pending: {title: "Off", text: "Live picks are not switched on."}}}};
  D.screens.aa.history = hist;
  const pr = (q, i, o) => ({c: String(7000 + i), t: "Q" + i, n: `INVENTED ${i} CORP`, sector: "Machinery", weight: 0.02 + i / 1000, shares_change: i % 2 ? 1.3 : 0.6, inside: true, pass: i % 3 === 0 ? 1 : 0, fails: i % 3 === 0 ? [] : ["r1"], q, filed: "2026-11-16", scan: "2026-06-30", ...o});
  const purchases = [pr("2026-09-30", 1), pr("2026-09-30", 3), pr("2026-06-30", 4, {inside: false}), pr("2026-06-30", 5, {c: null})];
  D.filings = {aa: {investor: "Invented Investor One", filers: [{name: "Invented Capital", sec_name: "Invented Capital, LP", status: "resolved"}], latest: {period: "2026-09-30", filed: "2026-11-16"}, book: {positions: 45, value: 2527376800, matched_share: 0.8, panel_share: 0.79},
      held_today: {"7000": 0.15, "7002": 0.004, "7030": 0.2}, purchases, catch: {quarters: ["2026-03-31", "2026-06-30", "2026-09-30"], purchases: 4, inside: 2, passed: 1, outside: 1, min: 20, rate: null, chance: null},
      changes: {period: "2026-09-30", against: "2026-06-30", scan: "2026-06-30", new: [pr("2026-09-30", 1)], added: [pr("2026-09-30", 2), pr("2026-09-30", 6, {shares_change: 14}), pr("2026-09-30", 7, {shares_change: 2.0, split: true})], cut: Array.from({length: 30}, (_, i) => pr("2026-09-30", 10 + i)), sold: []},
      holdings: {period: "2026-09-30", scan: "2026-09-30", positions: 45, weight_sum: 0.774, rows: Array.from({length: 45}, (_, i) => ({c: i === 44 ? null : String(7000 + i), t: "Q" + i, n: `INVENTED ${i} CORP`, sector: "Machinery",
        weight: i === 0 ? 0.15 : i === 2 ? 0.004 : i === 30 ? 0.2 : 0.01, shares: 1234567 + i, inside: i < 43, pass: i < 43 ? (i % 4 === 0 ? 1 : 0) : null, fails: i < 43 ? (i % 4 === 0 ? [] : ["r1"]) : null}))},
      coverage: {partial: false}, lists: {S: [{from: "2026-06-30", to: "2026-09-30", n: 9, ret: 0.03}, {from: "2026-12-31", to: null, through: null, n: 9, ret: null, held: true}], B: [{filing: "2026-06-30", filed: "2026-08-14", from: "2026-08-14", through: "2026-11-16", n: 2, ret: -0.04, live: false}, {filing: "2026-12-31", filed: "2027-02-12", from: "2027-02-12", through: null, n: 1, ret: null, live: true, held: true}], O: [{from: "2026-06-30", n: 1, ret: 0.01, live: false}]}, limits: ["An invented limit."]}};
  D.holders = {version: "holders-test", quarter: "2026-09-30", limits: ["An invented limit."], investors: [{investor: "Invented Investor One", fund: "Invented Capital", firm_wide: false, period: "2026-09-30", filed: "2026-11-16", positions: 10, in_panel: 8, value: 2527376800},
      {investor: "Invented Investor Two", fund: "Invented Associates (whole firm)", firm_wide: true, period: "2026-09-30", filed: "2026-11-14", positions: 300, in_panel: 250, value: 9e10}, {investor: "Invented Investor Three", fund: "Invented Asset Management", firm_wide: false, period: null}],
    companies: {"7000": [[0, 0.15, 1e8, 1e5], [1, 0.0004, 1e6, 1e3]], "7001": [[1, 0.015, 1e7, 1e4]], "7002": [[0, 0.004, 1e6, 1e3]], "7030": [[0, 0.2, 1e8, 1e5]], "7050": [[1, 0.03, 1e8, 1e5]]}};
  D.notice = {filings: "An invented notice.", holders: "An invented notice."};
  return D;
}

/* ------------------------------------------------------------ 2. the engine against the feed's own lines */
const D = dir ? JSON.parse(fs.readFileSync(path.join(dir, "payload.json"), "utf8")) : synth();
const live = E.liveKeys(D), O = E.overviewModel(D), report = [];
const union = new Set();
live.forEach(k => { const s = D.screens[k], L = s.live, ps = E.passers(L);
  eq(`${k}: passers ranked = the feed's n_pass`, ps.length, L.n_pass);
  t(`${k}: ranks run 1..n`, ps.every((c, i) => c.rank === i + 1));
  ps.forEach(c => union.add(c.c));
  const row = O.rows.find(r => r.key === k), F = D.filings && D.filings[k];
  if (E.hasHolders(D)){
    const hm = E.heldModel(D, [k]), any = ps.filter(c => (D.holders.companies[c.c] || []).length).length, big = ps.filter(c => (D.holders.companies[c.c] || []).some(h => h[1] >= 0.01)).length;
    eq(`${k}: three groups add up to the passers`, hm.groups.reduce((a, g) => a + g.rows.length, 0), ps.length);
    eq(`${k}: held by at least one`, row.held, any); eq(`${k}: held at 1% or more`, row.big, big);
    t(`${k}: groups ranked biggest first`, hm.groups.slice(0, 2).every(g => g.rows.every((x, i) => !i || g.rows[i - 1].holders[0][1] >= x.holders[0][1])));
    if (F && F.latest){                                      // the investor's own weights: holders block against the filings block
      const i = D.holders.investors.findIndex(v => v.investor === F.investor && v.period === F.latest.period); let pairs = 0, off = 0;
      if (i >= 0 && !D.holders.investors[i].firm_wide) ps.forEach(c => { const h = (D.holders.companies[c.c] || []).find(x => x[0] === i), w = (F.held_today || {})[c.c] || 0;
        if (h || w > 0){ pairs++; if (!h || Math.abs(h[1] - w) > 1e-4) off++; } });
      eq(`${k}: own weights agree in the two blocks`, off, 0); report.push(`${k}: own weights compared ${pairs}`);
    }
  }
  if (F && F.latest){ const M = E.filingsModel(D, k), c = F.catch || {};
    eq(`${k}: purchases = the feed's count`, M.buys.n, c.purchases); eq(`${k}: inside = the feed's count`, M.buys.inside, c.inside); eq(`${k}: passed = the feed's count`, M.buys.passed, c.passed);
    eq(`${k}: in the filing + not = passers`, M.inF.length + M.out.length, ps.length); eq(`${k}: own 13F column`, row.own, M.inF.length);
    t(`${k}: quarters latest first`, M.quarters.every((q, i) => !i || M.quarters[i - 1].q > q.q));
    const HM = E.holdingsModel(D, k);
    if (HM){ eq(`${k}: holdings groups add up to the feed's count`, HM.groups.reduce((a, g) => a + g.rows.length, 0), HM.positions); eq(`${k}: holdings = positions of the book`, HM.positions, F.book.positions);
      t(`${k}: holdings weights add up to the feed's sum`, Math.abs(HM.groups.reduce((a, g) => a + g.weight, 0) - HM.weight) < 2e-3, [HM.groups.reduce((a, g) => a + g.weight, 0), HM.weight]);
      t(`${k}: each group biggest first`, HM.groups.every(g => g.rows.every((r, i) => !i || g.rows[i - 1].weight >= r.weight)));
      let off = 0; M.inF.forEach(x => { const r = F.holdings.rows.find(r => r.c === x.co.c); if (!r || Math.abs(r.weight - x.w) > 1e-4) off++; }); eq(`${k}: passers' weights agree with the holdings rows`, off, 0); }
    if (M.changes) eq(`${k}: changes add up`, M.changes.n, ["new", "added", "cut", "sold"].reduce((a, g) => a + (F.changes[g] || []).length, 0));
  }
  const R = E.replayModel(s);
  if (R){ let a = 1; R.quarters.forEach(q => { if (q.picks != null) a *= 1 + q.picks; }); t(`${k}: whole period = quarters compounded`, R.total.picks == null || Math.abs(R.total.picks - (a - 1)) < 1e-12); }
  report.push(`${k}: pass ${row.pass}, held ${row.held}, at 1%+ ${row.big}, own 13F ${row.own}`);
});
eq("overview: distinct passers", O.total.pass, union.size);
t("overview: screens ranked biggest first", O.rows.every((r, i) => !i || O.rows[i - 1].pass >= r.pass));
if (E.hasHolders(D)){ const I = E.investorsModel(D); eq("investors read", I.total.read, D.holders.investors.filter(v => v.period).length);
  eq("investors: positions add up", I.total.positions, D.holders.investors.reduce((a, v) => a + (v.period ? v.positions : 0), 0)); report.push(`all screens: pass ${O.total.pass}, held ${O.total.held}, at 1%+ ${O.total.big}; investors read ${I.total.read} of ${I.total.n}`); }

/* ------------------------------------------------------------ 3. every tab on a stand-in for the browser */
const els = {};
function el(name){
  if (els[name]) return els[name];
  const store = {innerHTML: "", textContent: "", hidden: false, value: "", title: "", style: {}, dataset: {}};
  return (els[name] = new Proxy(store, {get(o, k){ if (k in o) return o[k];
    if (k === "querySelectorAll") return () => []; if (k === "querySelector") return () => el(name + ">x");
    if (k === "clientWidth" || k === "offsetWidth" || k === "offsetHeight") return 1000; return () => undefined; }, set(o, k, v){ o[k] = v; return true; }}));
}
const ctx = {console, setTimeout, clearTimeout, getComputedStyle(){ return {paddingLeft: "24px", paddingRight: "24px"}; }, innerWidth: 1280, innerHeight: 800, scrollY: 0, scrollTo(){}, location: {hash: ""},
  document: {querySelector: s => el(s), querySelectorAll: () => []}, addEventListener(){},
  fetch: async () => ({ok: true, json: async () => JSON.parse(JSON.stringify(D))})};
ctx.window = ctx; ctx.globalThis = ctx; vm.createContext(ctx);
const src = dir ? fs.readFileSync(path.join(dir, "app.js"), "utf8") : fs.readFileSync(path.join(__dirname, "engine.js"), "utf8") + "\n" + fs.readFileSync(path.join(__dirname, "app.js"), "utf8");
vm.runInContext(src, ctx, {filename: "app.js"});
const run = code => vm.runInContext(code, ctx);
const LOWER = new Set("a an and as at by for from in of on or per the to with after before during since until through against than into over under".split(" "));
const strip = h => h.replace(/<span class="u[^"]*">.*?<\/span>/gs, "").replace(/<span class="(mark|flag|sro)"[^>]*>.*?<\/span>/gs, "").replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&#39;/g, "'").replace(/&[a-z]+;/g, " ").trim();
function titleCase(label){
  const ws = label.split(/\s+/).filter(Boolean);
  return ws.every((w, i) => { const a = w.replace(/^[("'\u201c$]+/, ""); if (!a || !/[a-z]/i.test(a[0])) return true;
    if (a[0] === a[0].toUpperCase()) return true; return i > 0 && i < ws.length - 1 && LOWER.has(a.toLowerCase().replace(/[^a-z]/g, "")); });
}
function house(where, h){
  t(`${where}: rendered`, h && h.length > 200, h && h.length);
  ["undefined", "NaN", "[object Object]", "null", "n/a", "N/A", "Not yet", "not yet", ">None<"].forEach(x => t(`${where}: no "${x}"`, !h.includes(x)));
  t(`${where}: no paragraph, list or heading under a table`, !/<(p|ul|ol|li|h1|h2|h3|h4)[\s>]/.test(h));
  const cells = h.replace(/<td class="[^"]*wrap[^"]*"[^>]*>.*?<\/td>/gs, "");
  t(`${where}: negatives in parentheses`, !/[\u2212][\d$]/.test(cells) && !/>-[\d$]/.test(cells), (cells.match(/.{12}[\u2212][\d$].{6}/) || [])[0]);
  t(`${where}: no plus sign on a figure`, !/>\+[\d$]/.test(cells));
  const tables = h.split(/<div class="tw[^"]*">/).slice(1).filter(x => x.startsWith("<table"));
  tables.forEach((x, i) => { const name = (x.match(/<span class="ttl">(.*?)<\/span>/) || [])[1] || `table ${i}`;
    t(`${where} / ${name}: its own top strip`, /^<table class="ht[^"]*"><thead><tr class="strip">/.test(x));
    const ref = /^<table class="ht[^"]* ref"/.test(x) && !/Notes/.test(name), plain = /^<table class="ht[^"]* (list|years)"/.test(x);
    if (!ref && !plain) t(`${where} / ${name}: opens with the total`, /<tbody><tr class="total">/.test(x), x.slice(x.indexOf("<tbody>"), x.indexOf("<tbody>") + 60)); });
  t(`${where}: every input has the one look`, (h.match(/<(select|input)\b[^>]*>/g) || []).every(x => /class="inp"/.test(x)));
  t(`${where}: a unit is in brackets`, (h.match(/<span class="u[^"]*">(.*?)<\/span>/gs) || []).every(x => /">\(.*\)<\/span>$/s.test(x)));
  (h.match(/<button class="sbtn"[^>]*>(.*?)<\/button>/g) || []).forEach(x => t(`${where}: a button says what it will do`, /^(Show|Hide) /.test(strip(x)), strip(x)));
  const labels = [...(h.match(/<th\b[^>]*>.*?<\/th>/gs) || []).filter(x => !/class="sbtn"|<select/.test(x)), ...(h.match(/<span class="ttl">.*?<\/span>/g) || []), ...(h.match(/<button class="sbtn"[^>]*>.*?<\/button>/g) || []),
    ...(h.match(/<option[^>]*>.*?<\/option>/g) || []), ...(h.match(/<label class="ctl"><span>.*?<\/span>/g) || []), ...(h.match(/<tr class="(total|grp)">\s*<td class="lab[^"]*">.*?<\/td>/gs) || []), ...(h.match(/<td class="lab l0">.*?<\/td>/gs) || [])].map(strip).filter(Boolean);
  labels.forEach(x => t(`${where}: Title Case`, titleCase(x), x));
}
const html = () => el("#app").innerHTML;
function openAll(){ for (let i = 0; i < 4; i++){ const ids = [...html().matchAll(/data-act="tog" data-id="([^"]+)"[^>]*aria-expanded="false"/g)].map(m => m[1].replace(/&amp;/g, "&")); if (!ids.length) break;
  run(`${JSON.stringify(ids)}.forEach(id => UI.tog.add(id)); Object.keys({}).length; draw(false);`); } }
(async () => {
  await new Promise(r => setTimeout(r, 300));                                         // the page's own start()
  const go = h => { ctx.location.hash = h; run("UI.tog = new Set(); UI.cap = {}; UI.fold = {}; UI.mode = 'pass'; UI.q = ''; UI.show = 60; UI.order = 'rank'; UI.form = 'broad'; route();"); };
  go("#overview"); house("overview", html()); openAll(); house("overview, all open", html());
  eq("tabs: one tab, one role", (el(".tabs").innerHTML.match(/<a /g) || []).length, 4 + (D.filings ? 1 : 0) + (E.hasHolders(D) ? 1 : 0));
  t("tabs: Title Case", (el(".tabs").innerHTML.match(/<a [^>]*>(.*?)<\/a>/g) || []).map(strip).every(titleCase));
  t("status: Title Case", titleCase(strip(el("#status").innerHTML).replace(/^!/, "")));
  let views = 0;
  for (const k of live){
    for (const v of ["picks", "criteria", "record", "filings", "holders"]){
      if (v === "filings" && !(D.filings && D.filings[k])) continue;
      if (v === "holders" && !E.hasHolders(D)) continue;
      if (dir && v === "record" && ((D.feed || {}).holds || []).some(x => x.screen === k)) { report.push(`${k}: record tab not rendered here (desk rule 24.6)`); continue; }
      const w = `${k} ${v}`; views++;
      try {
        go(`#${v}-${k.replace(/_/g, "-")}`); house(w, html());
        const bar = el("#bar").innerHTML;
        eq(`${w}: the screen is picked from a list`, (bar.match(/<option /g) || []).length, live.filter(x => v !== "filings" || (D.filings && D.filings[x])).length);
        house(`${w} (bar)`, `<div>${bar}</div>`.padEnd(260));
        if (v === "picks"){
          const first = run("passers(scr().live)[0]"), c0 = first && first.c;
          t(`${w}: total row carries the feed's count`, html().includes(`Pass All ${D.screens[k].live.rules.length} Rules: ${E.num(D.screens[k].live.n_pass)} of ${E.num(D.screens[k].live.n_eligible)}`));
          if (c0 != null){ run(`UI.tog.add("co:${k}:${c0}"); draw(false);`); house(`${w}, a company opened`, html()); t(`${w}: the opened company shows its rules`, /<table class="ht inner">/.test(html())); }
          for (const mode of ["near", "all"]){ run(`UI.tog = new Set(); UI.mode = ${JSON.stringify(mode)}; draw(false);`); house(`${w}, ${mode}`, html()); t(`${w}, ${mode}: the misses column`, html().includes(">Misses<")); }
          run(`UI.mode = "all"; UI.order = "mc"; draw(false);`); house(`${w}, by market value`, html());
          run(`UI.q = "zzzz-no-such"; draw(false);`); house(`${w}, nothing found`, html().padEnd(260));
        } else { openAll(); house(`${w}, all open`, html()); }
        if (v === "record" && D.screens[k].history){
          t(`${w}: the fold button sits in the strip and says Hide Years`, /<tr class="strip"><th>.*?<\/th><th colspan="\d+"><div class="sr"><button class="sbtn" data-act="fold" data-id="bt:years">Hide Years<\/button>/s.test(html()));
          run(`UI.fold["bt:years"] = true; draw(false);`); house(`${w}, years folded`, html());
          const bt = html().split(/<div class="tw[^"]*">/)[1];
          t(`${w}: folded, no stub column`, (bt.match(/<tr class="cols">(.*?)<\/tr>/s)[1].match(/<th/g) || []).length === 4 && bt.includes("Show Years"));
          run(`UI.form = "inv"; draw(false);`); house(`${w}, the other version`, html());
        }
        if (v === "filings"){ const cut = ((D.filings[k].changes || {}).cut || []).length; if (cut > 25){ go(`#${v}-${k.replace(/_/g, "-")}`); run(`UI.tog.add("fl:${k}:c:cut"); draw(false);`); t(`${w}: a long group is cut at 25 with a button`, html().includes(`Show All ${cut}`)); run(`UI.cap["fl:${k}:c:cut"] = true; draw(false);`); t(`${w}: and opens in full`, !html().includes(`Show All ${cut}<`)); } }
        if (v === "holders" || v === "filings") t(`${w}: not yet confirmed is marked in red`, !D.notice || !D.notice[v] || /class="mark"/.test(html()));
      } catch (e){ bad++; console.log("ERROR", w, e.message); }
    }
  }
  if (!dir){ go("#filings-aa"); openAll(); t("the holdings table opens with the feed's total", /All Positions<\/td><td><\/td><td><\/td><td class="num">45<\/td><td class="num">77.4%/.test(html())); t("a suspected split carries the red mark", /class="flag out" title="Looks like a share split/.test(html())); t("live and replay lists are told apart", html().includes("Live Record") && html().includes("Replay")); t("a held-back return is a dash with the red mark", /\u2013<span class="flag/.test(html())); t("the paper lists are shown when the feed has them", html().includes("New Buys of Each Filing"));
    go("#record-bb"); t("a screen without a back-test shows a dash in Basis", /Back-Test<\/td><td>\u2013<\/td>/.test(html())); t("a held-back quarter is a dash with the red mark", /\u2013<span class="flag/.test(html()));
    go("#overview"); t("a screen that does not run is a row of dashes with the red mark", /Invented Three<span class="flag/.test(html())); t("an investor not read is a dash with the red mark", /Invented Investor Three.*?\u2013<span class="flag/s.test(html())); }
  console.log(report.join("\n"));
  console.log(`${dir ? "build " + dir : "source, invented payload"}: screens ${live.length}, tabs rendered ${views + 1}, checks ${n}, failed ${bad}`);
  process.exit(bad ? 1 : 0);
})().catch(e => { console.log("HARNESS ERROR", e.stack); process.exit(2); });

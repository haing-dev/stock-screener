/* Checks of the private artifact's page code, after the owner's dashboard house rules (section 8, "Build and verify"):
     node screens/artifact/check.js            the source files on an invented payload (no real company; runs anywhere)
     node screens/artifact/check.js OUT_DIR    a build (screens/artifact/build.py) with its real payload; prints counts only
   1. the formats of the engine (missing is a dash, negatives in parentheses, Title Case, one scale);
   2. the engine against the feed's own lines (passers, the picks groups, the funds matrix against the holders block
      and the filings block, each replay year against its quarters);
   3. every tab on a stand-in for the browser, each chevron opened, one check per house rule and one per request of
      each round (round 3 of 2026-12-30: three tabs; picks with up to two rules missed; the Criteria and Top Funds
      column groups fold; no Match column; the track record on one line a screen. Round 4 of 2026-12-30: the funds
      in order of their own performance; the rows ranked by who holds them; no share of a fund on a total or group
      row). */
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
eq("wt of a position too small to show", E.wt(0), "0.00%");
eq("short names: what a screen looks for in one to three plain words, never an investor's name; the label where none is set", [E.sname({screens: {}}, "v_nyg"), E.sname({screens: {}}, "kan"), E.sname({screens: {zz: {label: "some new screen"}}}, "zz"),
  Object.values(E.SHORT).every(x => /^[A-Z][a-z]+( (and|[A-Z][a-z]+)){0,2}$/.test(x) && x.length <= 16), new Set(Object.values(E.SHORT)).size === Object.keys(E.SHORT).length,
  Object.values(E.SHORT).some(x => /Nygren|Fitch|Robotti|Zlatev|Kantesaria|Hohn|Bloomstran|Greenblatt|Pilecki|Davis/.test(x))].join("|"), "Cash Cows|Compounders|Some New Screen|true|true|false");
eq("quarter label", [E.qlabel("2026-09-30"), E.qlabel("2026-12-31"), E.qlabel("2027-03-31"), E.qlabel("2026-08-15"), E.qlabel(null)].join("|"), "Q3/26|Q4/26|Q1/27|Q3/26|");
eq("a held cell with what was added", [E.heldText({w: {a: 0.2}, a: {a: 0.05}}, "a", "Q3/26"), E.heldText({w: {a: 0.2}, a: {a: 0}}, "a", "Q3/26"), E.heldText({w: {a: 0.2}, a: {a: -0.03}}, "a", "Q3/26"), E.heldText({w: {a: 0.2}, a: {}}, "a", "Q3/26"), E.heldText({w: {}, a: {}}, "a", "Q3/26")].join("|"), "20.0% (+5.0% Q3/26)|20.0%|20.0%|20.0%|\u2013");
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

/* ------------------------------------------------------------ an invented payload (no real company or investor) */
function synth(){
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const mk = (key, nr, npass, total) => {
    const rules = Array.from({length: nr}, (_, i) => ({id: `r${i}`, group: i < 2 ? "Business" : "Price", title: i % 2 ? "cash yield against price" : "a long record", plain: "An invented rule.", number: "above the median", source: i % 2 ? "his words" : "our reading", why: "An invented reason."}));
    const companies = Array.from({length: total}, (_, i) => { const pass = i < npass, f = pass ? "1".repeat(nr) : i < npass + 5 ? "1".repeat(nr - 1) + "0" : i < npass + 12 ? "0" + "1".repeat(nr - 2) + "0" : "0".repeat(nr);
      return {c: String(7000 + i), t: "Q" + String(i).padStart(3, "0"), n: `INVENTED ${String(i).padStart(3, "0")} CORP`, sec: "Machinery", mc: 5e8 + rnd() * 3e11, px: 6 + rnd() * 300, fy: "2026-03-31", q: i % 11 === 0 ? null : rnd(),
        rank: pass ? i + 1 : null, house: !pass && i % 40 === 0, ex: "Insurance", f, v: rules.map((r, j) => ["18 yrs", "\u22123.2% (45)", "n/a", "+17% / +26%", "$9.9B (72)"][(i + j) % 5]), d: rules.map(() => "An invented sentence with \u22121.0 pts in it."), notes: i % 9 ? [] : ["no debt found"]}; });
    return {label: key === "aa" ? "Steady compounders" : "Invented two", sub: key === "aa" ? "at a fair price" : "says and does", from: "From an invented investor's stated rules (Invented Capital)", one_line: "An invented line.", universe: "An invented stock set.", form: "Held a quarter.", ranking: "By match.",
      rules, blind: ["Pricing power above inflation"], blind_note: "Some rules cannot be computed.", labels: ["An invented label"], frozen: "2026-12-08",
      live: {scan: "2026-11-30", price_day: "2026-12-28", y10: 0.0504, y10_day: "2026-12-28", n_eligible: total - 3, n_pass: npass, rule_pass: Object.fromEntries(rules.map((r, i) => [r.id, npass + 5 + i])), rules: rules.map(r => r.id), first_formation: "2026-12-31",
        top_n: 3, top_note: "Top", score: {h: "Match", s: "to his criteria", order: "match", tip: "tip"}, orders: [["gap", "cash-yield gap"]], cols: rules.map((r, i) => ({id: r.id, h: i % 2 ? "Cash yield" : "Op. margin", s: i % 2 ? "vs price" : "5 yrs", grp: r.group})), companies,
        replay: {note: "before trading costs", quarters: [["2024-12-31", "2025-03-31", 0.02], ["2025-03-31", "2025-06-30", -0.05], ["2025-06-30", "2025-09-30", 0.07], ["2025-09-30", "2025-12-31", 0.01], ["2025-12-31", "2026-03-31", key === "aa" ? 0.04 : -0.03], ["2026-03-31", "2026-06-30", 0.031]]
          .map(([from, to, picks]) => ({from, to, through: to, complete: true, live: false, n: 9, picks, univ: -0.022, spy: 0.04}))
          .concat(key === "bb" ? [] : [{from: "2026-06-30", to: "2026-09-30", through: "2026-09-30", complete: true, live: false, n: 9, picks: 0.012, univ: 0.01, spy: 0.02}])
          .concat([{from: "2026-09-30", to: null, through: "2026-11-30", complete: false, live: false, n: 9, picks: key === "bb" ? null : -0.012, univ: 0.01, spy: 0.02, held: key === "bb"},
          {from: "2026-12-31", to: null, through: null, complete: false, live: true, n: 9, picks: null, univ: null, spy: null, held: true}])}},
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
      {investor: "Invented Investor Two", fund: "Invented Associates (whole firm)", firm_wide: true, period: "2026-09-30", filed: "2026-11-14", positions: 300, in_panel: 250, value: 9e10}, {investor: "Invented Investor Three", fund: "Invented Model Fund", firm_wide: false, period: "2026-09-30", out: "A quantitative fund"},
      {investor: "Invented Investor Four", fund: "Invented Partners", firm_wide: false, period: "2026-09-30", filed: "2026-11-13", positions: 3, in_panel: 3, value: 1e9}],
    companies: {"7000": [[0, 0.15, 1e8, 1e5, 0.05], [1, 0.0004, 1e6, 1e3, 0]], "7001": [[1, 0.25, 1e7, 1e4, 0.25]], "7002": [[0, 0.004, 1e6, 1e3]], "7003": [[2, 0.5, 1e8, 1e5]], "7030": [[0, 0.2, 1e8, 1e5]], "7050": [[1, 0.03, 1e8, 1e5]], "7055": [[3, 0.012, 1e7, 1e4]]}};   // the fourth fund holds a company of the second screen only
  D.filings.aa.holdings.rows.forEach(r => { if (!r.c) return; const a = D.holders.companies[r.c] || (D.holders.companies[r.c] = []); if (!a.some(h => h[0] === 0)) a.push([0, r.weight, 1e6, r.shares]); });   // the first fund's column = its whole filed book
  [[2, 0.2], [1, 0.31], null, [3, 0.1]].forEach((x, i) => { if (x) D.holders.investors[i].perf = {rank: x[0], r4: x[1]}; });          // the third is left out by rule (a quantitative fund)
  D.holders.perf = {window: "2022 to 2025", by: "Return of the 13F Book, 2022 to 2025", measure: "an invented measure", notice: "An invented fund notice.", notice_label: "Top 25 Funds: Not Available Yet"};
  D.notice = {filings: "An invented notice.", holders: "An invented notice."};
  return D;
}

/* ------------------------------------------------------------ 2. the engine against the feed's own lines */
const D = dir ? JSON.parse(fs.readFileSync(path.join(dir, "payload.json"), "utf8")) : synth();
if (!dir){ E.SHORT.aa = "Alpha"; E.SHORT.bb = "Beta"; }                 // the invented screens get short names that differ from their labels
const live = E.liveKeys(D), report = [], holds = new Set(((D.feed || {}).holds || []).map(x => x.screen));
const quiet = k => dir && holds.has(k);                    // desk rule 24.6: no figure of such a screen is printed here
live.forEach(k => { const s = D.screens[k], L = s.live, ps = E.passers(L), nr = L.rules.length;
  eq(`${k}: passers ranked = the feed's n_pass`, ps.length, L.n_pass);
  t(`${k}: ranks run 1..n`, ps.every((c, i) => c.rank === i + 1));
  const M = E.picksModel(L, {}), miss = c => L.rules.filter((id, i) => c.f[i] !== "1").length, by = m => L.companies.filter(c => !c.house && miss(c) === m);
  eq(`${k}: picks = three groups`, M.groups.map(g => g.id).join(), "m0,m1,m2");
  [0, 1, 2].forEach(m => eq(`${k}: group of ${m} missed = an independent count`, M.groups[m].rows.length, by(m).length));
  t(`${k}: no pick misses more than two rules or sits outside the screen`, M.all.every(c => !c.house && miss(c) <= 2));
  eq(`${k}: picks add up`, M.n, by(0).length + by(1).length + by(2).length);
  t(`${k}: passers in list order`, M.groups[0].rows.every((c, i) => c.rank === i + 1));
  t(`${k}: the others by the list's score, highest first`, [1, 2].every(m => M.groups[m].rows.every((c, i, a) => !i || (a[i - 1].q ?? -1) >= (c.q ?? -1))));
  eq(`${k}: group labels`, M.groups.map(g => g.label).join("|"), `Pass All ${nr} Rules|Miss One Rule|Miss Two Rules`);
  const byMc = E.picksModel(L, {order: "mc"}); t(`${k}: another order ranks every group, highest first`, byMc.groups.every(g => g.rows.every((c, i, a) => !i || (a[i - 1].mc ?? -1e18) >= (c.mc ?? -1e18))));
  const one = L.companies.find(c => !c.house && miss(c) > 2), found = one ? E.picksModel(L, {q: String(one.n).toLowerCase()}) : null;
  if (one) t(`${k}: a search reaches a company that misses three or more`, found.all.some(c => c.c === one.c) && found.groups.some(g => g.id === "m3"));
  const hs = L.companies.find(c => c.house); if (hs) t(`${k}: a search reaches a company outside the screen`, E.picksModel(L, {q: String(hs.n).toLowerCase()}).groups.some(g => g.id === "m4" && g.rows.some(c => c.c === hs.c)));
  if (E.hasHolders(D)){
    const FM = E.fundsModel(D, M.all), H = D.holders, set = new Set(M.all.map(c => c.c)), ind = {};
    Object.keys(H.companies).forEach(c => { if (set.has(c)) H.companies[c].forEach(h => { if (H.investors[h[0]].out) return; const o = ind[h[0]] || (ind[h[0]] = {max: 0, sum: 0, n: 0}); o.n++; o.sum += h[1]; o.max = Math.max(o.max, h[1]); }); });
    t(`${k}: a fund left out by rule has no column and is not counted`, FM.cols.every(f => !H.investors[f.i].out) && FM.funds === H.investors.filter(v => !v.out).length);
    eq(`${k}: one column a fund that holds a pick`, FM.cols.length, Object.keys(ind).length);
    const allRanked = H.investors.filter(v => !v.out).every(v => v.perf && Number.isFinite(v.perf.rank));
    eq(`${k}: the funds are ranked when every investor carries a rank`, FM.ranked, allRanked);
    t(`${k}: fund columns in order of the funds' own performance, the best first`, FM.cols.every((f, i, a) => !i || (allRanked ? H.investors[a[i - 1].i].perf.rank < H.investors[f.i].perf.rank : a[i - 1].i < f.i)));
    t(`${k}: a cell's weight = the holders block`, FM.cols.every(f => Object.keys(f.w).every(c => Math.abs(f.w[c] - H.companies[c].filter(h => h[0] === f.i).reduce((x, h) => x + h[1], 0)) < 1e-12)));
    const MF = E.picksModel(L, {order: "funds", funds: FM}), first = c => { const j = FM.cols.findIndex(f => f.w[c.c] != null); return j < 0 ? FM.cols.length : j; };
    t(`${k}: in the order Top Funds each group keeps its companies`, MF.groups.every((g, gi) => g.rows.length === M.groups[gi].rows.length && g.rows.every(c => M.groups[gi].rows.includes(c))));
    t(`${k}: rows ranked by who holds them: the first fund's companies first, then the next fund's`, MF.groups.every(g => g.rows.every((c, i, a) => !i || first(a[i - 1]) <= first(c))));
    t(`${k}: within one fund, its largest position on top`, MF.groups.every(g => g.rows.every((c, i, a) => { if (!i) return true; const j = first(c); return j >= FM.cols.length || first(a[i - 1]) !== j || FM.cols[j].w[a[i - 1].c] >= FM.cols[j].w[c.c]; })));
    t(`${k}: companies no fund holds come last, in their standing order`, MF.groups.every((g, gi) => { const rest = g.rows.filter(c => first(c) >= FM.cols.length), was = M.groups[gi].rows.filter(c => first(c) >= FM.cols.length); return rest.every((c, i) => c === was[i]); }));
    t(`${k}: the model offers no sum over companies`, !("sums" in FM));
    eq(`${k}: picks held by a fund`, FM.held(M.all), M.all.filter(c => (H.companies[c.c] || []).some(h => !H.investors[h[0]].out)).length);
    const F = D.filings && D.filings[k];
    if (F && F.latest){                                      // the investor's own weights: holders block against the filings block
      const i = H.investors.findIndex(v => v.investor === F.investor && v.period === F.latest.period), col = FM.cols.find(f => f.i === i); let pairs = 0, off = 0;
      const book = F.holdings && Array.isArray(F.holdings.rows) && F.holdings.period === F.latest.period ? F.holdings.rows.reduce((o, r) => { if (r.c) o[r.c] = (o[r.c] || 0) + (r.weight || 0); return o; }, {}) : null;
      const own = c => book ? (book[c.c] || 0) : ((F.held_today || {})[c.c] || 0);          // the whole filed book where the feed gives it, else today's passers only
      if (i >= 0 && !H.investors[i].firm_wide && !H.investors[i].out) (book ? M.all : M.groups[0].rows).forEach(c => { const a = col ? col.w[c.c] : null, w = own(c);
        if (a != null || w > 0){ pairs++; if (a == null || Math.abs(a - w) > 1e-4) off++; } });
      eq(`${k}: the investor's own column agrees with the filings block`, off, 0); report.push(`${k}: own weights compared ${pairs}`);
    }
    report.push(`${k}: picks ${M.n} (${M.groups.map(g => g.rows.length).join(" / ")}), held by a fund ${FM.held(M.all)}, fund columns ${FM.cols.length}`);
  } else report.push(`${k}: picks ${M.n} (${M.groups.map(g => g.rows.length).join(" / ")})`);
});
const SM = E.summaryModel(D);
{ const pass = {}; live.forEach(k => D.screens[k].live.companies.forEach(c => { if (c.rank) (pass[c.c] = pass[c.c] || []).push(k); }));
  eq("summary: one row a company that passes at least one screen", SM.n, Object.keys(pass).length);
  t("summary: each row counts the screens it passes", SM.rows.every(r => r.screens.length === pass[r.c].length && r.screens.every(x => pass[r.c].includes(x.key))));
  if (E.hasHolders(D)){ const H = D.holders, cnt = (c, f) => (H.companies[c] || []).reduce((o, h) => { if (!H.investors[h[0]].out) o[h[0]] = {w: ((o[h[0]] || {}).w || 0) + h[1], a: Number.isFinite(h[4]) ? ((o[h[0]] || {}).a || 0) + h[4] : (o[h[0]] || {}).a}; return o; }, {});
    t("summary: high-conviction funds = those at 2% of their book or more, by an independent count", SM.rows.every(r => { const o = Object.values(cnt(r.c)); return r.hc === o.filter(x => x.w >= 0.02).length && r.held === o.length && r.add === o.filter(x => x.a > 0).length && Math.abs(r.max - o.reduce((a, x) => Math.max(a, x.w), 0)) < 1e-12; }));
    eq("summary: stocks held with high conviction", SM.hc, SM.rows.filter(r => r.hc > 0).length);
    t("summary: ranked by high-conviction funds, then funds adding, then the largest share", SM.rows.every((r, i, a) => !i || a[i - 1].hc > r.hc || (a[i - 1].hc === r.hc && (a[i - 1].add > r.add || (a[i - 1].add === r.add && a[i - 1].max >= r.max - 1e-15)))));
    eq("summary: the feed's additions are seen only when it gives them", SM.FM.adds, Object.values(H.companies).some(a => a.some(h => !H.investors[h[0]].out && Number.isFinite(h[4])))); }
  const x = SM.rows[0]; if (x){ const rs = live.map(k => E.screenResult(D, k, x.c)); t("summary: a stock's standing in every screen", rs.length === live.length && rs.filter(z => z.state === "pass").length === x.screens.length && rs.every(z => ["pass", "miss", "out", "none"].includes(z.state))); }
  report.push(`summary: stocks ${SM.n}, held with high conviction ${SM.hc}, fund columns ${SM.FM ? SM.FM.cols.length : 0}, additions in the feed ${SM.FM ? SM.FM.adds : false}`); }
live.forEach(k => { const F1 = E.summaryModel(D, k); t(`summary of ${k} alone: its passers, in the same order, the same fund columns`, F1.only === k && F1.n === D.screens[k].live.n_pass && F1.total === SM.n && F1.rows.every(r => r.screens.some(x => x.key === k)) &&
  F1.rows.map(r => r.c).join() === SM.rows.filter(r => r.screens.some(x => x.key === k)).map(r => r.c).join() && (!SM.FM || F1.FM.cols.map(f => f.i).join() === SM.FM.cols.map(f => f.i).join())); });
eq("summary: an unknown screen is no filter", E.summaryModel(D, "no_such").n, SM.n);
eq("summary: one tag a running screen with its count", SM.tags.map(x => `${x.key}:${x.n}`).join(), live.map(k => `${k}:${D.screens[k].live.n_pass}`).join());
if (!dir){ eq("summary: the invented case in order", SM.rows.slice(0, 4).map(r => `${r.c}:${r.hc}:${r.add}`).join(), "7001:1:1,7000:1:1,7030:1:0,7050:1:0"); eq("summary: the left-out fund's 50% does not count", SM.rows.find(r => r.c === "7003").hc, 0); }
const Y = E.yearsModel(D, 3);
eq("years: the last three calendar years", Y.years.length, 3);
t("years: consecutive, ending with the replay's latest year", Y.years.every((y, i, a) => !i || y.y === a[i - 1].y + 1) && (!Y.last || Y.years[2].y === Number(Y.last.slice(0, 4))));
eq("years: one line a running screen", Y.rows.length, live.length);
Y.rows.forEach(r => { const qs = ((D.screens[r.key].live.replay || {}).quarters) || [];
  Y.years.forEach((yy, j) => { const mine = qs.filter(q => (q.to || q.through) && Number(String(q.to || q.through).slice(0, 4)) === yy.y), c = r.cells[j];
    const held = mine.some(q => q.picks == null && q.held), gap = mine.some(q => q.picks == null && !q.held), v = mine.reduce((a, q) => a * (1 + (q.picks ?? 0)), 1) - 1;
    t(`${r.key} ${yy.y}: the year = its quarters compounded`, !mine.length ? c.v == null && !c.held : held ? c.v == null && c.held : gap ? c.v == null : Math.abs(c.v - v) < 1e-12, quiet(r.key) ? undefined : [c.v, v]); }); });
t("years: a year is full only with four finished quarters to 31 Dec", Y.years.every(y => !y.full || (y.q >= 4 && y.through === `${y.y}-12-31`)));
if (Y.ranked != null){ const j = Y.years.findIndex(y => y.y === Y.ranked); t("years: lines ranked by the latest complete year, biggest first", Y.rows.every((r, i, a) => !i || (a[i - 1].cells[j].v ?? -1e18) >= (r.cells[j].v ?? -1e18))); }
report.push(`track record: years ${Y.years.map(y => `${y.y}${y.any ? (y.full ? "" : " (to " + y.through + ")") : " (none)"}`).join(", ")}; lines ${Y.rows.length}`);
{ const T = {order: ["x", "y"], screens: {x: {label: "x", live: {replay: {quarters: [{from: "2025-12-31", to: "2026-03-31", picks: 0.1, complete: true}, {from: "2026-03-31", to: "2026-06-30", picks: -0.5, complete: true}]}}},
    y: {label: "y", live: {replay: {quarters: [{from: "2026-03-31", to: "2026-06-30", picks: 0.2, complete: true}]}}}}}, R = E.yearsModel(T, 3);
  eq("years: a known case", [R.years.map(y => y.y).join(), E.pc(R.rows.find(r => r.key === "x").cells[2].v), R.rows.find(r => r.key === "y").cells[2].short, R.years[0].any, R.years[2].full].join("|"), "2024,2025,2026|(45.0%)|true|false|false"); }
{ const T = {holders: {quarter: "2026-09-30", investors: [{investor: "A", fund: "Second Best Fund", period: "2026-09-30", perf: {rank: 2, r4: 0.2}}, {investor: "B", fund: "Best Fund (whole firm)", firm_wide: true, period: "2026-09-30", perf: {rank: 1, r4: 0.4}}, {investor: "C", fund: "Idle Fund", period: "2026-09-30", perf: {rank: 3, r4: 0.1}}],
    companies: {"1": [[0, 0.3, 1, 1]], "2": [[0, 0.04, 1, 1], [1, 0.01, 1, 1]], "3": [[1, 0.2, 1, 1]], "9": [[2, 0.9, 1, 1]]}}}, rows = [{c: "1"}, {c: "2"}, {c: "3"}, {c: "4"}], R = E.fundsModel(T, rows);
  eq("funds: the better-performing fund comes first, whatever its place in the list or the size of its positions", R.cols.map(f => f.fund).join("|"), "Best Fund|Second Best Fund");
  eq("funds: a fund that holds no pick has no column", R.cols.length, 2);
  eq("rows: the owner's case (the best fund's companies on top, its largest first; then the next fund's; unheld last)", E.byFunds(rows, R).map(c => c.c).join(), "3,2,1,4");
  delete T.holders.investors[2].perf; eq("funds: without a rank for every investor the list's own order stands", E.fundsModel(T, rows).cols.map(f => f.fund).join("|"), "Second Best Fund|Best Fund"); }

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
if (!dir) vm.runInContext('SHORT.aa = "Alpha"; SHORT.bb = "Beta";', ctx);
const run = code => vm.runInContext(code, ctx);
const LOWER = new Set("a an and as at by for from in of on or per the to with after before during since until through against than into over under".split(" "));
const strip = h => h.replace(/<span class="u[^"]*">.*?<\/span>/gs, "").replace(/<span class="(mark|flag[^"]*|sro)"[^>]*>.*?<\/span>/gs, "").replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&#39;/g, "'").replace(/&[a-z]+;/g, " ").trim();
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
  t(`${where}: negatives in parentheses`, !/[\u2212][\d$]/.test(cells) && !/>-[\d$]/.test(cells));
  t(`${where}: no plus sign on a figure`, !/>\+[\d$]/.test(cells));
  const tables = h.split(/<div class="tw[^"]*">/).slice(1).filter(x => x.startsWith("<table"));
  tables.forEach((x, i) => { const name = (x.match(/<span class="ttl">(.*?)<\/span>/) || [])[1] || `table ${i}`;
    t(`${where} / ${name}: its own top strip`, /^<table class="ht[^"]*"><thead><tr class="strip">/.test(x));
    const ref = /^<table class="ht[^"]* ref"/.test(x) && !/Notes/.test(name), plain = /^<table class="ht[^"]* list"/.test(x);
    if (!ref && !plain) t(`${where} / ${name}: opens with the total`, /<tbody><tr class="total">/.test(x)); });
  t(`${where}: every input has the one look`, (h.match(/<(select|input)\b[^>]*>/g) || []).every(x => /class="inp"/.test(x)));
  t(`${where}: a unit is in brackets`, (h.match(/<span class="u[^"]*">(.*?)<\/span>/gs) || []).every(x => /">\(.*\)<\/span>$/s.test(x)));
  (h.match(/<button class="sbtn"[^>]*>(.*?)<\/button>/g) || []).forEach(x => t(`${where}: a button says what it will do`, /^(Show|Hide) /.test(strip(x)), strip(x)));
  const labels = [...(h.match(/<th\b[^>]*>.*?<\/th>/gs) || []).filter(x => !/class="sbtn"|<select|class="[^"]*fund/.test(x)), ...(h.match(/<span class="ttl">.*?<\/span>/g) || []), ...(h.match(/<button class="sbtn"[^>]*>.*?<\/button>/g) || []), ...(h.match(/<button class="ftag"[^>]*>.*?<\/button>/g) || []),
    ...(h.match(/<option[^>]*>.*?<\/option>/g) || []), ...(h.match(/<label class="ctl"><span>.*?<\/span>/g) || []), ...(h.match(/<tr class="(total|grp)">\s*(?:<td><\/td>)?<td class="lab[^"]*">.*?<\/td>/gs) || []), ...(h.match(/<td class="lab l0">.*?<\/td>/gs) || [])].map(strip).filter(Boolean);
  labels.forEach(x => t(`${where}: Title Case`, titleCase(x), x));
}
const html = () => el("#app").innerHTML;
const colsOf = h => ((h.split(/<div class="tw[^"]*">/)[1] || "").match(/<tr class="cols">(.*?)<\/tr>/s) || ["", ""])[1].match(/<th\b[^>]*>.*?<\/th>/gs) || [];
function openAll(){ for (let i = 0; i < 4; i++){ const ids = [...html().matchAll(/data-act="tog" data-id="([^"]+)"[^>]*aria-expanded="false"/g)].map(m => m[1].replace(/&amp;/g, "&")); if (!ids.length) break;
  run(`${JSON.stringify(ids)}.forEach(id => UI.tog.add(id)); draw(false);`); } }
(async () => {
  await new Promise(r => setTimeout(r, 300));                                         // the page's own start()
  const go = h => { ctx.location.hash = h; run("UI.tog = new Set(); UI.cap = {}; UI.fold = {}; UI.q = ''; UI.order = 'funds'; route();"); };
  const tabs = () => (el(".tabs").innerHTML.match(/<a [^>]*>(.*?)<\/a>/g) || []).map(strip);
  let views = 0;
  go("");
  eq("round 5: four tabs, the summary first; no Overview, Filings or Held By", tabs().join("|"), "Summary|Picks|Criteria|Track Record");
  t("the page opens on the summary", /aria-current="page">Summary</.test(el(".tabs").innerHTML) && html().includes("All Stocks: "));
  for (const old of ["#overview", "#filings-" + live[0].replace(/_/g, "-"), "#holders-" + live[0].replace(/_/g, "-")]){ go(old); t(`an old link (${old.split("-")[0]}) lands on the summary`, html().includes("All Stocks: ")); }
  try { go("#summary"); const h = html(), FM = SM.FM, nf = FM ? FM.cols.length : 0; house("summary", h);
    t("round 5: the screen list is not shown on the summary", el("#bar").hidden === true);
    t("round 5: the total row counts the stocks and carries no figure", h.includes(`All Stocks: ${E.num(SM.n)}</td>${"<td></td>".repeat(5 + nf)}</tr>`));
    eq("round 5: six fixed columns and the funds", colsOf(h).length, 6 + nf);
    eq("round 6: the fixed columns, the screens as tags and no count of them", colsOf(h).slice(0, 6).map(strip).join("|") + "|" + /Screens Passed/.test(h), "Company|Ticker|Sector|Screens|High-Conviction Funds|Funds Adding|false");
    const rowsHtml = [...h.matchAll(/<tr class="row" data-act="tog" data-id="sm:([^"]+)">(.*?)<\/tr>/gs)];
    t("round 6: each stock carries a tag for every screen it passes, by its short name", rowsHtml.length > 0 && rowsHtml.every((m, i) => [...((m[2].match(/<td class="tags">(.*?)<\/td>/s) || ["", ""])[1]).matchAll(/<span class="stag"[^>]*>(.*?)<\/span>/g)].map(x => strip(x[1])).join("|") === SM.rows[i].screens.map(x => E.sname(D, x.key)).join("|")));
    const ftags = x => [...x.matchAll(/<button class="ftag" data-act="sf" data-id="([^"]*)" aria-pressed="(true|false)"[^>]*>(.*?)<\/button>/g)].map(m => strip(m[3]) + (m[2] === "true" ? "*" : ""));
    eq("round 6: the filter tags = All and one a running screen, All chosen at first", ftags(h).join("|"), ["All*", ...live.map(k => E.sname(D, k))].join("|"));
    t("round 6: the filter tags sit in the table's own top strip", /<tr class="strip"><th colspan="6"><div class="sr"><span class="ttl">Stocks in the Screens<\/span><span class="ctl ftags"><span>Screen<\/span><button class="ftag"/.test(h));
    const click = id => run(`onClick({target: {closest: s => s === "a" ? null : {dataset: {act: "sf", id: ${JSON.stringify(id)}}}}})`);
    for (const k1 of live){ const F1 = E.summaryModel(D, k1), nm = E.sname(D, k1); click(k1); const h1 = html();
      t(`round 6: tag ${k1} shows that screen's stocks alone`, h1.includes(`${nm}: ${E.num(F1.n)} of ${E.num(F1.total)}</td>`) && [...h1.matchAll(/<tr class="row" data-act="tog" data-id="sm:([^"]+)">/g)].map(m => m[1]).join() === F1.rows.slice(0, 40).map(r => r.c).join());
      t(`round 6: tag ${k1} is the one chosen, and the fund columns do not move`, ftags(h1).filter(x => x.endsWith("*")).join() === nm + "*" && colsOf(h1).map(strip).join("|") === colsOf(h).map(strip).join("|")); }
    house("summary, one screen chosen", html()); click(""); t("round 6: All shows every stock again", html().includes(`All Stocks: ${E.num(SM.n)}</td>`) && ftags(html())[0] === "All*");
    eq("round 5: the rows stand in the engine's order", [...h.matchAll(/<tr class="row" data-act="tog" data-id="sm:([^"]+)">/g)].map(m => m[1]).join(), SM.rows.slice(0, 40).map(r => r.c).join());
    if (nf){ eq("round 5: the funds in order of their own performance", colsOf(h).slice(6).map(strip).join("|"), FM.cols.map(f => f.fund).join("|"));
      t("round 5: Hide Top Funds sits in the strip right above the fund columns", new RegExp(`<tr class="strip"><th colspan="6">.*?</th><th colspan="${nf}"><div class="sr"><button class="sbtn" data-act="fold" data-id="sm:funds">Hide Top Funds</button>`, "s").test(h));
      t("round 5: what was added is marked as not available only while the feed gives none", FM.adds !== /Added in the Quarter: Not Available Yet/.test(h) && FM.adds !== /Funds Adding<span class="flag"/.test(h));
      run(`UI.fold["sm:funds"] = true; draw(false);`); house("summary, funds folded", html()); t("round 5: funds folded, six columns and a Show button", colsOf(html()).length === 6 && html().includes("Show Top Funds")); run(`UI.fold = {}; draw(false);`); }
    if (SM.rows.length > 40){ t("round 5: a long list is cut at 40 with a button", h.includes(`Show All ${E.num(SM.rows.length)}<`)); run(`UI.cap["sm"] = true; draw(false);`); eq("round 5: and opens in full", (html().match(/<tr class="row"/g) || []).length, SM.rows.length); run(`UI.cap = {}; draw(false);`); }
    if (SM.rows[0]){ run(`UI.tog.add("sm:${SM.rows[0].c}"); draw(false);`); house("summary, a stock opened", html()); eq("round 5: an opened stock shows its standing in every screen", (html().split('<table class="ht inner">')[1] || "").split("</table>")[0].split("<tr>").length - 1, live.length); eq("round 6: and names the screens by their short names", [...(html().split('<table class="ht inner">')[1] || "").split("</table>")[0].matchAll(/<td class="lab l0"><a [^>]*>(.*?)<\/a>/g)].map(m => strip(m[1])).join("|"), live.map(k => E.sname(D, k)).join("|")); run(`UI.tog = new Set(); draw(false);`); }
    openAll(); house("summary, all open", html()); views = 1;
  } catch (e){ bad++; console.log("ERROR summary", e.message); }
  t("status: Title Case", titleCase(strip(el("#status").innerHTML).replace(/^!/, "")));
  for (const k of live){
    const L = D.screens[k].live, kk = k.replace(/_/g, "-"), nr = L.rules.length, M = E.picksModel(L, {}), FM = E.hasHolders(D) ? E.fundsModel(D, M.all) : null, sc = L.score && L.score.order !== "match" ? 1 : 0, nc = L.cols.length + sc, nf = FM ? FM.cols.length : 0;
    for (const v of ["picks", "criteria"]){
      const w = `${k} ${v}`; views++;
      try {
        go(`#${v}-${kk}`); house(w, html());
        const bar = el("#bar").innerHTML;
        eq(`${w}: the screen is picked from a list`, (bar.match(/<option /g) || []).length, live.length);
        eq(`${w}: round 6, the list names the screens by their short names`, [...bar.matchAll(/<option [^>]*>(.*?)<\/option>/g)].map(m => strip(m[1])).join("|"), live.map(x => E.sname(D, x)).join("|"));
        house(`${w} (bar)`, `<div>${bar}</div>`.padEnd(260));
        if (v === "criteria"){ openAll(); house(`${w}, all open`, html()); continue; }
        const h0 = html();
        t(`${w}: request 1, the total row carries every pick`, h0.includes(`All Picks: ${E.num(M.n)} of ${E.num(L.n_eligible)}`));
        M.groups.forEach(g => t(`${w}: request 1, group "${g.label}" with its count`, h0.includes(`${g.label}: ${E.num(g.rows.length)}</td>`)));
        t(`${w}: request 1, the rules of a miss are named`, !M.groups[1].rows.length || /<span class="res no">/.test(h0));
        eq(`${w}: columns = six fixed + criteria + funds`, colsOf(h0).length, 6 + nc + nf);
        t(`${w}: request 1, Hide Criteria sits in the strip right above the rule columns`, new RegExp(`<tr class="strip"><th colspan="6">.*?</th><th colspan="${nc}"><div class="sr"><button class="sbtn" data-act="fold" data-id="pk:crit">Hide Criteria</button>`, "s").test(h0));
        if (nf){ t(`${w}: request 1, Hide Top Funds sits in the strip right above the fund columns`, new RegExp(`<th colspan="${nf}"><div class="sr"><button class="sbtn" data-act="fold" data-id="pk:funds">Hide Top Funds</button>`).test(h0));
          eq(`${w}: request 1, fund columns in the engine's order of conviction`, colsOf(h0).slice(6 + nc).map(strip).join("|"), FM.cols.map(f => f.fund).join("|"));
          t(`${w}: request 1, the group head names the matrix and its unit`, /<span class="gh">Held by Top Funds <span class="u in">\(share of each fund's filed book, \d+ [A-Z][a-z]{2} \d{4}\)<\/span><\/span>/.test(h0.replace(/&#39;/g, "'")));
          t(`${w}: request 1, what was added in the quarter is marked as not available only while the feed gives none`, FM.adds !== /class="mark" title="[^"]*"><i aria-hidden="true">!<\/i>Added in the Quarter: Not Available Yet/.test(h0));
          const tops = [...h0.split("</table>")[0].matchAll(/<tr class="(total|grp)">.*?<\/tr>/gs)].map(m => m[0]);
          t(`${w}: round 4, the total and group rows carry no share of a fund`, tops.length === 1 + M.groups.length && tops.every(r => !/%/.test(r.replace(/<span class="qbar">.*?<\/span>/g, "")) && r.endsWith(`${"<td></td>".repeat(nf)}</tr>`)));
          t(`${w}: round 4, Top Funds is the first entry of the Order list and the one chosen`, /<select class="inp" data-set="order"[^>]*><option value="funds" selected>Top Funds<\/option><option value="rank">List Rank<\/option>/.test(h0));
          const MF = E.picksModel(L, {order: "funds", funds: FM}), shown = [...h0.matchAll(/data-act="tog" data-id="co:[^:]+:([^"]+)">/g)].map(m => m[1]);
          eq(`${w}: round 4, the rows stand in the engine's order by who holds them`, shown.slice(0, Math.min(40, MF.groups[0].rows.length)).join(), MF.groups[0].rows.slice(0, 40).map(c => c.c).join());
          if (FM.ranked) t(`${w}: round 4, a fund's heading tells its rank and return`, new RegExp(`<th class="num fund" title="[^"]*Rank ${FM.cols[0].rank} of ${FM.funds}`).test(h0));
          run(`UI.order = "rank"; draw(false);`); t(`${w}: the list's own order is still on offer`, /<tr class="row"[^>]*><td class="num">1<\/td>/.test(html()) || !M.groups[0].rows.length); run(`UI.order = "funds"; draw(false);`); }
        t(`${w}: request 2, no Match column, order or label`, !/>Match</.test(h0) && !/>Match</.test(bar) && !/To His Criteria|to his criteria/.test(h0));
        run(`UI.fold["pk:crit"] = true; draw(false);`); house(`${w}, criteria folded`, html());
        t(`${w}: criteria folded, no stub column, Show Criteria in the strip`, colsOf(html()).length === 6 + nf && /<th colspan="6"><div class="sr">.*?Show Criteria<\/button>/s.test(html()));
        run(`UI.fold["pk:funds"] = true; draw(false);`); house(`${w}, both folded`, html());
        t(`${w}: both folded, six columns and both Show buttons`, colsOf(html()).length === 6 && (!nf || html().includes("Show Top Funds")) && html().includes("Show Criteria") && !html().includes("Held by Top Funds"));
        run(`UI.fold = {}; draw(false);`);
        const c0 = (html().match(/<tr class="row" data-act="tog" data-id="(co:[^"]+)"/) || [])[1];      // the first company the page shows
        if (c0){ run(`UI.tog.add(${JSON.stringify(c0)}); draw(false);`); house(`${w}, a company opened`, html()); t(`${w}: the opened company shows its rules`, /<table class="ht inner">/.test(html())); run(`UI.tog = new Set(); draw(false);`); }
        const long = M.groups.find(g => g.rows.length > 40);
        if (long){ t(`${w}: a long group is cut at 40 with a button`, html().includes(`Show All ${E.num(long.rows.length)}<`)); run(`UI.cap["pk:${k}:${long.id}"] = true; draw(false);`); t(`${w}: and opens in full`, !html().includes(`Show All ${E.num(long.rows.length)}<`) && (html().match(/<tr class="row"/g) || []).length >= long.rows.length); run(`UI.cap = {}; draw(false);`); }
        run(`UI.tog.add("pk:${k}:m1"); UI.tog.add("pk:${k}:m2"); draw(false);`); t(`${w}: a group folds behind its chevron`, (html().match(/<tr class="row"/g) || []).length === Math.min(40, M.groups[0].rows.length)); run(`UI.tog = new Set();`);
        run(`UI.order = "mc"; draw(false);`); house(`${w}, by market value`, html());
        run(`UI.order = "rank"; UI.q = "zzzz-no-such"; draw(false);`); house(`${w}, nothing found`, html().padEnd(260)); t(`${w}: nothing found is a total of zero`, html().includes(`All Picks: 0 of`));
        const far = L.companies.find(c => !c.house && L.rules.filter((id, i) => c.f[i] !== "1").length > 2);
        if (far){ run(`UI.q = ${JSON.stringify(String(far.n).toLowerCase())}; draw(false);`); house(`${w}, a search beyond the picks`, html().padEnd(260)); t(`${w}: a search reaches every company of the screen`, html().includes("Miss Three or More Rules: ")); }
      } catch (e){ bad++; console.log("ERROR", w, e.message); }
    }
  }
  try { go("#record"); views++; const h = html(); house("track record", h); openAll(); house("track record, notes open", html());
    t("request 3: the screen list is not shown on this tab", el("#bar").hidden === true);
    eq("request 3: one table and the notes", (h.match(/<div class="tw[^"]*">/g) || []).length, 2);
    eq("request 3: a line for every running screen", (h.split("</table>")[0].match(/<td class="lab l0">/g) || []).length, live.length);
    eq("request 3: the screen and three years", colsOf(h).map(strip).join("|"), ["Screen", ...Y.years.map(y => String(y.y))].join("|"));
    Y.years.forEach((y, j) => { if (!y.any) t(`request 3: ${y.y} has no replay, flagged in red in its heading`, new RegExp(`>${y.y}<span class="flag"`).test(h)); else if (!y.full) t(`request 3: ${y.y} says the day it runs to`, new RegExp(`>${y.y}<span class="u">\\(to \\d+ [A-Z][a-z]{2}\\)</span>`).test(h)); });
    eq("round 6: the track record names the screens by their short names", [...h.split("</table>")[0].matchAll(/<td class="lab l0"><a [^>]*>(.*?)<\/a>/g)].map(m => strip(m[1])).join("|"), Y.rows.map(r => E.sname(D, r.key)).join("|"));
    eq("request 3: lines in the engine's order", [...h.split("</table>")[0].matchAll(/<td class="lab l0"><a href="#picks-([a-z0-9-]+)"/g)].map(m => m[1].replace(/-/g, "_")).join(), Y.rows.map(r => r.key).join());
    if (!dir){ t("a held-back year is a dash with the red mark", /<td class="num dim">\u2013<span class="flag out"/.test(h)); t("a year the replay does not reach is a dash", /<td class="num dim">\u2013<\/td>/.test(h)); t("a year's return in the house format", h.includes(`<td class="num">${E.pc(Y.rows.find(r => r.key === "aa").cells[1].v)}</td>`)); }
  } catch (e){ bad++; console.log("ERROR track record", e.message); }
  if (!dir){ go("#picks-aa"); t("a notice marks the fund columns Not Confirmed", /<\/button><span class="mark" title="An invented notice\."><i aria-hidden="true">!<\/i>Not Confirmed<\/span>/.test(html()));
    t("the better-performing fund comes first, though listed second", /Invented Associates<\/th><th class="num fund"[^>]*>Invented Capital<\/th>/.test(html()));
    t("a fund's heading tells its rank and return", /Rank 1 of 3: 31\.0% a year, 2022 to 2025/.test(html()));
    t("a fund left out by rule has no column", !html().includes("Invented Model Fund"));
    t("the ranking's notice shows as a red mark with its own label", /<span class="mark" title="An invented fund notice\."><i aria-hidden="true">!<\/i>Top 25 Funds: Not Available Yet<\/span>/.test(html()));
    t("the first row is the best fund's largest position", /<tbody><tr class="total">.*?<\/tr><tr class="grp">.*?<\/tr><tr class="row" data-act="tog" data-id="co:aa:7001">/s.test(html()));
    t("a share of 2% or more is set in bold with what was added in the quarter; a smaller one is plain; a missing one is a dash", html().includes(`<td class="num big">15.0% (+5.0% Q3/26)</td>`) && html().includes(`<td class="num">1.0%</td>`) && /<td class="num dim">\u2013<\/td>/.test(html()));
    go("#summary"); t("summary: the best-held stock first, with its new position in brackets", /<tr class="total">.*?<\/tr><tr class="row" data-act="tog" data-id="sm:7001">/s.test(html()) && html().includes(`<td class="num big">25.0% (+25.0% Q3/26)</td>`));
    t("summary: two screen tags, then high-conviction funds and funds adding counted", /<td class="tags"><span class="stag"[^>]*>[^<]+<\/span><span class="stag"[^>]*>[^<]+<\/span><\/td><td class="num big">1<\/td><td class="num">1<\/td>/.test(html()));
    go("#picks-aa");
    run(`UI.q = "q030"; draw(false);`); t("a company found beyond the picks shows its holder", /Miss Three or More Rules: 1<\/td>/.test(html()) && html().includes(`<td class="num big">20.0%</td>`));
    go("#criteria-bb"); t("the criteria tab keeps its rules table", html().includes("All 3 Rules")); }
  console.log(report.join("\n"));
  console.log(`${dir ? "build " + dir : "source, invented payload"}: screens ${live.length}, tabs rendered ${views}, checks ${n}, failed ${bad}`);
  process.exit(bad ? 1 : 0);
})().catch(e => { console.log("HARNESS ERROR", e.stack); process.exit(2); });

/* Investor screens, private Claude artifact. Source part 4 of 4: THE APP (views and wiring).
   Built to the owner's dashboard house rules (private project doc `claude/dashboard_house_rules_2026-12-30.md`):
   one tab, one role, the screen picked from a list; every table opens with its total and the parts sit behind a
   chevron; a button that folds columns sits in the table's own top strip, right above the columns it folds, and a
   folded group keeps no stub column; no text under labels or tables (a unit only, in brackets); missing is a dash;
   Title Case; negatives in parentheses; one look for every input box.
   Figures come from engine.js; this file holds no arithmetic of its own.
   Tabs (round 3 of 2026-12-30): Picks, Criteria, Track Record. Round 4: the funds of the matrix stand in order of
   their own performance, the rows are ranked by who holds them, and total rows carry no share of a fund.
   Round 5: a Summary tab, the stocks of every screen ranked by the top funds that hold them with conviction.
   Routes: #summary, #picks-<screen with hyphens>, #criteria-<screen with hyphens>, #record */
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
let D = null, S = null, V = "summary";
const UI = {q: "", order: "funds", sf: null, tog: new Set(), fold: {}, cap: {}, last: null};   // sf = the screen chosen by a tag on the summary          // order "funds" = ranked by who holds a company; falls back to the list rank
const TABS = [["summary", "Summary"], ["picks", "Picks"], ["criteria", "Criteria"], ["record", "Track Record"]];
const scr = () => D.screens[S];
const rt = (v, s) => `${v}-${String(s).replace(/_/g, "-")}`;
const PARTIAL = "Not every holding could be matched to a company in this run";
const notice = k => (D.notice || {})[k] || "";
const HELD = "Held back until the first scan of the new desk system is sealed";
const ADDS = "What each fund added in the quarter is not in the feed yet";

/* ---------------------------------------------------------------- table parts */
const isOpen = (id, def) => UI.tog.has(id) ? !def : def;
const chev = (id, def, what) => { const o = isOpen(id, def); return `<button class="chev" data-act="tog" data-id="${esc(id)}" aria-expanded="${o}" aria-label="${o ? "Hide" : "Show"} ${esc(what)}">${o ? "\u25be" : "\u25b8"}</button>`; };
const nochev = `<span class="chev sp" aria-hidden="true"></span>`;
const unit = u => u ? `<span class="u">(${esc(u)})</span>` : "";
const th = c => `<th${c.num || c.cls ? ` class="${[c.num ? "num" : "", c.cls || ""].join(" ").trim()}"` : ""}${c.t ? ` title="${esc(c.t)}"` : ""}>${esc(c.h)}${c.x || ""}${unit(c.u)}</th>`;
const mark = (why, text) => why ? `<span class="mark" title="${esc(why)}"><i aria-hidden="true">!</i>${esc(text || "Not Confirmed")}</span>` : "";
const flag = (why, out) => `<span class="flag${out ? " out" : ""}" title="${esc(why)}" role="img" aria-label="Not available yet">!</span>`;
const td = (v, cls) => `<td${cls ? ` class="${cls}"` : ""}>${v}</td>`;
const tdn = (v, cls) => td(v, "num" + (cls ? " " + cls : ""));
const lab = (lvl, ch, html, cls) => `<td class="lab l${lvl}${cls ? " " + cls : ""}">${ch}${html}</td>`;
const blank = n => "<td></td>".repeat(n);
const title = (t, u) => `<span class="ttl">${esc(t)}</span>${u ? `<span class="u in">(${esc(u)})</span>` : ""}`;
function table({name, u, why, ctl, strip, cols, head2, body, cls}){
  const st = strip || `<th colspan="${cols.length}"><div class="sr">${title(name, u)}${mark(why)}${ctl || ""}</div></th>`;
  return `<div class="tw${/\b(ref|fit)\b/.test(cls || "") ? " fit" : ""}"><table class="ht${cls ? " " + cls : ""}"><thead><tr class="strip">${st}</tr>${head2 || ""}<tr class="cols">${cols.map(th).join("")}</tr></thead><tbody>${body}</tbody></table></div>`;
}
const moreRow = (id, n, span) => `<tr class="more"><td colspan="${span}"><button class="sbtn" data-act="cap" data-id="${esc(id)}">Show All ${num(n)}</button></td></tr>`;
const pick = (label, key, opts, cur) => `<label class="ctl"><span>${esc(label)}</span><select class="inp" data-set="${key}" aria-label="${esc(label)}">${opts.map(([k, t]) => `<option value="${esc(k)}"${k === cur ? " selected" : ""}>${esc(t)}</option>`).join("")}</select></label>`;
const foldBtn = (id, what) => `<button class="sbtn" data-act="fold" data-id="${id}">${UI.fold[id] ? "Show" : "Hide"} ${what}</button>`;
const basis = rows => { rows = rows.filter(Boolean); return !rows.length ? "" : table({name: "Basis", cls: "ref", cols: [{h: "Item"}, {h: "Value"}], body: rows.map(([k, v, u]) => `<tr>${td(esc(k) + unit(u), "lab l0")}${td(v)}</tr>`).join("")}); };
function notes(id, rows){
  rows = rows.filter(r => r && r[1]);
  if (!rows.length) return "";
  return table({name: "Notes", cls: "ref", cols: [{h: "Topic"}, {h: "Note"}], body: `<tr class="total">${lab(0, chev(id, false, "Notes"), "All Notes")}${td(num(rows.length))}</tr>` +
    (isOpen(id, false) ? rows.map(([t, n]) => `<tr>${lab(1, nochev, esc(t))}${td(esc(n), "wrap")}</tr>`).join("") : "")});
}
const res = (good, text) => `<span class="res ${good ? "ok" : "no"}"><span class="ic" aria-hidden="true">${good ? "\u2713" : "\u2715"}</span>${esc(text)}</span>`;
const hwhy = () => notice("holders") || ((D.holders.coverage || {}).partial ? PARTIAL : "");

/* ---------------------------------------------------------------- the funds matrix, shared by Summary and Picks */
const fundCols = FM => FM.cols.map(f => ({h: f.fund, t: `${f.investor}${f.firm ? ", whole firm" : ""}${f.rank != null ? `. Rank ${f.rank} of ${FM.funds}${f.ret != null ? `: ${pc(f.ret)} a year` : ""}${FM.perf && FM.perf.window ? `, ${FM.perf.window}` : ""}` : ""}`, num: 1, cls: "fund"}));
const fundStrip = (FM, id) => `<th colspan="${FM.cols.length}"><div class="sr">${foldBtn(id, "Top Funds")}${mark(hwhy())}${FM.perf && FM.perf.notice ? mark(FM.perf.notice, FM.perf.notice_label) : ""}${FM.adds ? "" : mark(ADDS, "Added in the Quarter: Not Available Yet")}</div></th>`;
const fundHead = FM => `<th colspan="${FM.cols.length}"><span class="gh">Held by Top Funds <span class="u in">(share of each fund's filed book${FM.quarter ? `, ${dt(FM.quarter)}` : ""})</span></span></th>`;
const fundCells = (FM, cik) => FM.cols.map(f => { const w = f.w[cik]; return w == null ? tdn(DASH, "dim") : tdn(esc(heldText(f, cik, FM.qlabel)), w >= HC ? "big" : ""); }).join("");
const fundNote = FM => `One column a fund that holds at least one company of this table, ${FM.ranked ? `the best-performing fund first${FM.perf && FM.perf.measure ? ` (${FM.perf.measure})` : ""}` : "in the order of the list"}. A share of 2% of a fund's book or more is high conviction and set in bold. A share of one fund's book does not add up over companies, so total and group rows carry none.`;

/* ---------------------------------------------------------------- summary: the stocks of every screen, by who holds them with conviction */
const SFIX = 6;                         // Company, Ticker, Sector, Screens, High-Conviction Funds, Funds Adding
const stags = (r) => r.screens.map(x => `<span class="stag" title="${esc(swho(D, x.key))}">${esc(sname(D, x.key))}</span>`).join("");
const ftag = (key, text, on, n) => `<button class="ftag" data-act="sf" data-id="${esc(key)}" aria-pressed="${on}" title="${esc(`${key ? swho(D, key) + ". " : ""}${num(n)} Stocks`)}">${esc(text)}</button>`;
function viewSummary(){
  const M = summaryModel(D, UI.sf), FM = M.FM, hasF = !!FM && FM.cols.length > 0, showF = hasF && !UI.fold["sm:funds"], nf = showF ? FM.cols.length : 0;
  const cols = [{h: "Company", cls: "co"}, {h: "Ticker"}, {h: "Sector"}, {h: "Screens"}, {h: "High-Conviction Funds", num: 1, u: "2% of a book or more"},
    {h: "Funds Adding", num: 1, u: "latest quarter", x: hasF && FM.adds ? "" : flag(ADDS)}, ...(showF ? fundCols(FM) : [])];
  const span = cols.length, tid = "sm", cap = UI.cap[tid] ? M.rows.length : 40;
  const filter = `<span class="ctl ftags"><span>Screen</span>${ftag("", "All", !M.only, M.total)}${M.tags.map(x => ftag(x.key, x.name, M.only === x.key, x.n)).join("")}</span>`;
  const strip = `<th colspan="${SFIX}"><div class="sr">${title("Stocks in the Screens")}${filter}${hasF && !showF ? foldBtn("sm:funds", "Top Funds") : ""}</div></th>` + (showF ? fundStrip(FM, "sm:funds") : "");
  const head2 = showF ? `<tr class="grps"><th colspan="${SFIX}"></th>${fundHead(FM)}</tr>` : "";
  let body = `<tr class="total">${lab(0, chev(tid, true, "Stocks"), M.only ? `${esc(sname(D, M.only))}: ${num(M.n)} of ${num(M.total)}` : `All Stocks: ${num(M.n)}`)}${blank(SFIX - 1)}${showF ? blank(nf) : ""}</tr>`;
  if (isOpen(tid, true)){
    body += M.rows.slice(0, cap).map(r => { const cid = `sm:${r.c}`, open = isOpen(cid, false);
      return `<tr class="row" data-act="tog" data-id="${esc(cid)}">${lab(1, chev(cid, false, "Screens"), esc(cname(r.n)), "co")}${td(esc(r.t || ""))}${td(esc(r.sec || ""))}${td(stags(r), "tags")}${tdn(r.hc ? num(r.hc) : DASH, r.hc ? "big" : "dim")}` +
        `${tdn(hasF && FM.adds ? (r.add ? num(r.add) : DASH) : DASH, hasF && FM.adds && r.add ? "" : "dim")}${showF ? fundCells(FM, r.c) : ""}</tr>` + (open ? screensRow(r, span) : ""); }).join("");
    if (M.rows.length > cap) body += moreRow(tid, M.rows.length, span);
  }
  const L0 = D.screens[liveKeys(D)[0]].live;
  $("#app").innerHTML = table({strip, cols, head2, body, cls: "picks sum"}) +
    basis([["Accounts Filed Through", dt(L0.scan)], ["Prices", dt(L0.price_day)], hasF && ["Latest 13F Quarter", dt(FM.quarter)], hasF && ["Top Funds Read", `${num(FM.read)} of ${num(FM.funds)}`],
      hasF && FM.perf && FM.perf.by && ["Funds Ranked By", esc(FM.perf.by)], hasF && ["Stocks Held with High Conviction", `${num(M.hc)} of ${num(M.n)}`]]) +
    notes("n:sm", [["Stocks", "A stock is here when it passes every rule of at least one running screen. Its tags name the screens it passes; a tag in the table's top strip shows that screen's stocks alone."], ["High Conviction", "A top fund holds the stock at 2% of its filed book or more."],
      ["Order", "By the number of high-conviction funds, then the number of top funds that added to the stock or opened it in the latest quarter, then the largest share any of them holds."],
      hasF && ["Top Funds", fundNote(FM)], hasF && ["Check", hwhy()], ...(hasF ? (D.holders.limits || []).map(x => ["13F Filings", x]) : []), ["Status", D.about.status_long]]);
}
/* a stock's standing in every running screen */
function screensRow(r, span){
  const say = x => x.state === "pass" ? res(true, `Pass, Rank ${x.rank}`) : x.state === "miss" ? res(false, x.miss <= 2 ? `Misses ${x.rules.map(tc).join(", ")}` : `Misses ${x.miss} Rules`) : x.state === "out" ? res(false, `Outside the Screen: ${tc(x.why)}`) : DASH;
  const rows = liveKeys(D).map(k => screenResult(D, k, r.c)).map(x => `<tr>${td(`<a href="#${rt("picks", x.key)}" title="${esc(swho(D, x.key))}">${esc(x.name)}</a>`, "lab l0")}${td(say(x))}</tr>`).join("");
  return `<tr class="detail"><td colspan="${span}"><div class="in"><table class="ht inner"><thead><tr class="cols">${[{h: "Screen"}, {h: "Result"}].map(th).join("")}</tr></thead><tbody>${rows}</tbody></table></div></td></tr>`;
}

/* ---------------------------------------------------------------- picks */
const FIXED = 6;                        // Rank, Company, Ticker, Sector, Rules Missed, Market Value
function viewPicks(){
  const s = scr(), L = s.live, ids = L.rules, rc = L.cols, sc = L.score && L.score.order !== "match" ? L.score : null;
  const FM = fundsModel(D, picksModel(L, {order: "rank"}).all), hasF = !!FM && FM.cols.length > 0;
  const orders = [...(hasF ? [["funds", "Top Funds"]] : []), ["rank", "List Rank"], ["mc", "Market Value"], ...(L.orders || []).map(([k, t]) => [k, tc(t)]), ...(sc ? [["q", tc(sc.order || "score")]] : [])];
  if (!orders.some(o => o[0] === UI.order)) UI.order = orders[0][0];
  const M = picksModel(L, {q: UI.q, order: UI.order, funds: FM}), P = hasF ? FM.perf : null;
  const showC = !UI.fold["pk:crit"], showF = hasF && !UI.fold["pk:funds"], nc = rc.length + (sc ? 1 : 0), nf = showF ? FM.cols.length : 0;
  const cols = [{h: "Rank", num: 1}, {h: "Company", cls: "co"}, {h: "Ticker"}, {h: "Sector"}, {h: "Rules Missed"}, {h: "Market Value", u: "USD billions", num: 1},
    ...(showC ? [...rc.map(c => ({h: tc(c.h), u: full(c.s), t: ruleOf(s, c.id).plain})), ...(sc ? [{h: tc(sc.h), u: full(sc.s), t: sc.tip, num: 1}] : [])] : []),
    ...(showF ? fundCols(FM) : [])];
  const span = cols.length;
  const ctl = pick("Order", "order", orders, UI.order) +
    `<label class="ctl"><span>Find</span><input class="inp" type="search" id="q" placeholder="Name or Ticker" value="${esc(UI.q)}" aria-label="Find a Company"></label>`;
  const strip = `<th colspan="${FIXED}"><div class="sr">${title("Picks")}${ctl}${showC ? "" : foldBtn("pk:crit", "Criteria")}${hasF && !showF ? foldBtn("pk:funds", "Top Funds") : ""}</div></th>` +
    (showC ? `<th colspan="${nc}"><div class="sr">${foldBtn("pk:crit", "Criteria")}</div></th>` : "") +
    (showF ? fundStrip(FM, "pk:funds") : "");
  const runs = []; rc.forEach(c => { const g = runs[runs.length - 1]; if (g && g[0] === c.grp) g[1]++; else runs.push([c.grp, 1]); });
  const head2 = showC || showF ? `<tr class="grps"><th colspan="${FIXED}"></th>${showC ? runs.map(([g, n]) => `<th colspan="${n}">${esc(tc(g))}</th>`).join("") + (sc ? "<th></th>" : "") : ""}` +
    `${showF ? fundHead(FM) : ""}</tr>` : "";
  const nofig = showF ? blank(nf) : "";                 // a share of one fund's book does not add up over companies: total and group rows stay blank
  const tid = `pk:${S}`;
  let body = `<tr class="total"><td></td>${lab(0, chev(tid, true, "Groups"), `All Picks: ${num(M.n)} of ${num(L.n_eligible)}`)}${blank(FIXED - 2)}` +
    (showC ? ids.map(id => td(L.rule_pass && L.rule_pass[id] != null ? num(L.rule_pass[id]) : DASH)).join("") + (sc ? "<td></td>" : "") : "") + `${nofig}</tr>`;
  if (isOpen(tid, true)) M.groups.forEach(g => {
    const gid = `${tid}:${g.id}`, cap = UI.cap[gid] ? g.rows.length : 40;
    body += `<tr class="grp"><td></td>${lab(1, g.rows.length ? chev(gid, true, g.label) : nochev, `${esc(g.label)}: ${num(g.rows.length)}`)}${blank(FIXED - 2)}${showC ? blank(nc) : ""}${nofig}</tr>`;
    if (!g.rows.length || !isOpen(gid, true)) return;
    body += g.rows.slice(0, cap).map(c => {
      const fl = failsOf(L, c), cid = `co:${S}:${c.c}`, open = isOpen(cid, false);
      const why = c.rank ? [] : c.house ? [tc(c.ex || "industry")] : fl.length <= 2 ? fl.map(id => tc(ruleOf(s, id).title)) : [`${fl.length} Rules`];
      const top = c.rank && L.top_n && c.rank <= L.top_n ? `<span class="tagx" title="${esc(L.top_note || "")}">Top ${L.top_n}</span>` : "";
      const cells = !showC ? "" : ids.map((id, i) => { const good = c.f[i] === "1", t = cellText(c.v[i]);
        return `<td><span class="cell ${good ? "ok" : t.main === DASH && !t.aux ? "no na" : "no"}"><span class="ic" aria-hidden="true">${good ? "\u2713" : "\u2715"}</span><span>${esc(t.main)}</span>${t.aux ? `<small>${esc(t.aux)}</small>` : ""}<span class="sro">${good ? "passes" : "fails"}</span></span></td>`; }).join("") +
        (sc ? tdn(c.q == null ? DASH : `<span class="qbar"><i style="width:${Math.round(c.q * 100)}%"></i></span>${Math.round(c.q * 100)}`) : "");
      const held = showF ? fundCells(FM, c.c) : "";
      return `<tr class="row" data-act="tog" data-id="${esc(cid)}">${tdn(c.rank || DASH)}${lab(2, chev(cid, false, "Rules"), `${esc(cname(c.n))}${top}`, "co")}${td(esc(c.t || ""))}${td(esc(c.sec || ""))}${td(why.length ? why.map(x => `<span class="res no">${esc(x)}</span>`).join("<br>") : DASH, why.length ? "miss" : "dim")}${tdn(bn(c.mc))}${cells}${held}</tr>` +
        (open ? detailRow(s, L, c, span) : "");
    }).join("");
    if (g.rows.length > cap) body += moreRow(gid, g.rows.length, span);
  });
  const ch = s.record && s.record.changes;
  $("#app").innerHTML = table({strip, cols, head2, body, cls: "picks"}) +
    basis([["Accounts Filed Through", dt(L.scan)], ["Prices", dt(L.price_day)], !s.no_y10 && ["10-Year Treasury Yield", `${pc(L.y10, 2)} on ${dt(L.y10_day)}`], ["Stock Set", `${num(L.n_eligible)} Companies`],
      ["First Paper List", dt(L.first_formation)], FM && ["Latest 13F Quarter", dt(FM.quarter)], FM && ["Top Funds Read", `${num(FM.read)} of ${num(FM.funds)}`], P && P.by && ["Funds Ranked By", esc(P.by)], FM && ["Picks Held by a Top Fund", `${num(FM.held(M.all))} of ${num(M.n)}`],
      ch && [`New since ${dt(ch.since)}`, ch.new.length ? ch.new.map(esc).join(", ") : DASH], ch && [`Dropped since ${dt(ch.since)}`, ch.dropped.length ? ch.dropped.map(esc).join(", ") : DASH]]) +
    notes(`n:pk:${S}`, [["Looks For", s.one_line], ["Stock Set", s.universe], ["Order", s.ranking], ["Reading the List", s.picks_note || "Industries come from SEC industry codes, which class a few companies differently from the back-test. The size cut-off is set by count, about where the 1,500th-largest US company falls. This is a paper screen, not advice."],
      hasF && ["Top Funds", `${fundNote(FM)} In the order Top Funds, the rows of each group are ranked by who holds them: the companies of the first fund come first, its largest position on top, then those of the second fund, and so on.`],
      FM && ["Check", hwhy()], ...(FM ? (D.holders.limits || []).map(x => ["13F Filings", x]) : [])]);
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

/* ---------------------------------------------------------------- track record: every screen on one line, year by year */
function viewRecord(){
  const M = yearsModel(D, 3), A = D.about, day = s => dt(s).replace(/ \d{4}$/, "");
  const cols = [{h: "Screen"}, ...M.years.map(Y => ({h: String(Y.y), num: 1, u: Y.any && !Y.full && Y.through ? `to ${day(Y.through)}` : "",
    x: Y.any ? "" : flag(M.first ? `The replay starts on ${dt(M.first)}: the price history on file does not reach further back` : "No replay on file")}))];
  const cell = c => c.held ? `${DASH}${flag(HELD, 1)}` : c.v == null ? DASH : pc(c.v) + (c.short ? flag(`Covers ${c.q} ${c.q === 1 ? "quarter" : "quarters"} of the year only`, 1) : "");
  const body = M.rows.map(r => `<tr>${td(`<a href="#${rt("picks", r.key)}" title="${esc(swho(D, r.key))}">${esc(r.name)}</a>`, "lab l0")}${r.cells.map(c => tdn(cell(c), c.v == null ? "dim" : "")).join("")}</tr>`).join("") ||
    `<tr>${td(DASH, "lab l0")}${blank(cols.length - 1)}</tr>`;
  const first = (D.screens[liveKeys(D)[0]].live || {}).first_formation;
  $("#app").innerHTML = table({name: "Annual Returns in Replay", u: "equal weight, before trading costs", cols, body, cls: "fit list"}) +
    notes("n:rc", [["Replay", `The frozen rules re-run at each quarter-end the public data covers, using only accounts filed by that day, each list held to the next quarter-end${M.note ? ` (${M.note})` : ""}. A year is its quarters compounded on this page.${first ? ` Lists formed before ${dt(first)} came before the rules were frozen: a check, not the live record.` : ""}`],
      ["Status", A.status_long]]);
}

/* ---------------------------------------------------------------- shell */
const VIEW = {summary: viewSummary, picks: viewPicks, criteria: viewCriteria, record: viewRecord};
function draw(keep){
  const y = keep ? scrollY : 0;
  VIEW[V]();
  if (keep) scrollTo(0, y);
}
function route(){
  const h = location.hash.replace(/^#/, ""), m = h.match(/^(picks|criteria)-(.+)$/), key = m ? m[2].replace(/-/g, "_") : null, live = liveKeys(D);
  if (h === "record" || h === "summary") V = h;
  else if (m && live.includes(key)){ S = key; V = m[1]; }
  else V = "summary";
  if (!S || !live.includes(S)) S = UI.last && live.includes(UI.last) ? UI.last : live[0];
  UI.last = S;
  $(".tabs").innerHTML = TABS.map(([k, t]) => `<a href="#${k === "record" || k === "summary" ? k : rt(k, S)}"${k === V ? ' aria-current="page"' : ""}>${t}</a>`).join("");
  const bar = $("#bar");
  const noBar = V === "record" || V === "summary";
  bar.hidden = noBar;
  bar.innerHTML = noBar ? "" : `<label class="ctl"><span>Screen</span><select class="inp" id="screen" aria-label="Screen">${live.map(k => `<option value="${k}"${k === S ? " selected" : ""}>${esc(sname(D, k))}</option>`).join("")}</select></label><span class="from">${esc(scr().from)}</span>`;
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
  else if (a === "sf"){ UI.sf = id || null; delete UI.cap.sm; }
  else return;
  draw(true);
}
function onChange(e){
  const t = e.target;
  if (t.id === "screen"){ UI.q = ""; UI.order = "rank"; location.hash = "#" + rt(V, t.value); return; }
  const k = t.dataset && t.dataset.set;
  if (!k) return;
  UI[k] = t.value;
  draw(true);
}
function onInput(e){
  if (e.target.id !== "q") return;
  UI.q = e.target.value;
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
}
start().catch(e => { $("#shell").hidden = false; $("#app").innerHTML = table({name: "Data", cls: "ref", cols: [{h: "Item"}, {h: "Value"}], body: `<tr>${td("Payload", "lab l0")}${td(`${DASH}${flag(e.message)}`)}</tr>`}); });

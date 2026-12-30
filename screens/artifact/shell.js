
/* ================================================================ Claude artifact: overview, filings, shell
   Routes are plain names: #overview, #<view>-<screen with hyphens>  (view = picks | criteria | record | filings) */
const VIEWS = [["picks", "Picks"], ["criteria", "Criteria"], ["record", "Track record"], ["filings", "Filings"], ["holders", "Held by"]];
const rt = (v, s = S) => `${v}-${String(s).replace(/_/g, "-")}`;
const RUN = () => D.order.filter(k => D.screens[k] && D.screens[k].live);
const hasFilings = k => !!(D.filings && D.filings[k]);
/* ---- who of the roster's investors holds a company (block `holders` of the feed: latest 13F of each) */
const HOLD = () => (D.holders && D.holders.companies ? D.holders : null);
const holdersOf = c => { const H = HOLD(); return H ? (H.companies[c] || H.companies[String(c)] || []) : []; };
const shortInv = i => String(D.holders.investors[i].investor).split(" and ").map(x => x.trim().split(" ").pop()).join(" and ");
const wtxt = w => (w < 0.0005 ? "under 0.05%" : pc(w, 1));
const hchips = (c, min) => holdersOf(c).filter(x => x[1] >= (min || 0)).map(x => `<span class="hold"><b>${esc(shortInv(x[0]))}</b> ${wtxt(x[1])}</span>`).join("");
const hseg = () => `<div class="tools"><div class="seg" role="group" aria-label="Size of the position">${[["0.01", "1% of the book or more"], ["0", "Any weight"]].map(([k, t]) => `<button data-hm="${k}" aria-pressed="${String(UI.hmin ?? "0.01") === k}">${t}</button>`).join("")}</div></div>`;
const hbind = again => document.querySelectorAll(".seg button[data-hm]").forEach(b => b.onclick = () => { UI.hmin = b.dataset.hm; const y = scrollY; again(); scrollTo(0, y); });
function hinvestors(){
  const H = HOLD();
  return `<h2>The investors and the filings read</h2>
    <div class="tablewrap"><table class="picks fil"><thead><tr><th>Investor</th><th>Filer</th><th>Quarter to</th><th>Filed</th><th class="num">Positions</th><th class="num">Of them in the US panel</th></tr></thead><tbody>${
      H.investors.map(v => `<tr><td class="co"><b>${esc(v.investor)}</b></td><td>${esc(v.fund || "")}${v.firm_wide ? `<span class="sub2">the whole firm's filing</span>` : ""}</td>${v.period
        ? `<td>${dt(v.period)}</td><td>${dt(v.filed)}</td><td class="num">${v.positions}</td><td class="num">${v.in_panel}</td>`
        : `<td colspan="4"><span class="muted">not read: the filer could not be told apart by name</span></td>`}</tr>`).join("")}</tbody></table></div>
    <ul class="offlist">${(H.limits || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul>`;
}
function viewHolders(){
  const s = scr(), L = s.live, H = HOLD(), min = Number(UI.hmin ?? "0.01");
  const pass = L.companies.filter(c => c.rank).sort((a, b) => a.rank - b.rank);
  const any = pass.filter(c => holdersOf(c.c).length), big = pass.filter(c => holdersOf(c.c).some(x => x[1] >= min));
  const nread = H.investors.filter(v => v.period).length;
  $("#app").innerHTML = `${header()}<h1>Which of these companies the top investors hold</h1>
    <p class="lede">${any.length} of the ${pass.length} companies that pass this screen today are in the latest 13F filing of at least one of the ${nread} investors on our roster whose filing could be read.</p></div>${statusChip()}</div>
    <p class="meta">The weight is the position's share of that investor's filed book of US shares. First version of this check; its code has not had its independent check yet.</p>
    ${hseg()}
    ${big.length ? `<div class="tablewrap"><table class="picks fil"><thead><tr><th class="num">Rank on the list</th><th>Company</th><th>Held by, and how much of the book</th></tr></thead><tbody>${
      big.map(c => `<tr><td class="num">${c.rank}</td><td class="co"><b>${esc(cname(c.n))}</b><span class="sub"><span class="tk">${esc(c.t || "")}</span>${esc(c.sec || "")}</span></td><td>${hchips(c.c, min)}</td></tr>`).join("")}</tbody></table></div>`
      : `<p class="meta">None at this size.</p>`}
    <p class="meta">${pass.length - any.length} of the ${pass.length} are in none of these filings.</p>
    ${hinvestors()}`;
  hbind(viewHolders);
}


function overHolders(run){
  const H = HOLD(), min = Number(UI.hmin ?? "0.01"), on = {};
  run.forEach(k => D.screens[k].live.companies.forEach(c => { if (c.rank) (on[c.c] = on[c.c] || {co: c, lists: []}).lists.push([k, c.rank]); }));
  const all = Object.values(on), held = all.filter(x => holdersOf(x.co.c).length);
  const rows = held.filter(x => holdersOf(x.co.c).some(h => h[1] >= min)).sort((a, b) => holdersOf(b.co.c)[0][1] - holdersOf(a.co.c)[0][1]);
  return `<h2>Companies on the lists that the top investors hold</h2>
    <p class="meta">${held.length} of the ${all.length} companies that pass at least one screen today are in the latest 13F filing of at least one of the ${H.investors.filter(v => v.period).length} roster investors whose filing could be read. The weight is the position's share of that investor's filed book of US shares.</p>
    ${hseg()}
    ${rows.length ? `<div class="tablewrap"><table class="picks fil"><thead><tr><th>Company</th><th>On the list of (rank)</th><th>Held by, and how much of the book</th></tr></thead><tbody>${
      rows.map(x => `<tr><td class="co"><b>${esc(cname(x.co.n))}</b><span class="sub"><span class="tk">${esc(x.co.t || "")}</span>${esc(x.co.sec || "")}</span></td><td>${x.lists.map(([k, r]) => `${esc(D.screens[k].label)} (${r})`).join(", ")}</td><td>${hchips(x.co.c, min)}</td></tr>`).join("")}</tbody></table></div>` : `<p class="meta">None at this size.</p>`}
    ${hinvestors()}`;
}

function viewOverview(){
  const run = RUN(), off = D.order.filter(k => D.screens[k] && !D.screens[k].live);
  const any = run.length ? D.screens[run[0]].live : null, anyF = run.some(hasFilings);   // the filings column shows only once a comparison exists
  const rows = run.map(k => { const s = D.screens[k], L = s.live, nf = ((s.record || {}).formations || []).length, F = hasFilings(k) ? D.filings[k] : null;
    const held = F ? Object.values(F.held_today || {}).filter(w => w > 0).length : 0, c = F && F.catch;
    const cr = !c ? `<span class="muted">n/a</span>` : c.rate != null ? `${pc(c.rate, 0)} <span class="muted">of ${c.inside}</span>` : `${c.passed} of ${c.inside} <span class="muted">(too few for a rate)</span>`;
    return `<tr class="row" data-s="${k}" tabindex="0"><td class="co"><b>${esc(s.label)}</b><span class="sub">${esc(s.sub)}</span></td>
      <td class="what">${esc(s.one_line)}</td><td class="num">${L.rules.length}</td>
      <td class="num"><b>${L.n_pass}</b> <span class="muted">of ${Number(L.n_eligible).toLocaleString("en-US")}</span></td>
      <td>${nf ? `${nf} list${nf > 1 ? "s" : ""} formed` : `first list ${dt(L.first_formation)}`}</td>${anyF ? `<td class="num">${F ? `${held} <span class="muted">of ${L.n_pass}</span>` : `<span class="muted">n/a</span>`}</td><td class="num">${cr}</td>` : ""}</tr>`; }).join("");
  const offRows = off.map(k => { const s = D.screens[k]; return `<li><b>${esc(s.label)}</b> <span class="muted">${esc(s.sub || "")}</span>: ${esc(s.pending ? s.pending.text : "defined, not running yet.")}</li>`; }).join("");
  $("#app").innerHTML = `<div class="headrow"><div><h1>All screens</h1>
    <p class="lede">Each screen lists the companies that fit what one investor both says he looks for and has actually bought. The lists are paper portfolios for study: nothing here is shown to beat the market.</p></div>
    <span class="status"><i aria-hidden="true">!</i>${esc(D.about.status)}</span></div>
    <p class="meta">${any ? `Company figures from the scan of ${dt(any.scan)}, prices of ${dt(any.price_day)}.` : ""} A list is formed at each quarter-end and held, equal weight, to the next.${anyF ? " The last two columns come from each investor's own quarterly 13F filings." : ""}</p>
    <div class="tablewrap ovw"><table class="picks over"><thead><tr><th>Screen</th><th>What it looks for</th><th>Rules</th><th>Pass today</th><th>Paper list</th>${anyF ? "<th>Passers in the 13F</th><th>New buys that passed</th>" : ""}</tr></thead><tbody>${rows}</tbody></table></div>
    ${offRows ? `<h2>Defined, not running</h2><ul class="offlist">${offRows}</ul>` : ""}
    ${HOLD() ? overHolders(run) : ""}`;
  if (HOLD()) hbind(viewOverview);
  document.querySelectorAll(".over tr.row").forEach(tr => { const go = () => { location.hash = "#" + rt("picks", tr.dataset.s); };
    tr.onclick = go; tr.onkeydown = e => { if (e.key === "Enter") go(); }; });
}

function fmark(r){
  if (!r.c) return `<span class="cell na">not a company of the US panel</span>`;
  if (!r.inside) return `<span class="cell na">outside this screen's stock set</span>`;
  if (r.pass) return `<span class="cell"><span class="ic" aria-hidden="true">✓</span>passed every rule</span>`;
  return `<span class="cell no"><span class="ic" aria-hidden="true">✕</span>failed ${esc((r.fails || []).map(id => ruleOf(id).title).join(", "))}</span>`;
}
const fco = r => `<td class="co"><b>${esc(cname(r.n || r.t || "?"))}</b><span class="sub">${r.t ? `<span class="tk">${esc(r.t)}</span>` : ""}${esc(r.sector || "")}</span></td>`;
const fret = x => x.held ? `<span class="muted">held back</span>` : x.ret == null ? `<span class="muted">n/a</span>` : spc(x.ret);

function viewFilings(){
  const s = scr(), L = s.live, F = D.filings[S];
  const head = `${header()}<h1>${esc(F.investor)}: 13F filings against this screen</h1>`;
  const notice = (D.notice || {}).filings ? `<div class="card pad pending"><h3>Read with care</h3><p>${esc(D.notice.filings)}</p></div>` : "";
  const limits = `<h2>What these filings cannot show</h2><ul class="offlist">${(F.limits || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul>`;
  if (!F.latest){
    $("#app").innerHTML = `${head}<p class="lede">No filing could be read yet.</p></div>${statusChip()}</div>${limits}`;
    return;
  }
  const pass = L.companies.filter(c => c.rank).sort((a, b) => a.rank - b.rank);
  const held = pass.filter(c => (F.held_today || {})[c.c] > 0);
  const c = F.catch || {}, ch = F.changes, nq = (c.quarters || []).length;
  const tiles = `<div class="tiles card">
    <div class="tile"><div class="k">Passers held</div><div class="v">${held.length} of ${pass.length}</div><div class="c">companies on today's list that are in the latest filing</div></div>
    <div class="tile"><div class="k">New buys, last ${nq} quarters</div><div class="v">${c.purchases ?? 0}</div><div class="c">new positions of 1% of the book or more</div></div>
    <div class="tile"><div class="k">Of those, passed this screen</div><div class="v">${c.passed ?? 0} of ${c.inside ?? 0}</div><div class="c">${c.rate != null ? `${pc(c.rate, 0)}; by chance ${pc(c.chance, 0)}` : `too few for a rate (it needs ${c.min})`}${c.outside ? `; ${c.outside} more were outside the stock set` : ""}</div></div>
    <div class="tile"><div class="k">Latest quarter</div><div class="v">${ch ? `${ch.new.length} new` : "n/a"}</div><div class="c">${ch ? `${ch.added.length} added, ${ch.cut.length} cut, ${ch.sold.length} sold` : "no quarter before it to compare"}</div></div></div>`;
  const heldT = held.length ? `<div class="tablewrap"><table class="picks fil"><thead><tr><th class="num">Rank on the list</th><th>Company</th><th class="num">Weight in the filed book</th></tr></thead><tbody>${
      held.map(x => `<tr><td class="num">${x.rank}</td><td class="co"><b>${esc(cname(x.n))}</b><span class="sub"><span class="tk">${esc(x.t || "")}</span>${esc(x.sec || "")}</span></td><td class="num">${pc(F.held_today[x.c], 1)}</td></tr>`).join("")}</tbody></table></div>`
    : `<p class="meta">None of the ${pass.length} companies that pass today is in the latest filing.</p>`;
  const buys = (F.purchases || []).slice().sort((a, b) => a.q < b.q ? 1 : a.q > b.q ? -1 : (b.weight || 0) - (a.weight || 0));
  const buysT = buys.length ? `<div class="tablewrap"><table class="picks fil"><thead><tr><th>Quarter</th><th>Company</th><th class="num">Weight</th><th>On this screen just before the purchase</th></tr></thead><tbody>${
      buys.map(r => `<tr><td>${dt(r.q)}<span class="sub2">filed ${dt(r.filed)}</span></td>${fco(r)}<td class="num">${pc(r.weight, 1)}</td><td>${fmark(r)}</td></tr>`).join("")}</tbody></table></div>`
    : `<p class="meta">No new position of 1% or more in these quarters.</p>`;
  const G = [["new", "New"], ["added", "Added"], ["cut", "Cut"], ["sold", "Sold"]];
  if (!UI.chg || !ch || !ch[UI.chg]) UI.chg = "new";
  const rowsC = ch ? ch[UI.chg] : [], capC = UI.chgAll ? rowsC.length : 25;
  const chgT = !ch ? "" : `<h2>What changed in the latest quarter</h2>
    <p class="meta">The quarter to ${dt(ch.period)} against the quarter to ${dt(ch.against)}. "Added" means at least 20% more shares; a share split can look like an addition or a cut. The last column is the screen as it stood on ${dt(ch.scan)}, before the quarter began.</p>
    <div class="tools"><div class="seg" role="group" aria-label="Kind of change">${G.map(([k, t]) => `<button data-g="${k}" aria-pressed="${k === UI.chg}">${t} (${ch[k].length})</button>`).join("")}</div></div>
    ${rowsC.length ? `<div class="tablewrap"><table class="picks fil"><thead><tr><th>Company</th><th class="num">${UI.chg === "sold" ? "Weight before" : "Weight"}</th><th class="num">Shares</th><th>On this screen before the quarter</th></tr></thead><tbody>${
      rowsC.slice(0, capC).map(r => `<tr>${fco(r)}<td class="num">${pc(r.weight, 1)}</td><td class="num">${UI.chg === "new" ? "new" : UI.chg === "sold" ? "sold" : r.shares_change == null ? "n/a" : r.shares_change >= 10 ? `${Math.round(r.shares_change)} times as many` : spc(r.shares_change - 1, 0)}</td><td>${fmark(r)}</td></tr>`).join("")}</tbody></table></div>
      ${rowsC.length > capC ? `<p class="meta"><button class="showall" id="chgAll">Show all ${rowsC.length}</button></p>` : ""}` : `<p class="meta">None.</p>`}`;
  const LS = F.lists || {}, per = x => `${dt(x.from)} to ${x.to ? dt(x.to) : (x.through ? dt(x.through) + " (so far)" : "now")}`;
  const O = {}; (LS.O || []).forEach(x => { O[x.from] = x; });
  const listS = (LS.S || []).length ? `<div class="tablewrap"><table class="picks fil"><thead><tr><th>Period</th><th class="num">The screen's list</th><th class="num">Return</th><th class="num">Of those, in the filing</th><th class="num">Return</th></tr></thead><tbody>${
      LS.S.map(x => { const o = O[x.from]; return `<tr><td>${per(x)}</td><td class="num">${x.n}</td><td class="num">${fret(x)}</td><td class="num">${o ? o.n : "n/a"}</td><td class="num">${o && o.n ? fret(o) : `<span class="muted">n/a</span>`}</td></tr>`; }).join("")}</tbody></table></div>` : "";
  const listB = (LS.B || []).length ? `<div class="tablewrap"><table class="picks fil"><thead><tr><th>Filing for the quarter to</th><th>Held from</th><th>To</th><th class="num">New buys</th><th class="num">Return</th></tr></thead><tbody>${
      LS.B.map(x => `<tr><td>${dt(x.filing)}<span class="sub2">filed ${dt(x.filed)}</span></td><td>${x.from ? dt(x.from) : "n/a"}</td><td>${x.through ? dt(x.through) : "not yet"}</td><td class="num">${x.n}</td><td class="num">${x.n ? fret(x) : `<span class="muted">n/a</span>`}</td></tr>`).join("")}</tbody></table></div>` : "";
  $("#app").innerHTML = `${head}
    <p class="lede">The latest filing covers the quarter to ${dt(F.latest.period)} and was filed on ${dt(F.latest.filed)}: ${F.book.positions} positions worth ${money(F.book.value)}.</p></div>${statusChip()}</div>${notice}
    <p class="meta">${F.book.matched_share == null ? "" : `${pc(F.book.matched_share, 0)} of the book by value is matched to a company; ${pc(F.book.panel_share, 0)} is in the screens' company panel.`} This page describes; it does not test the screen.</p>
    ${tiles}
    <h2>Companies on today's list that are in the latest filing</h2>${heldT}
    <h2>New positions, quarter by quarter</h2>
    <p class="meta">Each new position of 1% of the book or more, and whether the company passed this screen at the quarter-end before it was bought.</p>${buysT}
    ${chgT}
    ${(LS.B || []).length || (LS.O || []).length ? `<h2>Three paper lists side by side</h2>
    <p class="meta">Equal weight, before trading costs; past periods are a replay, not a record. A list of one or two companies says very little. ${S === (((D.feed || {}).holds || [])[0] || {}).screen ? "Returns of this screen's lists after 31 Dec 2026 are held back until the new desk system's first scan is sealed." : ""}</p>
    ${listS}
    <h3 class="sub3">The new buys of each filing, held from its filing day to the next filing's</h3>${listB}`
    : `<h2>Paper lists from the filings</h2><p class="meta">Two further paper lists (the new buys of each filing; the screen's picks that are in the filing) will be shown here once their code has been corrected and checked again.</p>`}
    ${limits}`;
  document.querySelectorAll(".seg button[data-g]").forEach(b => b.onclick = () => { UI.chg = b.dataset.g; UI.chgAll = false; const y = scrollY; viewFilings(); scrollTo(0, y); });
  const m = $("#chgAll"); if (m) m.onclick = () => { UI.chgAll = true; const y = scrollY; viewFilings(); scrollTo(0, y); };
}

function route(){
  const m = location.hash.replace(/^#/, "").match(/^([a-z]+)-(.+)$/);
  const key = m ? m[2].replace(/-/g, "_") : null;
  if (!m || !D.screens[key] || !D.screens[key].live) { S = null; V = "overview"; }
  else { S = key; V = VIEWS.some(v => v[0] === m[1]) ? m[1] : "picks"; if ((V === "filings" && !hasFilings(S)) || (V === "holders" && !HOLD())) V = "picks"; }
  document.querySelectorAll(".screens button").forEach(b => b.setAttribute("aria-selected", b.dataset.s === (S || "")));
  $(".views").innerHTML = S ? VIEWS.filter(([k]) => (k !== "filings" || hasFilings(S)) && (k !== "holders" || HOLD())).map(([k, t]) => `<a href="#${rt(k)}" ${k === V ? 'aria-current="page"' : ""}>${t}</a>`).join("") : "";
  $(".views").hidden = !S;
  hideTip();
  if (V === "overview") viewOverview(); else if (V === "criteria") viewCriteria(); else if (V === "record") viewRecord(); else if (V === "filings") viewFilings(); else if (V === "holders") viewHolders(); else viewPicks();
}
async function start(){
  const r = await fetch("payload.json");
  if (!r.ok) throw new Error("payload " + r.status);
  D = await r.json();
  $("#shell").hidden = false;
  $(".screens").innerHTML = `<button data-s="" role="tab"><b>Overview</b><span>all screens</span></button>` +
    RUN().map(k => `<button data-s="${k}" role="tab"><b>${esc(D.screens[k].label)}</b><span>${esc(D.screens[k].sub)}</span></button>`).join("");
  document.querySelectorAll(".screens button").forEach(b => b.onclick = () => { UI.q = ""; UI.open = null; UI.mode = "pass"; UI.show = 60; UI.form = "broad";
    location.hash = b.dataset.s ? "#" + rt(V === "overview" ? "picks" : V, b.dataset.s) : "#overview"; });
  $("#foot").textContent = `Updated ${D.updated}. Company figures from SEC filings (as filed), prices via Massive, 10-year Treasury yield from FRED, holdings from the SEC's 13F filings. ${D.version}${D.feed ? ", " + D.feed.version : ""}. Paper screens for research; not investment advice.`;
  addEventListener("hashchange", () => { UI.open = null; route(); scrollTo(0, 0); }); route();
  let rw = innerWidth, rt0 = 0;
  addEventListener("resize", () => { clearTimeout(rt0); rt0 = setTimeout(() => { if (innerWidth !== rw) { rw = innerWidth; if (V === "record") viewRecord(); } }, 150); });
}
start().catch(e => { $("#shell").hidden = false; $("#app").innerHTML = `<p class="muted">The data could not be loaded (${esc(e.message)}).</p>`; });

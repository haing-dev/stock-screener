/* Investor screens: static front end. Reads data/data.bin (gzip'd JSON, AES-GCM, key from the password by
   PBKDF2-SHA256), built by screens/run.py + screens/site.py. Nothing leaves the browser.
   Routes: #/<screen>/<view>   screen = kan | nyg   view = picks (default) | criteria | record */
"use strict";
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const store = {get(k){ try { return localStorage.getItem(k); } catch(e){ return null; } },
  set(k,v){ try { localStorage.setItem(k, v); } catch(e){} }, del(k){ try { localStorage.removeItem(k); } catch(e){} }};
let D = null, S = "kan", V = "picks", KEY = null, INFO = null;
const UI = {mode: "pass", q: "", show: 60, open: null, form: "broad", order: "rank"};

/* ---------------------------------------------------------------- formats */
const MINUS = "−";
const pc = (v, d = 1) => v == null ? "n/a" : `${v < 0 ? MINUS : ""}${Math.abs(v * 100).toFixed(d)}%`;
const spc = (v, d = 1) => v == null ? "n/a" : `${v < 0 ? MINUS : "+"}${Math.abs(v * 100).toFixed(d)}%`;
const pts = (v, d = 1) => v == null ? "n/a" : `${v < 0 ? MINUS : "+"}${Math.abs(v * 100).toFixed(d)} pts`;
const money = v => v == null ? "n/a" : v >= 1e12 ? `$${(v / 1e12).toFixed(2)}T` : v >= 1e10 ? `$${(v / 1e9).toFixed(0)}B` : v >= 1e9 ? `$${(v / 1e9).toFixed(1)}B` : `$${(v / 1e6).toFixed(0)}M`;
const MON = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const dt = s => { if (!s) return "n/a"; const [y, m, d] = s.slice(0, 10).split("-").map(Number); return `${d} ${MON[m - 1]} ${y}`; };
const ord = n => { const s = ["th","st","nd","rd"], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); };
const cname = s => String(s || "").replace(/\s*\/[A-Z]{2,}\/?\s*$/, "").replace(/\b([A-Z])([A-Z&'.]+)\b/g, (m, a, b) => m.length <= 3 ? m : a + b.toLowerCase());
const scr = () => D.screens[S];

/* ---------------------------------------------------------------- crypto (the scheme of the triage site) */
const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const toB64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf)));
async function gunzipJSON(buf){ const s = new Blob([buf]).stream().pipeThrough(new DecompressionStream("gzip")); return JSON.parse(await new Response(s).text()); }
async function deriveKey(pw){ const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveKey"]);
  return crypto.subtle.deriveKey({name:"PBKDF2", salt:b64(INFO.salt), iterations:INFO.iter, hash:"SHA-256"}, k, {name:"AES-GCM", length:256}, true, ["decrypt"]); }
async function openBlob(buf){ if (INFO.plain) return gunzipJSON(buf); const u = new Uint8Array(buf);
  return gunzipJSON(await crypto.subtle.decrypt({name:"AES-GCM", iv:u.slice(0, 12)}, KEY, u.slice(12))); }
async function tryKey(k){ KEY = k; try { const c = await openBlob(b64(INFO.check).buffer); return !!(c && c.ok); } catch(e){ return false; } }

/* ---------------------------------------------------------------- tooltip */
const tip = $("#tip");
function showTip(e, html){ tip.innerHTML = html; tip.hidden = false;
  const x = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8), y = Math.max(8, e.clientY - tip.offsetHeight - 12);
  tip.style.left = Math.max(8, x) + "px"; tip.style.top = y + "px"; }
const hideTip = () => { tip.hidden = true; };

/* ---------------------------------------------------------------- the rule columns of the live screen */
const COLS = {
  B1: {h: "Record", s: "years", v: c => c.yrs ? `${c.yrs} yrs` : "n/a"},
  B2: {h: "Loss years", s: "last 10", v: c => c.loss == null ? "n/a" : String(c.loss)},
  B3: {h: "Growth a year", s: "sales / EPS, 5 yrs", v: c => (c.g_rev == null && c.g_eps == null) ? "n/a" : `${spc(c.g_rev, 0)} / ${spc(c.g_eps, 0)}`},
  B5: {h: "Margin", s: "change, 5 yrs", v: c => pts(c.d_opm)},
  B6: {h: "Capital spend", s: "share of sales", v: c => pc(c.capex)},
  P1: {h: "Cash yield", s: "gap to 10-yr bond", v: c => c.fcfy == null ? "n/a" : `${pc(c.fcfy)} (${spc(c.gap).replace("%", "")})`},
  AX: {h: "Industry", s: "he stays out of some", v: c => ok(c, "AX") ? "Allowed" : (c.ex || "Avoided")},
  A5: {h: "Acquisitions", s: "share of cash, 3 yrs", v: c => c.acq == null ? "n/a" : pc(c.acq, 0)},
};
const ok = (c, id) => c.f[scr().live.rules.indexOf(id)] === "1";
const fails = c => scr().live.rules.filter(id => !ok(c, id));
const ruleOf = id => scr().rules.find(r => r.id === id) || {title: id, plain: ""};
function sentence(c, id){
  const L = scr().live, M = L.medians;
  switch (id){
    case "B1": return !c.fy ? "No usable accounts were found in its filings." : c.yrs >= 10 ? `${c.yrs} straight years of reported sales and profit (10 needed).` : `${c.yrs} straight year${c.yrs === 1 ? "" : "s"} of reported sales and profit; 10 are needed.`;
    case "B2": return c.loss == null ? "Fewer than 10 years of profit figures." : c.loss === 0 ? "No loss-making year in the last 10." : `${c.loss} loss-making year${c.loss === 1 ? "" : "s"} in the last 10.`;
    case "B3": return (c.g_rev == null || c.g_eps == null) ? `Five-year growth cannot be measured on both lines (sales ${spc(c.g_rev)}, earnings per share ${spc(c.g_eps)}).`
      : `Sales grew ${pc(c.g_rev)} a year over five years (typical company ${pc(M.g_rev)}); earnings per share ${pc(c.g_eps)} (typical ${pc(M.g_eps)}). Both must beat the typical company.`;
    case "B5": return c.d_opm == null ? "Operating margin five years ago is not available." : `Operating margin is ${pts(c.d_opm)} against five years ago.`;
    case "B6": return c.capex == null ? "Capital spending is not reported in a usable form." : `Capital spending is ${pc(c.capex)} of sales (typical company ${pc(M.capex)}).`;
    case "P1": return c.fcfy == null ? "Free cash flow or market value is missing." : `Free cash flow after share-based pay is ${pc(c.fcfy)} of market value; the 10-year Treasury yields ${pc(L.y10, 2)}. Gap ${pts(c.gap)}.`;
    case "AX": return ok(c, "AX") ? `${c.sec}: not an industry he avoids.` : `${c.ex}: an industry he stays out of.`;
    case "A5": return c.acq == null || c.acq_prev == null ? "Acquisition spending cannot be measured over both three-year periods." : `Acquisitions took ${pc(c.acq, 0)} of operating cash in the last three years and ${pc(c.acq_prev, 0)} in the three before.`;
  }
  return "";
}

/* ---------------------------------------------------------------- views */
function header(){
  const s = scr();
  return `<div class="headrow"><div><p class="muted" style="margin:0 0 4px;font-size:13.5px">${esc(s.from)}</p>`;
}
function statusChip(){ return `<a class="status" href="#/${S}/record"><i aria-hidden="true">!</i>${esc(D.about.status)}</a>`; }

function viewPicks(){
  const s = scr(), L = s.live;
  if (!L){
    $("#app").innerHTML = `${header()}<h1>${esc(s.label)}: ${esc(s.sub)}</h1><p class="lede">${esc(s.one_line)}</p></div>${statusChip()}</div>
      <div class="card pad pending"><h3>${esc(s.pending ? s.pending.title : "No picks yet")}</h3><p>${esc(s.pending ? s.pending.text : "The first run has not finished.")}</p></div>
      <p class="meta">The rules are on the <a href="#/${S}/criteria">Criteria</a> page and the back-test on <a href="#/${S}/record">Track record</a>.</p>`;
    return;
  }
  const all = L.companies, pass = all.filter(c => c.rank).sort((a, b) => a.rank - b.rank);
  const near = all.filter(c => !c.house && !c.rank && fails(c).length === 1).sort((a, b) => (b.q ?? -1) - (a.q ?? -1));
  const q = UI.q.trim().toLowerCase();
  let rows = q ? all.filter(c => (c.t || "").toLowerCase().startsWith(q) || (c.n || "").toLowerCase().includes(q))
    : UI.mode === "pass" ? pass : UI.mode === "near" ? near : all;
  if (UI.order === "mc") rows = [...rows].sort((a, b) => b.mc - a.mc);
  else if (UI.order === "gap") rows = [...rows].sort((a, b) => (b.gap ?? -9) - (a.gap ?? -9));
  else if (UI.order === "q") rows = [...rows].sort((a, b) => (b.q ?? -1) - (a.q ?? -1));
  const ch = s.record && s.record.changes;
  const chg = ch ? `<p class="changes">Since ${dt(ch.since)}: ${ch.new.length ? `<b>new</b> ${ch.new.map(esc).join(", ")}` : "no new names"}; ${ch.dropped.length ? `<b>dropped</b> ${ch.dropped.map(esc).join(", ")}` : "none dropped"}.</p>` : "";
  const ids = L.rules;
  const hs = id => id === "P1" ? "" : "hs";
  const head = `<thead><tr class="hs"><th class="grp"></th><th class="grp"></th><th class="grp"></th><th class="grp" colspan="5">Business</th><th class="grp">Price</th><th class="grp" colspan="2">Avoid</th><th class="grp"></th></tr>
    <tr><th>#</th><th>Company</th><th class="hs">Market value</th>${ids.map(id => `<th class="${hs(id)}" title="${esc(ruleOf(id).plain)}">${esc(COLS[id].h)}<small>${esc(COLS[id].s) || "&nbsp;"}</small></th>`).join("")}<th class="hs" title="Growth, margin gain and capital-lightness against all large companies">Quality<small>vs all companies</small></th></tr></thead>`;
  const body = rows.slice(0, UI.show).map(c => {
    const fl = fails(c);
    const tag = c.rank ? (c.rank <= 10 ? `<span class="top10" title="Among the ten the 10-stock version would hold">Top 10</span>` : "")
      : c.house ? `<span class="outside">Outside the screen: ${esc(c.ex || "industry")}</span>`
      : fl.length <= 2 ? fl.map(id => `<span class="miss">Misses: ${esc(ruleOf(id).title.toLowerCase())}</span>`).join(" ") : `<span class="miss">Misses ${fl.length} rules</span>`;
    const cells = ids.map(id => { const v = COLS[id].v(c), good = ok(c, id);
      return `<td class="${hs(id)}"><span class="cell ${good ? "" : v === "n/a" ? "no na" : "no"}"><span class="ic" aria-hidden="true">${good ? "✓" : "✕"}</span><span>${esc(v)}</span><span class="sr" hidden>${good ? "passes" : "fails"}</span></span></td>`; }).join("");
    const main = `<tr class="row" data-c="${esc(c.c)}" tabindex="0" aria-expanded="${UI.open === c.c}"><td class="rk">${c.rank || ""}</td>
      <td class="co"><b>${esc(cname(c.n))}${c.rank ? tag : ""}</b><span class="sub"><span class="tk">${esc(c.t || "")}</span>${esc(c.sec)}</span>${c.rank ? "" : `<div>${tag}</div>`}</td>
      <td class="hs">${money(c.mc)}</td>${cells}<td class="hs">${c.q == null ? `<span class="cell na">n/a</span>` : `<span class="qbar"><i style="width:${Math.round(c.q * 100)}%"></i></span>${Math.round(c.q * 100)}`}</td></tr>`;
    return main + (UI.open === c.c ? detailRow(c, ids.length + 4) : "");
  }).join("");
  $("#app").innerHTML = `${header()}<h1>${pass.length} ${pass.length === 1 ? "company passes" : "companies pass"} all ${ids.length} rules today</h1>
    <p class="lede">${esc(s.one_line)}</p></div>${statusChip()}</div>
    <p class="meta">Out of the ${L.n_eligible.toLocaleString("en-US")} largest US companies outside banking, insurance, property and biotech. Prices to ${dt(L.price_day)}; accounts as filed up to about ${dt(L.scan)}; 10-year Treasury ${pc(L.y10, 2)} (${dt(L.y10_day)}).</p>${chg}
    <div class="tools">
      <div class="seg" role="group" aria-label="Which companies">
        <button data-mode="pass" aria-pressed="${!q && UI.mode === "pass"}">Pass all rules (${pass.length})</button>
        <button data-mode="near" aria-pressed="${!q && UI.mode === "near"}">Miss by one (${near.length})</button>
        <button data-mode="all" aria-pressed="${!q && UI.mode === "all"}">Every company (${all.length.toLocaleString("en-US")})</button>
      </div>
      <input type="search" id="q" placeholder="Why isn't a company on the list? Type a name or ticker" value="${esc(UI.q)}" aria-label="Find a company">
      <label class="muted" style="font-size:13.5px">Order <select id="order">
        <option value="rank" ${UI.order === "rank" ? "selected" : ""}>${UI.mode === "pass" && !q ? "list rank" : "default"}</option>
        <option value="mc" ${UI.order === "mc" ? "selected" : ""}>market value</option>
        <option value="gap" ${UI.order === "gap" ? "selected" : ""}>cash-yield gap</option>
        <option value="q" ${UI.order === "q" ? "selected" : ""}>quality</option></select></label>
    </div>
    <div class="tablewrap">${rows.length ? `<table class="picks">${head}<tbody>${body}</tbody></table>` : `<p class="empty">${q ? `No company among the ${all.length.toLocaleString("en-US")} the screen holds matches "${esc(UI.q)}". Smaller companies, foreign filers and most banks, insurers and property companies are not in its data.` : "No company passes every rule today."}</p>`}</div>
    ${rows.length > UI.show ? `<div class="more"><button id="more">Show ${Math.min(60, rows.length - UI.show)} more</button><span>${UI.show} of ${rows.length}</span></div>` : ""}
    <p class="small">Select a row to see each rule with its numbers. ${esc(s.ranking)} Industries come from SEC industry codes, which class a few companies differently from the back-test. The size cut-off is set by count, about where the 1,500th-largest US company falls. This is a paper screen, not advice.</p>`;
  $("#app").querySelectorAll(".seg button").forEach(b => b.onclick = () => { UI.mode = b.dataset.mode; UI.q = ""; UI.show = 60; UI.open = null; UI.order = "rank"; viewPicks(); });
  const qi = $("#q");
  qi.oninput = () => { UI.q = qi.value; UI.show = 60; UI.open = null; viewPicks(); const n = $("#q"); n.focus(); n.setSelectionRange(n.value.length, n.value.length); };
  $("#order").onchange = e => { UI.order = e.target.value; viewPicks(); };
  const more = $("#more"); if (more) more.onclick = () => { UI.show += 60; viewPicks(); };
  $("#app").querySelectorAll("tr.row").forEach(tr => { const go = () => { UI.open = UI.open === tr.dataset.c ? null : tr.dataset.c; viewPicks(); };
    tr.onclick = go; tr.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } }; });
}
function detailRow(c, span){
  const ids = scr().live.rules;
  const items = ids.map(id => { const good = ok(c, id);
    return `<div class="${good ? "ok" : "no"}"><span class="ic" aria-hidden="true">${good ? "✓" : "✕"}</span><span><b>${esc(ruleOf(id).title)}</b><p>${esc(sentence(c, id))}</p></span></div>`; }).join("");
  const verdict = c.rank ? `Passes all ${ids.length} rules. Ranked ${ord(c.rank)} on the list.` : c.house ? `Outside the screen's universe (${esc(c.ex || "industry")}). The rules below are shown for reference.`
    : `Fails ${fails(c).length} of ${ids.length} rules.`;
  const notes = (c.notes || []).length ? `<p class="dnote">Data notes: ${c.notes.map(esc).join("; ")}.</p>` : "";
  return `<tr class="detail"><td colspan="${span}"><div class="in"><p style="margin:0 0 12px"><b>${esc(cname(c.n))}</b> (${esc(c.t || "")}). ${verdict}</p><div class="why">${items}</div>
    <p class="dnote">Market value ${money(c.mc)}; share price $${c.px}. Latest fiscal year in the accounts: ${c.fy ? dt(c.fy) : "none"}. <a href="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=${encodeURIComponent(c.c)}&type=10-K" target="_blank" rel="noopener noreferrer">Filings at the SEC</a></p>${notes}</div></td></tr>`;
}

function viewCriteria(){
  const s = scr(), L = s.live;
  const groups = [...new Set(s.rules.map(r => r.group))];
  const rules = s.rules.map(r => {
    const n = L && L.rule_pass ? L.rule_pass[r.id] : null;
    const today = n == null ? "" : `<div class="today">Today ${n.toLocaleString("en-US")} of ${L.n_eligible.toLocaleString("en-US")} companies pass this rule<span class="bar"><i style="width:${Math.round(100 * n / L.n_eligible)}%"></i></span></div>`;
    return `<div class="rule"><div class="t"><small>${esc(r.group)}</small><h3>${esc(r.title)}</h3></div>
      <div><p>${esc(r.plain)}</p><p class="why2">${esc(r.why)}</p></div>
      <div class="n"><b>${esc(r.number)}</b><span class="src">${r.source === "his words" ? "The number is his" : "The number is our reading"}</span>${today}</div></div>`; }).join("");
  $("#app").innerHTML = `${header()}<h1>What this screen looks for</h1><p class="lede">${esc(s.one_line)}</p></div>${statusChip()}</div>
    <p class="meta">${esc(s.universe)} A company must pass every rule. A figure that cannot be measured counts as a fail.</p>
    <h2>The ${s.rules.length} rules</h2><div class="card rules">${rules}</div>
    <div class="two">
      <div><h2>How the list is ordered and held</h2><div class="prose"><p>${esc(s.ranking)}</p><p>${esc(s.form)}</p></div></div>
      <div><h2>What the screen cannot see</h2><div class="prose"><p>${esc(s.blind_note)}</p></div><ul>${s.blind.map(b => `<li>${esc(b)}</li>`).join("")}</ul>
        <p class="small">${s.labels.map(esc).join(". ")}.</p></div>
    </div>`;
}

/* ---------------------------------------------------------------- track record */
const SER = [["s1", "This screen"], ["s2", "US market"], ["s3", "Similar stocks"], ["s4", "Plain quant portfolio"]];
function growth(h, form){
  const keys = [form, "mkt", "secm", "book"], yrs = h.years;
  return keys.map((k, i) => { const y = h.series[k].y, v = [100]; y.forEach(r => v.push(v[v.length - 1] * (1 + r))); return {k, cls: SER[i][0], name: i === 0 ? (form === "inv" ? `This screen, ${h.N} stocks` : "This screen, all passers") : SER[i][1], v, y}; });
}
function chartSVG(h, form, W){
  const slim = W < 620, G = growth(h, form), n = h.years.length, H = slim ? 300 : 380, ml = slim ? 36 : 46, mr = slim ? 42 : 178, mt = 14, mb = 30, gapY = slim ? 15 : 30;
  const max = Math.max(...G.flatMap(g => g.v)), step = max > 800 ? 250 : max > 400 ? 100 : 50, top = Math.ceil(max / step) * step;
  const x = i => ml + (W - ml - mr) * i / n, y = v => mt + (H - mt - mb) * (1 - v / top);
  let g = "";
  for (let t = 0; t <= top; t += step) g += `<line class="${t ? "grid" : "axis"}" x1="${ml}" x2="${W - mr}" y1="${y(t)}" y2="${y(t)}"/><text x="${ml - 8}" y="${y(t) + 4}" text-anchor="end">${t}</text>`;
  h.years.forEach((yr, i) => { if (slim ? i % 4 === 3 : (i % 2 === 1 || i === n - 1)) g += `<text x="${x(i + 1)}" y="${H - 8}" text-anchor="middle">${yr}</text>`; });
  g += `<text x="${x(0)}" y="${H - 8}" text-anchor="middle">start</text>`;
  const ends = G.map(s => ({s, y: y(s.v[n])})).sort((a, b) => a.y - b.y);
  for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < gapY) ends[i].y = ends[i - 1].y + gapY;
  const over = ends[ends.length - 1].y - (H - mb - 4); if (over > 0) ends.forEach(e => e.y -= over);
  [...G].reverse().forEach(s => { g += `<path d="${s.v.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("")}" fill="none" stroke="var(--${s.cls})" stroke-width="${s.cls === "s1" ? 3 : 2}" stroke-linejoin="round" stroke-linecap="round"/>`; });
  G.forEach(s => { g += `<circle cx="${x(n)}" cy="${y(s.v[n])}" r="4.5" fill="var(--${s.cls})" stroke="var(--card)" stroke-width="2"/>`; });
  ends.forEach(e => { g += slim ? `<text class="endv" x="${x(n) + 9}" y="${e.y + 4}">${Math.round(e.s.v[n])}</text>`
    : `<line x1="${x(n) + 6}" x2="${x(n) + 14}" y1="${y(e.s.v[n])}" y2="${e.y - 4}" stroke="var(--line2)"/><text class="endv" x="${x(n) + 18}" y="${e.y - 2}">${Math.round(e.s.v[n])}</text><text x="${x(n) + 18}" y="${e.y + 12}">${esc(e.s.name)}</text>`; });
  g += `<line class="cross" id="cross" y1="${mt}" y2="${H - mb}" x1="0" x2="0" style="display:none"/><rect id="hit" x="${ml}" y="${mt}" width="${W - ml - mr}" height="${H - mt - mb}" fill="transparent"/>`;
  return {svg: `<svg class="chart" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Value of 100 invested at the start of ${h.years[0]}, by year, for the screen, the market, similar stocks and a plain quant portfolio">${g}</svg>`, G, x, n, ml, mr, W};
}
function intervalSVG(rows, lo, hi){
  /* dot and likely range (plus or minus two standard errors) on a shared scale with a zero line */
  const W = 320, x = v => 8 + (W - 16) * (v - lo) / (hi - lo);
  return rows.map(r => `<div class="lab"><span>${esc(r.label)}</span><b>${spc(r.v)} a year</b></div>
    <svg viewBox="0 0 ${W} 18" class="chart" role="img" aria-label="${esc(r.label)}: ${spc(r.v)} a year, likely range ${spc(r.lo)} to ${spc(r.hi)}">
    <line class="axis" x1="${x(0)}" x2="${x(0)}" y1="1" y2="17"/><line x1="${x(Math.max(lo, r.lo))}" x2="${x(Math.min(hi, r.hi))}" y1="9" y2="9" stroke="var(--line2)" stroke-width="5" stroke-linecap="round"/>
    <circle cx="${x(r.v)}" cy="9" r="5" fill="var(--ink)" stroke="var(--card)" stroke-width="2"/></svg>`).join("");
}
function rangeSVG(rows, lo, hi){
  /* every five-year window: worst to best, the typical one (tick) and the last one (diamond) */
  const W = 320, x = v => 8 + (W - 16) * (v - lo) / (hi - lo);
  return rows.map(r => `<div class="lab"><span>${esc(r.label)}: ahead in ${Math.round(r.ahead * 100)}% of ${r.n} windows</span><b>2021-25 ranks ${ord(r.last_place)}</b></div>
    <svg viewBox="0 0 ${W} 22" class="chart" role="img" aria-label="${esc(r.label)}: yearly gap from ${spc(r.worst)} to ${spc(r.best)}, typical ${spc(r.median)}, 2021-2025 ${spc(r.last)}">
    <line class="axis" x1="${x(0)}" x2="${x(0)}" y1="1" y2="21"/><line x1="${x(r.worst)}" x2="${x(r.best)}" y1="11" y2="11" stroke="var(--line2)" stroke-width="6" stroke-linecap="round"/>
    <line x1="${x(r.median)}" x2="${x(r.median)}" y1="4" y2="18" stroke="var(--ink)" stroke-width="2"/>
    <rect x="${x(r.last) - 5}" y="6" width="10" height="10" transform="rotate(45 ${x(r.last)} 11)" fill="var(--s1)" stroke="var(--card)" stroke-width="2"/></svg>`).join("");
}
function chartWidth(){ const a = $("#app"), cs = getComputedStyle(a);
  return Math.max(300, Math.round(a.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) - 34)); }
const TILT = [null, "smaller companies", "cheap companies", "profitable companies", "cautious spenders", "recent winners"];
function viewRecord(){
  const s = scr(), h = s.history, A = D.about;
  if (!h){ $("#app").innerHTML = `<h1>${esc(s.label)}</h1><p class="lede">No history has been stored for this screen.</p>`; return; }
  const form = UI.form, me = h.series[form], mk = h.series.mkt, C = chartSVG(h, form, chartWidth());
  const ya = h.years_ahead[`${form}_mkt`], rm = h.roll[`${form}_mkt`], rs = h.roll[`${form}_secm`];
  const sp = k => h.split[`${form}_${k}`], iv = (label, a) => ({label, v: a[0], lo: a[0] - 2 * a[1], hi: a[0] + 2 * a[1]});
  const selRows = [iv("2010-2020 against similar stocks", sp("secm").before), iv("2021-2025 against similar stocks", sp("secm").inside),
                   iv("2010-2020 against the market", sp("mkt").before), iv("2021-2025 against the market", sp("mkt").inside)];
  const al = k => h.alpha[`${form}_${k}`], av = (label, a) => { const se = a.t ? Math.abs(a.a / a.t) : 0; return {label, v: a.a, lo: a.a - 2 * se, hi: a.a + 2 * se}; };
  const alRows = [av("Whole period", al("all")), av("2010-2020", al("before")), av("2021-2025", al("inside"))];
  const span = rows => { const lo = Math.min(0, ...rows.map(r => r.lo)), hi = Math.max(0, ...rows.map(r => r.hi)), p = (hi - lo) * .06; return [lo - p, hi + p]; };
  const [slo, shi] = span(selRows), [alo, ahi] = span(alRows);
  const rr = [{label: "Against the market", ...rm}, {label: "Against similar stocks", ...rs}];
  const [rlo, rhi] = span(rr.map(r => ({lo: r.worst, hi: r.best})));
  const b = al("all").b, tilts = b.map((v, i) => [v, TILT[i]]).filter(([v, t]) => t && v >= 0.25).sort((a, c) => c[0] - a[0]).map(([, t]) => t);
  const beforeZero = selRows[0].lo <= 0 && selRows[2].lo <= 0, sig = al("all").t >= 2;
  const yrsTable = () => { const G = growth(h, form), inv = h.series[form === "inv" ? "broad" : "inv"];
    const rows = [[G[0].name, G[0].y, "s1", true], [form === "inv" ? "All passers" : `${h.N}-stock version`, inv.y, null, false], [G[1].name, G[1].y, "s2", false], [G[2].name, G[2].y, "s3", false], [G[3].name, G[3].y, "s4", false]];
    return `<table class="years"><thead><tr><th></th>${h.years.map(y => `<th>${y}</th>`).join("")}</tr></thead><tbody>${rows.map(([n, y, c, hero]) =>
      `<tr class="${hero ? "hero" : ""}"><td>${c ? `<i style="background:var(--${c})"></i>` : `<i></i>`}${esc(n)}</td>${y.map(v => `<td class="${v < 0 ? "neg" : ""}">${pc(v, 0)}</td>`).join("")}</tr>`).join("")}</tbody></table>`; };
  const rp = s.live && s.live.replay && s.live.replay.quarters && s.live.replay.quarters.length ? s.live.replay : null;
  const done = rp ? rp.quarters.filter(q => q.picks != null) : [], cmp = k => done.reduce((a, q) => a * (1 + (q[k] ?? 0)), 1) - 1;
  const lastQ = done[done.length - 1];
  const replay = rp ? `<h2>Since the back-test data ended</h2><p class="prose">The frozen rules re-run at each quarter-end the public data covers, using only accounts filed by that day, each list held to the next quarter-end. A different data source from the back-test, and before trading costs.
    ${done.length ? `From ${dt(done[0].from)} to ${dt(lastQ.through || lastQ.to)} the list returned <b>${spc(cmp("picks"))}</b>, all large US companies ${spc(cmp("univ"))} and an S&amp;P 500 fund ${spc(cmp("spy"))}.` : ""}</p>
    <div class="tablewrap" style="margin-top:12px"><table class="years rp"><thead><tr><th>List formed</th><th>Held until</th><th>Stocks on the list</th><th>The list</th><th>All large US companies</th><th>S&amp;P 500 fund</th></tr></thead><tbody>${rp.quarters.map(q =>
      `<tr><td>${dt(q.from)}${q.live ? ` <span class="livetag">live record</span>` : ""}</td><td>${q.complete ? dt(q.to) : q.through ? `${dt(q.through)} (so far)` : "no return yet"}</td><td>${q.n}</td><td class="${q.picks < 0 ? "neg" : ""}">${spc(q.picks)}</td><td class="${q.univ < 0 ? "neg" : ""}">${spc(q.univ)}</td><td class="${q.spy < 0 ? "neg" : ""}">${spc(q.spy)}</td></tr>`).join("")}</tbody></table></div>
    <p class="small">Lists formed before ${dt(D.first_formation)} came before the rules were frozen: a check, not the live record. Lists marked "live record" were sealed on the day they were formed.</p>` : "";
  const rec = s.record, forms = rec && rec.formations ? rec.formations.length : 0;
  $("#app").innerHTML = `${header()}<h1>${form === "inv" ? `The ${h.N}-stock version` : "The list"} earned ${pc(me.ann)} a year since ${h.years[0]}; the market earned ${pc(mk.ann)}</h1>
    <p class="lede">${me.ann > mk.ann ? "That lead is not proof of an edge." : "It did not beat the market."} ${esc(A.status_long)}</p></div>${statusChip()}</div>
    <div class="card tiles">
      <div class="tile"><div class="k">Return a year, ${h.years[0]}-${h.years[h.years.length - 1]}</div><div class="v">${pc(me.ann)}</div><div class="c">market ${pc(mk.ann)}; similar stocks ${pc(h.series.secm.ann)}</div></div>
      <div class="tile"><div class="k">Worst fall from a peak</div><div class="v">${pc(me.fall, 0)}</div><div class="c">market ${pc(mk.fall, 0)}</div></div>
      <div class="tile"><div class="k">Calendar years ahead of the market</div><div class="v">${ya[0]} of ${ya[1]}</div><div class="c">half would be chance</div></div>
      <div class="tile"><div class="k">Five-year stretches ahead of the market</div><div class="v">${Math.round(rm.ahead * 100)}%</div><div class="c">typical gap ${spc(rm.median)} a year</div></div>
    </div>
    <div class="card chartcard">
      <div class="charthead"><h3>Value of 100 invested at the start of ${h.years[0]} (back-test, after trading costs)</h3>
        <div class="seg" role="group" aria-label="Which version"><button data-form="broad" aria-pressed="${form === "broad"}">All passers</button><button data-form="inv" aria-pressed="${form === "inv"}">${h.N} stocks</button></div></div>
      <div class="legend">${C.G.map(g => `<span><i style="background:var(--${g.cls})"></i>${esc(g.name)}</span>`).join("")}</div>
      ${C.svg}
    </div>
    <h2>Four checks on that result</h2>
    <div class="checks">
      <div class="card pad check"><h3>Was 2021-2025 a typical stretch?</h3><p>Every five-year stretch since ${h.years[0]}. The bar runs from the worst to the best yearly gap; the line marks the typical one; the diamond is 2021-2025.</p>
        <div class="strip">${rangeSVG(rr, rlo, rhi)}</div><p class="verdict">${rs.last_place <= rs.n / 4 ? "2021-2025 was one of the best stretches, not a typical one." : "2021-2025 was close to a typical stretch."}</p></div>
      <div class="card pad check"><h3>Before and during the years the investors were chosen on</h3><p>${esc(A.checks[1].d)} The dot is the yearly gap; the bar is its likely range.</p>
        <div class="strip">${intervalSVG(selRows, slo, shi)}</div><p class="verdict">${beforeZero ? "Before 2021 it did not beat similar stocks or the market." : "It was ahead before 2021 as well."}</p></div>
      <div class="card pad check"><h3>After ordinary style effects</h3><p>What is left once the return from simply holding ${tilts.length ? tilts.join(" and ") : "the market"} is taken out. Index funds sell those tilts cheaply.</p>
        <div class="strip">${intervalSVG(alRows, alo, ahi)}</div><p class="verdict">${sig ? "Something is left after style." : "What is left cannot be told from zero."}</p></div>
      <div class="card pad check"><h3>Two screens out of nine investors</h3><p>${esc(A.checks[3].d)}</p>
        <div class="funnel">${A.funnel.map(f => `<div><b>${f.n}</b><span>${esc(f.label)}<small>${esc(f.note)}</small></span></div>`).join("")}</div>
        <p class="verdict">No result clears the bar once all nine are counted.</p></div>
    </div>
    <h2>Year by year</h2><div class="tablewrap">${yrsTable()}</div>
    <p class="small">Back-test on WRDS data (CRSP, Compustat, I/B/E/S), statistics only. "Similar stocks" hold the same sectors as the list. The plain quant portfolio buys cheap, rising, profitable companies with improving estimates.</p>
    ${replay}
    <h2>Live record</h2><div class="prose"><p>The rules were frozen on ${dt(h.frozen)}. The record starts with the list of ${dt(D.first_formation)} and adds one list each quarter. ${forms ? `${forms} list${forms === 1 ? "" : "s"} recorded so far.` : "Nothing is recorded yet; lists before that date are previews."} A first reading is due after twelve lists.</p></div>`;
  $("#app").querySelectorAll("[data-form]").forEach(b => b.onclick = () => { UI.form = b.dataset.form; viewRecord(); });
  const hit = $("#hit"), cross = $("#cross"), svg = hit.ownerSVGElement;
  hit.onpointermove = e => { const r = svg.getBoundingClientRect(), px = (e.clientX - r.left) * C.W / r.width;
    const i = Math.max(0, Math.min(C.n, Math.round((px - C.ml) / ((C.W - C.ml - C.mr) / C.n))));
    cross.setAttribute("x1", C.x(i)); cross.setAttribute("x2", C.x(i)); cross.style.display = "";
    showTip(e, `<b>${i ? `End of ${h.years[i - 1]}` : `Start of ${h.years[0]}`}</b>` + C.G.map(g => `<div class="r"><span><i style="background:var(--${g.cls})"></i>${esc(g.name)}</span><span>${Math.round(g.v[i])}${i ? ` (${spc(g.y[i - 1], 0)})` : ""}</span></div>`).join("")); };
  hit.onpointerleave = () => { hideTip(); cross.style.display = "none"; };
}

/* ---------------------------------------------------------------- shell */
const VIEWS = [["picks", "Picks"], ["criteria", "Criteria"], ["record", "Track record"]];
function route(){
  const p = location.hash.replace(/^#\/?/, "").split("/");
  S = D.screens[p[0]] ? p[0] : D.order[0];
  V = VIEWS.some(v => v[0] === p[1]) ? p[1] : "picks";
  document.querySelectorAll(".screens button").forEach(b => b.setAttribute("aria-selected", b.dataset.s === S));
  $(".views").innerHTML = VIEWS.map(([k, t]) => `<a href="#/${S}/${k}" ${k === V ? 'aria-current="page"' : ""}>${t}</a>`).join("");
  hideTip();
  if (V === "criteria") viewCriteria(); else if (V === "record") viewRecord(); else viewPicks();
}
async function start(){
  const r = await fetch("data/data.bin", {cache: "no-cache"});
  D = await openBlob(await r.arrayBuffer());
  $("#lock").hidden = true; $("#shell").hidden = false;
  $(".screens").innerHTML = D.order.map(k => `<button data-s="${k}" role="tab"><b>${esc(D.screens[k].label)}</b><span>${esc(D.screens[k].sub)}</span></button>`).join("");
  document.querySelectorAll(".screens button").forEach(b => b.onclick = () => { UI.q = ""; UI.open = null; UI.mode = "pass"; UI.show = 60; UI.form = "broad"; location.hash = `#/${b.dataset.s}/${V}`; });
  $("#foot").textContent = `Updated ${D.updated}. Picks from SEC filings (XBRL, as filed), prices via Massive, 10-year Treasury yield from FRED. Back-test statistics from WRDS runs. ${D.version}. Paper screens for research; not investment advice.`;
  addEventListener("hashchange", () => { UI.open = null; route(); scrollTo(0, 0); }); route();
  let rw = innerWidth, rt = 0;
  addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(() => { if (innerWidth !== rw) { rw = innerWidth; if (V === "record") viewRecord(); } }, 150); });
}
function showLock(msg){ $("#shell").hidden = true; $("#lock").hidden = false; $("#lockMsg").textContent = msg; $("#pw").focus(); }
$("#lockForm").addEventListener("submit", async ev => {
  ev.preventDefault(); const btn = $("#unlockBtn"); btn.disabled = true; btn.textContent = "Opening…"; $("#lockMsg").textContent = "";
  try {
    const k = await deriveKey($("#pw").value.trim());
    if (!(await tryKey(k))) { $("#lockMsg").textContent = "That password did not open the data. Check it and try again."; return; }
    if ($("#remember").checked) store.set("is-key", JSON.stringify({salt: INFO.salt, k: toB64(await crypto.subtle.exportKey("raw", k))}));
    $("#pw").value = ""; await start();
  } catch(e){ $("#lockMsg").textContent = "Could not open the data: " + e.message; }
  finally { btn.disabled = false; btn.textContent = "Open"; }
});
$("#lockNow").onclick = () => { store.del("is-key"); location.reload(); };
(async () => {
  try { INFO = await (await fetch("data/keyinfo.json", {cache: "no-cache"})).json(); }
  catch(e){ showLock("No data yet: the Screens workflow has not published a build."); return; }
  if (INFO.plain) { await start(); return; }
  const saved = store.get("is-key");
  if (saved) { try { const {salt, k} = JSON.parse(saved);
      if (salt === INFO.salt) { const key = await crypto.subtle.importKey("raw", b64(k), {name: "AES-GCM"}, true, ["decrypt"]);
        if (await tryKey(key)) { await start(); return; } } } catch(e){}
    store.del("is-key"); }
  showLock("");
})();

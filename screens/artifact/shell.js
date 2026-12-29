
/* ================================================================ Claude artifact: overview, filings, shell
   Routes are plain names: #overview, #<view>-<screen with hyphens>  (view = picks | criteria | record | filings) */
const VIEWS = [["picks", "Picks"], ["criteria", "Criteria"], ["record", "Track record"], ["filings", "His filings"]];
const rt = (v, s = S) => `${v}-${String(s).replace(/_/g, "-")}`;
const RUN = () => D.order.filter(k => D.screens[k] && D.screens[k].live);
const hasFilings = k => !!(D.filings && D.filings[k]);

function viewOverview(){
  const run = RUN(), off = D.order.filter(k => D.screens[k] && !D.screens[k].live);
  const any = run.length ? D.screens[run[0]].live : null, anyF = run.some(hasFilings);   // the filings column shows only once a comparison exists
  const rows = run.map(k => { const s = D.screens[k], L = s.live, nf = ((s.record || {}).formations || []).length, F = hasFilings(k) ? D.filings[k] : null;
    const cr = F && F.catch && F.catch.rate != null ? `${Math.round(F.catch.rate * 100)}% <span class="muted">of ${F.catch.n} buys</span>` : `<span class="muted">${F ? "too few buys" : "n/a"}</span>`;
    return `<tr class="row" data-s="${k}" tabindex="0"><td class="co"><b>${esc(s.label)}</b><span class="sub">${esc(s.sub)}</span></td>
      <td class="what">${esc(s.one_line)}</td><td class="num">${L.rules.length}</td>
      <td class="num"><b>${L.n_pass}</b> <span class="muted">of ${Number(L.n_eligible).toLocaleString("en-US")}</span></td>
      <td>${nf ? `${nf} list${nf > 1 ? "s" : ""} formed` : `first list ${dt(L.first_formation)}`}</td>${anyF ? `<td class="num">${cr}</td>` : ""}</tr>`; }).join("");
  const offRows = off.map(k => { const s = D.screens[k]; return `<li><b>${esc(s.label)}</b> <span class="muted">${esc(s.sub || "")}</span>: ${esc(s.pending ? s.pending.text : "defined, not running yet.")}</li>`; }).join("");
  $("#app").innerHTML = `<div class="headrow"><div><h1>All screens</h1>
    <p class="lede">Each screen lists the companies that fit what one investor both says he looks for and has actually bought. The lists are paper portfolios for study: nothing here is shown to beat the market.</p></div>
    <span class="status"><i aria-hidden="true">!</i>${esc(D.about.status)}</span></div>
    <p class="meta">${any ? `Company figures from the scan of ${dt(any.scan)}, prices of ${dt(any.price_day)}.` : ""} A list is formed at each quarter-end and held, equal weight, to the next.</p>
    <div class="tablewrap ovw"><table class="picks over"><thead><tr><th>Screen</th><th>What it looks for</th><th>Rules</th><th>Pass today</th><th>Paper list</th>${anyF ? "<th>His own buys it caught</th>" : ""}</tr></thead><tbody>${rows}</tbody></table></div>
    ${offRows ? `<h2>Defined, not running</h2><ul class="offlist">${offRows}</ul>` : ""}`;
  document.querySelectorAll(".over tr.row").forEach(tr => { const go = () => { location.hash = "#" + rt("picks", tr.dataset.s); };
    tr.onclick = go; tr.onkeydown = e => { if (e.key === "Enter") go(); }; });
}

function viewFilings(){
  const s = scr(), F = D.filings[S];
  $("#app").innerHTML = `${header()}<h1>${esc(s.label)}: his own filings</h1><p class="lede">${esc(F && F.investor ? F.investor : "")}</p></div>${statusChip()}</div>
    <div class="card pad pending"><h3>Not drawn yet</h3><p>The comparison with the quarterly filings is being built.</p></div>`;
}

function route(){
  const m = location.hash.replace(/^#/, "").match(/^([a-z]+)-(.+)$/);
  const key = m ? m[2].replace(/-/g, "_") : null;
  if (!m || !D.screens[key] || !D.screens[key].live) { S = null; V = "overview"; }
  else { S = key; V = VIEWS.some(v => v[0] === m[1]) ? m[1] : "picks"; if (V === "filings" && !hasFilings(S)) V = "picks"; }
  document.querySelectorAll(".screens button").forEach(b => b.setAttribute("aria-selected", b.dataset.s === (S || "")));
  $(".views").innerHTML = S ? VIEWS.filter(([k]) => k !== "filings" || hasFilings(S)).map(([k, t]) => `<a href="#${rt(k)}" ${k === V ? 'aria-current="page"' : ""}>${t}</a>`).join("") : "";
  $(".views").hidden = !S;
  hideTip();
  if (V === "overview") viewOverview(); else if (V === "criteria") viewCriteria(); else if (V === "record") viewRecord(); else if (V === "filings") viewFilings(); else viewPicks();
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

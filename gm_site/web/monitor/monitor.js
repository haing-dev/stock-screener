/* ------------------------------------------------------------------ market monitor pages (MONITOR_PROTOCOL.md part 1)
   Contract with gm_site/build.py (gm_site-5.0.0): each monitor page = web/base.html + one fragment of web/monitor/
   (home, situations, time-machine, track-record) + this file, inlined at the base's MONITOR_JS slot. pages.js calls
   renderMonitor(PAGE) with PAGE = "home" | "situations" | "time-machine" | "track-record". Data: D.monitor = {file stem:
   JSON} of macro/site_data/monitor/*.json (board_now, board_history). Only renderMonitor is global; it redraws its own
   charts on resize and on the theme button and never replaces a function of the strategy pages. No outcome or return is
   shown: the only market path is the S&P 500 price level, as context in the time machine. */
var renderMonitor = (function(){
  "use strict";
  let ROOT = null, MODE = "home";
  const q = s => document.querySelector(s), qq = s => [...document.querySelectorAll(s)];
  const ex = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
  const cssv = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const hx = h => { h = (h || "#888888").replace("#", ""); if (h.length === 3) h = h.split("").map(c => c + c).join(""); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mixc = (a, b, t) => "rgb(" + a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(",") + ")";
  const MONS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const MONL = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const ml = m => m ? MONS[+m.slice(5, 7) - 1] + " " + m.slice(0, 4) : "–";
  const mlo = m => m ? MONL[+m.slice(5, 7) - 1] + " " + m.slice(0, 4) : "–";
  const addM = (m, n) => { const k = (+m.slice(0, 4)) * 12 + (+m.slice(5, 7) - 1) + n; return String(Math.floor(k / 12)).padStart(4, "0") + "-" + String(k % 12 + 1).padStart(2, "0"); };
  const MINUS = "−";
  const CLS = {A: ["Price or never revised", "A market price, survey or count that is not revised later."],
               B: ["First published", "The figure as first published; later revisions are not used."],
               C: ["Estimate, shown only", "A model estimate or a revised series. Shown for context; never counted in the group colour."],
               L: ["Licensed, shown as a fifth", "Read from licensed data on our own computer; only its fifth (1 to 5) is shown."]};
  const WORD = ["very low", "low", "middle", "high", "very high"];
  let M = null, NOW = null, H = null, IND = {}, GRP = [], COLS = null, TM = {month: null, next: false};

  function data(){
    const D0 = (typeof D !== "undefined" && D) ? D : (window.D || null);
    M = D0 && D0.monitor ? D0.monitor : null;
    if (!M) return false;
    NOW = M.board_now || M["board_now.json"] || null;
    H = M.board_history || M["board_history.json"] || null;
    const src = (NOW && NOW.indicators) || (H && H.indicators) || [];
    IND = {}; src.forEach(i => IND[i.id] = i);
    GRP = (NOW && NOW.groups) || (H && H.groups) || [];
    return !!(NOW || H);
  }
  function colours(){ COLS = {mid: hx(cssv("--mid")), hi: hx(cssv("--short")), lo: hx(cssv("--long")), grey: cssv("--rule")}; }
  function scol(s){ if (s == null) return COLS.grey; const t = (s - 50) / 50; return mixc(COLS.mid, t >= 0 ? COLS.hi : COLS.lo, Math.min(1, 0.15 + 0.85 * Math.abs(t))); }
  const fifthOf = s => s == null ? null : Math.min(5, 1 + Math.floor(s / 20));
  function fmt(v, unit){
    if (v == null) return "–";
    const a = Math.abs(v), d = a >= 100 ? 0 : a >= 10 ? 1 : 2, s = (v < 0 ? MINUS : "") + a.toLocaleString("en-US", {minimumFractionDigits: d, maximumFractionDigits: d});
    return unit === "%" ? s + "%" : unit === "pts" ? s + " pts" : unit === "$bn" ? s + " $bn" : s;
  }
  function chips(f){ let h = ""; for (let k = 1; k <= 5; k++) h += `<i class="${f != null && k <= f ? "on" : ""}" style="${f != null && k <= f ? "background:" + scol(k * 20 - 10) : ""}"></i>`; return `<span class="mon-ch" aria-label="${f == null ? "not ranked" : "fifth " + f + " of 5"}">${h}</span>`; }
  function meaning(g){ return g.high_means && g.high_means !== "more pressure" ? `High means ${ex(g.high_means)}.` : "High means more pressure."; }

  /* ---------------------------------------------------------------- one board (today, or as known at a past month) */
  function rowsFor(month){
    /* -> {gid: [tile]} and group scores; month null = today (board_now) */
    const by = {}, gs = {};
    if (month == null){
      NOW.tiles.forEach(t => (by[t.group] = by[t.group] || []).push(t));
      NOW.groups.forEach(g => gs[g.id] = g.score);
      return {by, gs, asof: NOW.asof};
    }
    const j = H.months.indexOf(month);
    Object.values(IND).forEach(i => {
      const t = {id: i.id, group: i.group, cls: i.cls};
      if (i.cls === "L"){ const b = (H.lseg[i.id] || [])[j] || [null, false]; t.fifth = b[0]; t.flag = !!b[1]; t.data_month = b[0] != null ? month : null; }
      else {
        const v = (H.value[i.id] || [])[j], s = (H.score[i.id] || [])[j], a = (H.age[i.id] || [])[j];
        t.value = v == null ? null : v; t.score = s == null ? null : s; t.fifth = fifthOf(t.score);
        t.data_month = a == null ? null : addM(month, -a); t.scorable = t.score != null;
        if (H.segment && H.segment[i.id]) t.segment = H.segment[i.id][j];
      }
      (by[i.group] = by[i.group] || []).push(t);
    });
    GRP.forEach(g => gs[g.id] = (H.group_score[g.id] || [])[j]);
    return {by, gs, asof: month};
  }
  function tileRow(t){
    const i = IND[t.id] || {name: t.id}, grey = t.cls === "L" ? t.fifth == null : t.score == null;
    const val = t.cls === "L" ? `<span class="mon-lic">fifth ${t.fifth == null ? "–" : t.fifth}</span>` : t.id === "calendar" ? (t.value == null ? "–" : `${t.value} days to option expiry`) : fmt(t.value, i.unit);
    const bar = t.cls === "L" || t.id === "calendar" ? "" : `<span class="mon-bar" title="${t.score == null ? "not yet ranked: needs 10 years of its own history" : "rank " + t.score + " of 100 in its own past"}"><i style="left:${t.score == null ? 0 : t.score}%;background:${scol(t.score)}"></i></span>`;
    const seg = t.segment === "standin" ? ` <span class="mon-tag">stand-in</span>` : "";
    const win = t.windows ? (t.windows.year_end ? ` <span class="mon-tag">year-end window</span>` : t.windows.quarter_end ? ` <span class="mon-tag">quarter-end window</span>` : "") : "";
    const stale = t.stale ? ` <span class="mon-tag warn">stale</span>` : "";
    const word = t.fifth == null ? (t.id === "calendar" ? "not ranked" : "not yet ranked") : WORD[t.fifth - 1];
    return `<tr class="${grey ? "grey" : ""}"><td><span class="nm" title="${ex(i.what || "")}">${ex(i.name)}</span>${seg}${win}${stale}<div class="src">${ex(CLS[t.cls] ? CLS[t.cls][0] : "")}${i.note ? " · " + ex(i.note) : ""}</div></td>
      <td class="n">${val}</td><td class="rk">${bar}${chips(t.fifth)}<div class="src">${word}</div></td><td class="n dd">${t.data_month ? ml(t.data_month) : "no data yet"}</td></tr>`;
  }
  function board(host, month){
    const R = rowsFor(month), open = new Set(qq("#" + host.id + " details[open]").map(d => d.dataset.g));
    host.innerHTML = `<div class="mon-grid">` + GRP.map(g => {
      const ts = R.by[g.id] || [], s = R.gs[g.id], n = ts.filter(t => t.cls !== "L" && t.score != null && (t.cls === "A" || t.cls === "B") && t.id !== "calendar").length;
      const nr = ts.filter(t => (t.cls === "A" || t.cls === "B") && t.id !== "calendar").length;
      return `<article class="mon-tile ${s == null ? "grey" : ""}" style="--tc:${scol(s)}">
        <header><div><h3>${ex(g.name)}</h3><p class="qq">${ex(g.question)}</p></div>
        <div class="sc"><b>${s == null ? "–" : s}</b><span>${s == null ? "not yet ranked" : WORD[fifthOf(s) - 1]}</span></div></header>
        <div class="mon-meter"><i style="width:${s == null ? 0 : s}%"></i></div>
        <p class="meta">${n} of ${nr} counted indicators ranked. ${meaning(g)}</p>
        <details data-g="${g.id}"${open.has(g.id) ? " open" : ""}><summary>The ${ts.length} indicators</summary>
        <div class="tw"><table class="mon-t"><thead><tr><th>Indicator</th><th class="n">Reading</th><th>Rank in its own past</th><th class="n">Data from</th></tr></thead>
        <tbody>${ts.map(tileRow).join("")}</tbody></table></div></details></article>`;
    }).join("") + `</div>`;
  }
  function topList(host){
    const t = NOW.tiles.filter(x => (x.cls === "A" || x.cls === "B") && x.score != null && x.id !== "calendar").sort((a, b) => b.score - a.score).slice(0, 6);
    host.innerHTML = `<ol class="mon-top">` + t.map(x => { const i = IND[x.id], g = GRP.find(gg => gg.id === x.group);
      return `<li><span class="dot" style="background:${scol(x.score)}"></span><b>${ex(i.name)}</b> <span class="g">${ex(g ? g.name : "")}</span><span class="v">${fmt(x.value, i.unit)} · rank ${x.score}</span></li>`; }).join("") + `</ol>`;
  }
  function legend(){
    return `<div class="mon-lg"><span>Rank in its own past:</span><span class="ramp"><i style="background:${scol(0)}"></i><i style="background:${scol(25)}"></i><i style="background:${scol(50)}"></i><i style="background:${scol(75)}"></i><i style="background:${scol(100)}"></i></span><span>low</span><span>to high pressure</span><span class="gr"><i></i>grey: not yet ranked</span></div>`;
  }

  /* ---------------------------------------------------------------- home */
  function renderHome(){
    const asof = NOW.asof, built = NOW.built;
    const dl = /^\d{4}-\d{2}-\d{2}$/.test(asof || "") ? (+asof.slice(8)) + " " + MONL[+asof.slice(5, 7) - 1] + " " + asof.slice(0, 4) : asof;
    q("#monAsof").innerHTML = `Board as known on <b>${ex(dl)}</b>. Each reading is ranked against its own history as it was known at the time: 0 is the calmest it has been, 100 the most pressure. ${NOW.refresh === "weekly" ? "Data sources are refreshed every Saturday" : "The data is not refreshed automatically yet"}; each row shows the month its data comes from. Built ${ex(built)}.`;
    q("#monLegend").innerHTML = legend();
    topList(q("#monTop"));
    board(q("#monBoard"), null);
    q("#monClasses").innerHTML = Object.entries(CLS).map(([k, v]) => `<li><b>${ex(v[0])}.</b> ${ex(v[1])}</li>`).join("");
  }

  /* ---------------------------------------------------------------- time machine */
  function setMonth(m){
    const ms = H.months; if (!m) m = ms[ms.length - 1];
    if (m < ms[0]) m = ms[0]; if (m > ms[ms.length - 1]) m = ms[ms.length - 1];
    TM.month = m; q("#tmMonth").value = m;
    q("#tmTitle").textContent = "The board as known at the end of " + mlo(m);
    const st = H.stops.find(s => s.start <= m && m <= s.end);
    q("#tmStop").innerHTML = st ? `Inside the episode <b>${ex(st.title)}</b> (${TM.next || st.end <= m ? ml(st.start) + " to " + ml(st.end) : "from " + ml(st.start)}).` : "";
    qq(".tm-stops button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.m === m)));
    board(q("#tmBoard"), m);
    drawTM();
  }
  function renderTM(){
    const ms = H.months;
    q("#tmMonth").min = ms[0]; q("#tmMonth").max = ms[ms.length - 1];
    q("#tmStops").innerHTML = H.stops.map(s => `<button type="button" data-m="${s.start < ms[0] ? ms[0] : s.start}"><b>${ex(s.title)}</b> ${ml(s.start)}</button>`).join("");
    q("#tmLegend").innerHTML = legend();
    qq(".tm-stops button").forEach(b => b.addEventListener("click", () => setMonth(b.dataset.m)));
    q("#tmMonth").addEventListener("change", e => { if (/^\d{4}-\d{2}$/.test(e.target.value)) setMonth(e.target.value); });
    qq("[data-step]").forEach(b => b.addEventListener("click", () => setMonth(addM(TM.month, +b.dataset.step))));
    q("#tmNext").addEventListener("change", e => { TM.next = e.target.checked; drawTM(); });
    setMonth(ms[ms.length - 1]);
  }
  function drawTM(){
    if (!H || !TM.month) return;
    drawPrice(q("#tmPrice")); drawStrip(q("#tmStrip"));
  }
  function drawPrice(host){
    const W = host.clientWidth; if (!W) return;
    const Hh = 190, mL = 46, mR = 10, mT = 10, mB = 24, ms = H.months, n = ms.length, j = ms.indexOf(TM.month);
    const vals = H.spx.map(v => v == null || v <= 0 ? null : Math.log(v)), ok = vals.filter((v, i) => v != null && (TM.next || i <= j));
    if (!ok.length){ host.innerHTML = ""; return; }
    const lo = Math.min(...ok), hi = Math.max(...ok), x = i => mL + (W - mL - mR) * i / (n - 1), y = v => mT + (Hh - mT - mB) * (1 - (v - lo) / (hi - lo || 1));
    const seg = (a, b) => { let d = "", pen = false; for (let i = a; i <= b; i++){ const v = vals[i]; if (v == null){ pen = false; continue; } d += (pen ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1); pen = true; } return d; };
    const lastM = TM.next ? ms[n - 1] : TM.month;           /* episode bands only up to the chosen month unless asked (check S7) */
    const bands = H.stops.filter(s => s.start <= lastM).map(s => { const a = ms.indexOf(s.start < ms[0] ? ms[0] : s.start), b = ms.indexOf(s.end > lastM ? lastM : s.end); return a < 0 || b < 0 ? "" : `<rect x="${x(a).toFixed(1)}" y="${mT}" width="${Math.max(1, x(b) - x(a)).toFixed(1)}" height="${Hh - mT - mB}" fill="var(--band)"><title>${ex(s.title)}</title></rect>`; }).join("");
    const ticks = []; for (let yr = +ms[0].slice(0, 4); yr <= +ms[n - 1].slice(0, 4); yr += (W < 560 ? 10 : 5)){ const i = ms.indexOf(yr + "-01"); if (i >= 0) ticks.push(`<line class="g" x1="${x(i).toFixed(1)}" x2="${x(i).toFixed(1)}" y1="${mT}" y2="${Hh - mB}"/><text class="ax" x="${x(i).toFixed(1)}" y="${Hh - 6}" text-anchor="middle">${yr}</text>`); }
    const lv = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000].filter(v => Math.log(v) >= lo && Math.log(v) <= hi).map(v => `<text class="ax" x="${mL - 6}" y="${(y(Math.log(v)) + 4).toFixed(1)}" text-anchor="end">${v.toLocaleString("en-US")}</text>`).join("");
    const after = TM.next && j < n - 1 ? `<path class="ln" d="${seg(j, n - 1)}" stroke="var(--ink-3)" stroke-dasharray="3 3"/>` : "";
    const val = H.spx[j];
    host.innerHTML = `<svg width="${W}" height="${Hh}" role="img" aria-label="S&P 500 price level to ${mlo(TM.month)}">${bands}${ticks.join("")}${lv}
      <path class="ln" d="${seg(0, j)}" stroke="var(--ink)"/>${after}
      <line class="xh" x1="${x(j).toFixed(1)}" x2="${x(j).toFixed(1)}" y1="${mT}" y2="${Hh - mB}"/>${vals[j] != null ? `<circle cx="${x(j).toFixed(1)}" cy="${y(vals[j]).toFixed(1)}" r="3.5" fill="var(--ink)"/>` : ""}</svg>
      <p class="ex-n">S&amp;P 500 price level at each month-end (log scale), shaded at the episodes${TM.next ? "" : " up to the chosen month"}. ${val == null ? "" : "At the end of " + mlo(TM.month) + ": " + Math.round(val).toLocaleString("en-US") + "."}${TM.next ? " The dashed line is what came next." : ""}</p>`;
  }
  function drawStrip(host){
    const W = host.clientWidth; if (!W) return;
    const ms = H.months, n = ms.length, rh = 16, mL = Math.min(150, W * 0.32), Hh = GRP.length * rh + 4, j = ms.indexOf(TM.month);
    const cw = (W - mL) / n;
    let cells = "";
    const upto = TM.next ? n - 1 : j;                        // later months stay hidden unless asked for
    GRP.forEach((g, r) => { const a = H.group_score[g.id] || []; let k = 0;
      while (k <= upto){ const s = a[k], s5 = s == null ? null : fifthOf(s); let e = k; while (e + 1 <= upto && (a[e + 1] == null ? null : fifthOf(a[e + 1])) === s5) e++;
        cells += `<rect x="${(mL + k * cw).toFixed(2)}" y="${r * rh + 2}" width="${((e - k + 1) * cw + 0.3).toFixed(2)}" height="${rh - 3}" fill="${s5 == null ? COLS.grey : scol(s5 * 20 - 10)}"/>`; k = e + 1; }
      cells += `<text class="ax" x="${mL - 8}" y="${r * rh + rh - 3}" text-anchor="end">${ex(g.name)}</text>`; });
    host.innerHTML = `<svg width="${W}" height="${Hh}" role="img" aria-label="Group ranks over time">${cells}<line class="xh" x1="${(mL + (j + 0.5) * cw).toFixed(1)}" x2="${(mL + (j + 0.5) * cw).toFixed(1)}" y1="0" y2="${Hh}"/></svg>
      <p class="ex-n">Each group's rank month by month, in fifths, as known at the time. Grey: fewer than two of its indicators could be ranked yet.${TM.next ? "" : " Months after the chosen one are hidden until you tick the box above."}</p>`;
  }

  /* ---------------------------------------------------------------- hooks used by the base */
  function render(){
    colours();
    if (!data()){ ROOT.insertAdjacentHTML("beforeend", `<p class="mon-empty">The monitor data is not part of this build yet.</p>`); return; }
    if (MODE === "home" && NOW) renderHome();
    else if (MODE === "time-machine" && H) renderTM();
  }
  function draw(){ colours(); if (!M) return; if (MODE === "home" && NOW){ board(q("#monBoard"), null); topList(q("#monTop")); q("#monLegend").innerHTML = legend(); }
    if (MODE === "time-machine" && H && TM.month){ board(q("#tmBoard"), TM.month); q("#tmLegend").innerHTML = legend(); drawTM(); } }
  return function(page){
    ROOT = document.getElementById("mon-root");
    if (!ROOT) return;
    MODE = page || ROOT.dataset.mon || "home";
    render();
    let t, w0 = innerWidth;
    addEventListener("resize", () => { if (innerWidth === w0) return; w0 = innerWidth; clearTimeout(t); t = setTimeout(draw, 160); });
    const th = document.getElementById("theme");
    if (th) th.addEventListener("click", () => setTimeout(draw, 0));
  };
})();
/* Routing shim, monitor pages only: pages.js (gm_site-5.0.0) sends PAGE "home" to the strategy overview's renderHome()
   before it reaches renderMonitor, so on the monitor's home page (the one with #mon-root) renderHome hands over to the
   monitor. Inert on every strategy page (no #mon-root there; book.html renders its own overview). */
if (document.getElementById("mon-root") && document.body.dataset.page === "home" && typeof renderHome === "function") {
  renderHome = function(){ renderMonitor("home"); };
}

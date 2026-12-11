/* ------------------------------------------------------------------ macro views (MONITOR_PROTOCOL.md part 3; gm_site-6.0.0)
   Contract with gm_site/build.py: the views page = web/base.html + web/views.html + this file (inlined at the base's
   MONITOR_JS slot). pages.js calls renderViews() on PAGE "views". Data: D.views (gm_site/views.py: views.json of
   macro/site_data/views/ with the one replay's results, views_live.json and the ledger summary). Every number on the
   page is read from D.views; no score is computed here. Uses the base's helpers ($, esc, mlong, mlab, addMonth, MINUS). */
var renderViews = (function(){
  "use strict";
  let V = null, N = null, BYID = {}, MI2 = {};
  const S = {fcH: "12", fcL: "A", sbL: "A", tmL: "A", tmM: null, sk: "score_all", sd: -1};
  const sg = (x, d = 1) => x == null ? "–" : (x < 0 ? MINUS : x > 0 ? "+" : "") + Math.abs(x).toFixed(d);
  const pc = (x, d = 1) => x == null ? "–" : (x < 0 ? MINUS : x > 0 ? "+" : "") + Math.abs(x * 100).toFixed(d) + "%";
  const pl = (x, d = 1) => x == null ? "–" : (x < 0 ? MINUS : "") + Math.abs(x * 100).toFixed(d) + "%";
  const WORDN = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
    "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"];
  const word = n => n < WORDN.length ? WORDN[n] : String(n);
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const ctl = (host, opts, cur, on) => { host.innerHTML = opts.map(([k, t]) => `<button type="button" data-k="${k}" aria-pressed="${k === cur}">${esc(t)}</button>`).join("");
    host.querySelectorAll("button").forEach(b => b.addEventListener("click", () => { host.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); on(b.dataset.k); })); };
  const chip = s => s == null ? `<span class="vw-chip n">no stance</span>` : s > 0 ? `<span class="vw-chip o"><i></i>Overweight</span>` : s < 0 ? `<span class="vw-chip u"><i></i>Underweight</span>` : `<span class="vw-chip n"><i></i>Neutral</span>`;
  const items = L => V.items[L];
  const labOf = r => r.id === "B1" ? "yardstick, not tested" : r.label;
  const p3 = x => x == null ? "not tested" : x.toFixed(3);
  const darkWords = since => "no stance: source stopped since " + since;
  const nm = it => V.item_names[it];
  const views = L => V.views.filter(v => v.levels.includes(L));

  /* ---------------------------------------------------------------- the stance month shown as now */
  function nowState(){
    if (V.live){ const lv = V.live;
      return {month: lv.month, live: true, stance: (id, L) => (lv.views[id] || {stance: {}}).stance[L], state: (id, sid) => (lv.views[id] || {state: {}}).state[sid],
        e1: L => lv.E1[L], readings: lv.readings, forecast: lv.forecast, paper: lv.paper_now, dark: lv.dark, extra: L => lv.extra[L]}; }
    const k = V.months.length - 1;
    return {month: V.months[k], live: false, stance: (id, L) => BYID[id].stance[L] ? BYID[id].stance[L][k] : undefined, state: (id, sid) => BYID[id].state[sid][k],
      e1: L => ({stance: V.E1[L].stance[k], m: V.E1[L].m[k], n_views: V.E1[L].n_views[k]}), readings: V.readings,
      forecast: V.forecast.levels, paper: V.paper.now, dark: V.dark,
      extra: L => Object.fromEntries(Object.entries(V.extra[L]).map(([m, a]) => [m, a[k]]))};
  }
  const darkSince = (id, L) => { const d = (N.dark || []).find(x => x.view === id && x.level === L); return d ? d.since : null; };
  const darkSub = sid => { const d = (N.dark || []).find(x => x.subrule === sid); return d ? d.since : null; };

  /* ---------------------------------------------------------------- (a) where the views lean now */
  function renderLean(){
    const host = $("#vwLean"); let html = "";
    for (const L of ["A", "B"]){
      const vs = views(L), e1 = N.e1(L), rows = items(L).map((it, j) => {
        let o = 0, u = 0, n = 0;
        vs.forEach(v => { const s = N.stance(v.id, L); if (s == null) return; n++; if (s[j] > 0) o++; else if (s[j] < 0) u++; });
        return {it, j, o, u, n};
      });
      const nmax = Math.max(1, ...rows.map(r => r.n));
      const e1r = sbRow("E1", L);
      const e1line = e1r ? `<p class="lt sm">The combined lean's own replay record: ${sg(e1r.score_all)} points (${esc(e1r.label)}; first half ${sg(e1r.score_first)}, second half ${sg(e1r.score_second)}).</p>` : "";
      html += `<div><h3>${esc(V.level_names[L])}</h3><p class="lt">${esc(V.lean[L])}</p>${e1line}<ul class="vw-rows">` + rows.map(r => {
        const wu = 50 * r.u / nmax, wo = 50 * r.o / nmax, st = e1.stance ? e1.stance[r.j] : null, m = e1.m ? e1.m[r.j] : null;
        const tip = `${nm(r.it)}: ${r.o} of ${r.n} views overweight, ${r.u} underweight. Combined lean ${m == null ? "not read" : sg(m, 2)} (overweight from ${sg(V.e_cut, 1)}, underweight from ${sg(-V.e_cut, 1)}).`;
        return `<li title="${esc(tip)}"><span class="nm">${esc(nm(r.it))}</span><span class="vw-div" role="img" aria-label="${esc(tip)}">
          ${r.u ? `<i class="u" style="width:${wu.toFixed(1)}%"></i><b style="right:calc(50% + ${wu.toFixed(1)}% + 4px)">${r.u}</b>` : ""}
          ${r.o ? `<i class="o" style="width:${wo.toFixed(1)}%"></i><b style="left:calc(50% + ${wo.toFixed(1)}% + 4px)">${r.o}</b>` : ""}</span>${chip(st)}</li>`;
      }).join("") + `</ul></div>`;
    }
    host.innerHTML = html;
    $("#vwLeanKey").innerHTML = `<span><i style="background:var(--short)"></i>views underweight (count)</span><span><i style="background:var(--long)"></i>views overweight (count)</span><span>Right: the combined lean of all views with a stance.</span>`;
  }

  /* ---------------------------------------------------------------- (b) readings */
  function renderReadings(){
    const R = N.readings;
    $("#vwRead").innerHTML = R.lines.map(x => `<div><dt>${esc(x.title)}</dt><dd>${esc(x.text)} <a href="board.html">On the board</a></dd></div>`).join("");
  }

  /* ---------------------------------------------------------------- (c) what happened after leans like today's */
  function renderForecast(){
    const L = S.fcL, h = S.fcH, F = N.forecast[L], bench = L === "A" ? "T-bills" : "US stocks";
    const cells = items(L).map(it => F[it][h]);
    const vals = [0]; cells.forEach(c => ["same", "all"].forEach(k => { if (c[k] && c[k].p25 != null){ vals.push(c[k].p25, c[k].p75); } }));
    const lo = Math.min(...vals), hi = Math.max(...vals), sp = (hi - lo) || 1, X = v => 4 + 92 * (v - lo) / sp;
    const bar = (c, y, cls) => c && c.median != null ? `<rect x="${X(c.p25).toFixed(2)}" y="${y}" width="${Math.max(0.6, X(c.p75) - X(c.p25)).toFixed(2)}" height="7" rx="1.5" fill="${cls}"/><rect x="${(X(c.median) - 0.35).toFixed(2)}" y="${y - 2}" width="0.7" height="11" fill="var(--ink)"/>` : "";
    const zero = `<line x1="${X(0).toFixed(2)}" x2="${X(0).toFixed(2)}" y1="0" y2="24" stroke="var(--ink-3)" stroke-width="0.3"/>`;
    let cur = null;
    const capOf = (c, who) => !c ? "" : c.note ? `${who}: ${esc(c.note)} (${c.months} months)` : `${who}: middle ${pc(c.median)}` + ((L === "A" && cur === "CASH") ? `, ${c.months} months` : `, ahead of ${bench} in ${Math.round(c.share_ahead * 100)}% of ${c.months} months`);
    let html = `<div class="row hd"><span>Item</span><span>Lean now</span><span class="pl">Return over the next ${word(+h)} months: like now (blue overweight, red underweight, dark grey neutral) and all months (light grey)</span></div>`;
    items(L).forEach(it => { cur = it; const c = F[it][h], st = c.stance_now, col = st > 0 ? "var(--long)" : st < 0 ? "var(--short)" : "var(--ink-3)";
      const tip = `${nm(it)}, next ${h} months. ${capOf(c.same, "Like now")}. ${capOf(c.all, "All months")}.`;
      html += `<div class="row"><span>${esc(nm(it))}</span>${chip(st)}<span class="pl"><svg viewBox="0 0 100 24" preserveAspectRatio="none" height="24" role="img" aria-label="${esc(tip)}"><title>${esc(tip)}</title>${zero}${bar(c.same, 3, col)}${bar(c.all, 14, "var(--mid)")}</svg><div class="cap">${capOf(c.same, "Like now")}. ${capOf(c.all, "All")}.</div></span></div>`; });
    $("#vwFc").innerHTML = html;
    $("#vwFcNote").textContent = `Scale from ${pc(lo, 0)} to ${pc(hi, 0)}; the thin line is zero. The months counted are overlapping windows: neighbouring months share most of their future, so many months can come from a handful of episodes. Fewer than ${V.forecast.min_cases} past months with the same lean: too few cases. Past months only, whose windows have ended; the lean shown is for the end of ${mlong(N.month)}.`;
  }

  /* ---------------------------------------------------------------- (d) each view */
  function recLine(sb){ if (!sb) return ""; return `<b>${sg(sb.score_all)}</b> pts [${sg(sb.score_first)} / ${sg(sb.score_second)}], ${esc(labOf(sb))}`; }
  function sbRow(id, L){ return (V.scoreboard[L] || []).find(r => r.id === id); }
  function stanceStrip(v){
    let out = "";
    v.levels.forEach(L => { const s = N.stance(v.id, L), ds = darkSince(v.id, L);
      if (s == null){ out += `<span class="none">${esc(V.level_names[L])}: ${ds ? darkWords(ds) : "no stance this month"}</span>`; return; }
      const nz = items(L).map((it, j) => [it, s[j]]).filter(x => x[1] !== 0);
      if (!nz.length){ out += `<span class="none">${esc(V.level_names[L])}: neutral on every item</span>`; return; }
      out += "" + nz.map(([it, x]) => `<span class="${x > 0 ? "o" : "u"}" title="${esc(nm(it))}: ${x > 0 ? "overweight" : "underweight"} ${Math.abs(x) > 1 ? "(strong)" : ""}"><b>${esc(V.item_short[it])}</b>${x > 0 ? "+" : MINUS}${Math.abs(x)}</span>`).join(""); });
    const subs = (N.dark || []).filter(d => d.view === v.id && d.subrule && !(N.dark || []).some(x => x.view === v.id && x.level));
    if (subs.length) out += `<span class="none">${subs.map(d => esc(cap(V.sub_names[d.subrule] || d.subrule)) + ": source stopped since " + d.since).join("; ")}</span>`;
    return out;
  }
  function seesNow(v){
    const on = [], unread = [];
    v.subrules.forEach(sr => { const st = N.state(v.id, sr.id), P = V.plain[sr.id] || {};
      if (st == null){ const ds = darkSub(sr.id); unread.push(ds ? `${cap(V.sub_names[sr.id] || sr.id)}: source stopped since ${ds}` : `${cap(V.sub_names[sr.id] || sr.id)}: not readable this month`); }
      else if (st !== "off" && P[st]) on.push(P[st]); });
    let h = on.length ? `<ul>${on.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : unread.length === v.subrules.length ? `<p class="muted">No stance this month: none of its rules can be read.</p>` : `<p class="muted">None of its rules is on: it holds no tilt this month.</p>`;
    if (unread.length) h += `<ul>${unread.map(x => `<li class="q">${esc(x)}</li>`).join("")}</ul>`;
    return h;
  }
  function recordTable(v){
    return v.levels.map(L => { const r = sbRow(v.id, L); if (!r) return "";
      const d6 = r.describe.all["6"] || {}, d12 = r.describe.all["12"] || {};
      const clean = r.clean_label ? `<tr><td>After its publication date</td><td>${r.clean_months_12 != null ? num(r.clean_months_12) + " start months; " : ""}${r.clean_score != null ? sg(r.clean_score) + " pts" + (r.clean_ci90 ? ` (90% interval ${sg(r.clean_ci90[0])} to ${sg(r.clean_ci90[1])})` : "") + (r.clean_p_holm != null ? ", Holm p " + p3(r.clean_p_holm) : "") + (r.clean_faber_score != null ? `, on the paper's four items ${sg(r.clean_faber_score)}` : "") + "; " : ""}<span class="vw-lab">${esc(r.clean_label)}</span></td></tr>` : "";
      return `<h4>${esc(V.level_names[L])}</h4><table>
        <tr><td>All months</td><td><b>${sg(r.score_all)}</b> points more often right than a standing stance</td></tr>
        <tr><td>First half, second half</td><td>${sg(r.score_first)}, ${sg(r.score_second)}</td></tr>
        <tr><td>90% interval</td><td>${r.ci90 ? sg(r.ci90[0]) + " to " + sg(r.ci90[1]) : "not computed"} (bootstrap; not adjusted for the number of views tried)</td></tr>
        <tr><td>Adjusted p, ahead / behind</td><td>${r.label === "too few calls" || r.id === "B1" ? "not tested" : p3(r.p_ahead) + " / " + p3(r.p_behind)}</td></tr>
        <tr><td>Label</td><td><span class="vw-lab">${esc(labOf(r))}</span> ${esc(r.label_words || "")}</td></tr>${clean}
        <tr><td>Calls, hit rate</td><td>${d6.calls == null ? "–" : num(d6.calls)} at six months (${pl(d6.hit_rate, 0)} right), ${d12.calls == null ? "–" : num(d12.calls)} at twelve (${pl(d12.hit_rate, 0)})</td></tr>
        <tr><td>Same calls on shuffled items</td><td>${r.placebo_p == null ? "–" : "placebo p " + r.placebo_p.toFixed(3)}</td></tr></table>`; }).join("") +
      `<p class="vw-note">Placebo p: how often the same calls on randomly swapped items scored as well (low means the choice of items mattered). Adjusted p: how often chance alone would give a score this far from zero, adjusted for every view tried at the level. Holm p: the after-publication p-value adjusted for the number of views tested. ${esc(cap(V.hindsight))}; ${esc(V.replay_note)}.</p>`;
  }
  function renderViewsList(){
    $("#vwList").innerHTML = V.views.map(v => {
      const rec = v.levels.map(L => `${v.levels.length > 1 ? esc(V.level_names[L]) + ": " : ""}${recLine(sbRow(v.id, L))}`).join("<br>") + `<span class="lw">labels ${esc(V.hindsight)}</span>`;
      return `<details class="vw-v" id="v-${esc(v.id)}"><summary><div><h3>${esc(v.name)}</h3><p class="src">${esc(v.id)}. ${v.date ? "Published " + mlong(v.date) : "Written here (no publication date)"}</p></div>
        <div class="rec">${rec}</div><div class="vw-st">${stanceStrip(v)}</div></summary>
        <div class="vw-body"><div><h4>What it sees at the end of ${esc(mlong(N.month))}</h4>${seesNow(v)}<h4>Where it comes from</h4><p>${esc(v.source)}</p></div>
        <div><h4>Its record in the replay</h4>${recordTable(v)}</div></div></details>`; }).join("");
  }

  /* ---------------------------------------------------------------- (e) scoreboard */
  const COLS = [["name", "View", false], ["what", "Kind", true], ["score_all", "Score", false], ["ci", "90% interval", false],
                ["score_first", "First / second half", false], ["p_ahead", "Adjusted p ahead", true], ["label", "Label", false]];
  function second(r){ const d = r.describe && r.describe.second; if (!d || !d["6"]) return "";
    return `<div class="k">second half, six / twelve months: ${num(d["6"].calls)} / ${num(d["12"].calls)} calls, right ${pl(d["6"].hit_rate, 0)} / ${pl(d["12"].hit_rate, 0)}</div>`; }
  function renderScoreboard(){
    const L = S.sbL, rows = (V.scoreboard[L] || []).slice();
    const key = r => S.sk === "ci" ? (r.ci90 ? r.ci90[0] : null) : r[S.sk];
    rows.sort((a, b) => { const x = key(a), y = key(b); if (x == null) return 1; if (y == null) return -1; return typeof x === "string" ? S.sd * (x < y ? -1 : x > y ? 1 : 0) : S.sd * (x - y); });
    const all = rows.flatMap(r => [r.score_all, ...(r.ci90 || [])]).filter(x => x != null).concat([0]);
    const lo = Math.min(...all), hi = Math.max(...all), W = 170, X = v => 6 + (W - 12) * (v - lo) / ((hi - lo) || 1);
    const ci = r => r.ci90 ? `<svg width="${W}" viewBox="0 0 ${W} 16" height="16" role="img" aria-label="interval ${sg(r.ci90[0])} to ${sg(r.ci90[1])}"><title>90% interval ${sg(r.ci90[0])} to ${sg(r.ci90[1])}, score ${sg(r.score_all)}</title>
      <line x1="${X(0).toFixed(1)}" x2="${X(0).toFixed(1)}" y1="0" y2="16" stroke="var(--ink-3)" stroke-width="1"/>
      <line x1="${X(r.ci90[0]).toFixed(1)}" x2="${X(r.ci90[1]).toFixed(1)}" y1="8" y2="8" stroke="${r.what === "view" ? "var(--book)" : "var(--ink-3)"}" stroke-width="3" stroke-linecap="round"/>
      <circle cx="${X(r.score_all).toFixed(1)}" cy="8" r="4" fill="var(--ink)" stroke="var(--bg)" stroke-width="1.5"/></svg>` : `<span class="k">not computed</span>`;
    const th = COLS.map(([k, t, hs]) => `<th class="${["score_all", "score_first", "p_ahead"].includes(k) ? "n" : ""} ${hs ? "h-s" : ""}" ${S.sk === k ? `aria-sort="${S.sd < 0 ? "descending" : "ascending"}"` : ""}><button type="button" data-k="${k}">${t}</button></th>`).join("");
    const body = rows.map(r => `<tr class="${r.what !== "view" ? "base" : ""} ${r.id === "E1" ? "e1" : ""}"><td class="nm">${esc(r.name)} <span class="k">${esc(r.id)}</span></td><td class="h-s">${esc(r.what)}</td>
      <td class="n"><b>${sg(r.score_all)}</b><span class="vw-lab sm">${esc(labOf(r))}</span></td><td class="ci">${ci(r)}</td><td class="n hv">${sg(r.score_first)} / ${sg(r.score_second)}${second(r)}</td><td class="n h-s">${r.label === "too few calls" || r.id === "B1" ? "not tested" : p3(r.p_ahead)}</td><td><span class="vw-lab">${esc(labOf(r))}</span><span class="lw">${esc(r.label_words || V.hindsight)}</span></td></tr>`).join("");
    $("#vwSb").innerHTML = `<thead><tr>${th}</tr></thead><tbody>${body}</tbody>`;
    $("#vwSb").querySelectorAll("th button").forEach(b => b.addEventListener("click", () => { const k = b.dataset.k; if (S.sk === k) S.sd = -S.sd; else { S.sk = k; S.sd = k === "name" || k === "label" || k === "what" ? 1 : -1; } renderScoreboard(); }));
    const n = rows.filter(r => r.what === "view").length;
    $("#vwSbIntro").textContent = `Score: how many points more often a view's calls were right than a standing stance on the same items over the same months (the average of its six- and twelve-month records); zero is no better than always holding the same stance. ${cap(word(n))} views are scored here, with two baselines and two combinations. Every figure is from the one replay, ${V.hindsight}; ${V.replay_note}. Rows can be sorted by score; the order is not a ranking of skill.`;
    $("#vwSbNote").textContent = `Sorted by ${COLS.find(c => c[0] === S.sk)[1].toLowerCase()}; click a column to sort. The 90% interval comes from the bootstrap (history redrawn in blocks of months) and is not adjusted for the number of views tried, so an interval above zero is not evidence on its own: the label decides. The adjusted p-value is adjusted for every view tried at the level. "Undecided" means history cannot tell either way. The standing ranking (B1) is the yardstick and is not tested. Hit rates are not the score: the score takes out how often a standing stance would have been right. Scale from ${sg(lo)} to ${sg(hi)} points; the thin line is zero.`;
  }

  /* ---------------------------------------------------------------- (f) paper portfolio */
  function renderPaper(){
    const P = V.paper, Nw = N.paper, base = Nw.baseline, rec = P.record || {};
    const bt = Object.entries(base).map(([k, w]) => `${nm(k)} ${pl(w, 0)}`).join(" and ");
    $("#vwPpIntro").textContent = `The combined lean as a paper portfolio: start from ${bt} (the monitor portfolio's baseline) and tilt each asset class towards the lean. A holding cannot go below zero, so most underweights cannot be shown and the line mostly shows the overweights. It is a paper line beside the monitor portfolio and never replaces it; the monitor portfolio stays the baseline. Return in US dollars after costs, monthly. The tilts are small: on average ${P.tilts.mean_points.toFixed(0)} point of weight, ${P.tilts.max_points.toFixed(0)} at most.`;
    const its = V.items.A.filter(i => (Nw.views[i] || 0) > 0 || (base[i] || 0) > 0);
    const mx = Math.max(...its.map(i => Math.max(Nw.views[i] || 0, base[i] || 0)));
    const hold = `<h3 class="mh" style="margin-top:6px">What it holds for ${esc(mlong(addMonth(Nw.month, 1)))}</h3><div class="tw"><table><thead><tr><th>Asset class</th><th class="n">Paper portfolio</th><th class="n">Baseline</th></tr></thead><tbody>${its.map(i => `<tr><td>${esc(nm(i))}</td><td class="n"><span class="vw-w" style="width:${(60 * (Nw.views[i] || 0) / mx).toFixed(1)}px"></span>${pl(Nw.views[i] || 0, 1)}</td><td class="n"><span class="vw-w b" style="width:${(60 * (base[i] || 0) / mx).toFixed(1)}px"></span>${pl(base[i] || 0, 0)}</td></tr>`).join("")}</tbody></table></div><p class="vw-note">Set at the end of ${esc(mlong(Nw.month))} from the combined lean.</p>`;
    const hv = [["first", P.halves.first], ["second", P.halves.second]].filter(([k]) => rec[k]);
    const per = (k, rng) => { const r = rec[k]; const a = rng[0].slice(0, 4), b = rng[1] ? rng[1].slice(0, 4) : V.months[V.months.length - 1].slice(0, 4); return {lab: `${a} to ${b}`, r}; };
    const stat = (r, k, f) => r ? f(r[k]) : "–";
    const rows = [["Return a year", "annual_return", x => pl(x)], ["Volatility", "volatility", x => pl(x)], ["Sharpe ratio", "sharpe", x => x == null ? "–" : x.toFixed(3)], ["Worst fall", "worst_fall", x => pl(x)]];
    const cols = hv.map(([k, rng]) => per(k, rng));
    const half = c => `<table class="vw-pt"><thead><tr><th>${esc(c.lab)}</th><th class="n">Paper</th><th class="n">Baseline</th></tr></thead><tbody>${rows.map(([t, k, f]) => `<tr><td>${t}</td><td class="n">${stat(c.r.views, k, f)}</td><td class="n">${stat(c.r.baseline, k, f)}</td></tr>`).join("")}
      <tr><td>Difference in Sharpe ratio</td><td class="n" colspan="2">${c.r.paired ? sg(c.r.paired.dsr, 3) + "<br><span class=\"k\">p " + c.r.paired.p.toFixed(3) + "; 90% interval " + sg(c.r.paired.ci90[0], 3) + " to " + sg(c.r.paired.ci90[1], 3) + "</span>" : "–"}</td></tr></tbody></table>`;
    const recT = `<h3 class="mh" style="margin-top:6px">Its record in the replay</h3><div class="vw-pts">${cols.map(half).join("")}</div>
      <p class="vw-note">No difference shown: this is a described line, not a test, and with tilts this small it can barely differ. The baseline here prices 7-10 year Treasuries from month-end yields before the fund existed, so its Sharpe ratio (${cols.map(c => c.r.baseline.sharpe.toFixed(3)).join(" and ")}) differs from the monitor portfolio's own figure for the same mix (${P.part2_baseline.sharpe.toFixed(3)} in ${P.part2_baseline.period[0].slice(0, 4)} to ${P.part2_baseline.period[1].slice(0, 4)}), which uses monthly average yields. Months: ${cols.map(c => `${esc(c.lab)} ${c.r.views.months}`).join(", ")}. Live months: ${V.ledger && V.ledger.months.length ? "recorded from " + esc(mlong(V.ledger.months[0])) + "; no live month has a return yet" : "none yet"}. Written in 2026 with the history known.</p>`;
    $("#vwPp").innerHTML = `<div>${hold}</div><div>${recT}</div>`;
  }

  /* ---------------------------------------------------------------- (g) time machine */
  function ledgerStance(m, id, L){
    const rows = V.ledger && V.ledger.stances[m]; if (!rows) return undefined;
    const out = items(L).map(it => { const r = rows.find(x => x[0] === id && x[1] === L && x[2] === it); return r ? r[3] : null; });
    return out.every(x => x == null) ? null : out;
  }
  function tmMonths(){ const ms = V.months.slice(); if (V.ledger) V.ledger.months.forEach(m => { if (m > ms[ms.length - 1]) ms.push(m); }); return ms; }
  function stanceAt(m, id, L){
    const k = MI2[m];
    if (k != null){ if (id === "E1") return V.E1[L].stance[k] && V.E1[L].n_views[k] ? V.E1[L].stance[k] : null; const v = BYID[id]; return v.stance[L] ? v.stance[L][k] : undefined; }
    return ledgerStance(m, id, L);
  }
  function setTm(m){
    const ms = tmMonths(); if (!m) m = ms[ms.length - 1]; if (m < ms[0]) m = ms[0]; if (m > ms[ms.length - 1]) m = ms[ms.length - 1];
    S.tmM = m; $("#vwTmMonth").value = m; drawTm();
  }
  function drawTm(){
    const m = S.tmM, L = S.tmL, its = items(L), k = MI2[m];
    const head = `<thead><tr><th class="rn">View</th>${its.map(it => `<th title="${esc(nm(it))}">${esc(V.item_short[it])}</th>`).join("")}</tr></thead>`;
    const cell = x => x == null ? `<td class="c na">·</td>` : `<td class="c ${x > 0 ? "o" + Math.min(2, x) : x < 0 ? "u" + Math.min(2, -x) : ""}">${x === 0 ? "" : (x > 0 ? "+" : MINUS) + Math.abs(x)}</td>`;
    let body = views(L).map(v => { const s = stanceAt(m, v.id, L); return `<tr><td class="rn" title="${esc(v.name)}">${esc(v.id)} ${esc(v.name.split(" (")[0])}</td>${s == null ? its.map(() => `<td class="c na">·</td>`).join("") : its.map((_, j) => cell(s[j])).join("")}</tr>`; }).join("");
    const e1 = stanceAt(m, "E1", L);
    body += `<tr class="e1"><td class="rn">Combined lean</td>${e1 == null ? its.map(() => `<td class="c na">·</td>`).join("") : its.map((_, j) => cell(e1[j])).join("")}</tr>`;
    const F = V.fwd[L];
    ["6", "12"].forEach(h => { const R = F[h], Mv = k == null ? null : R.M[k];
      body += `<tr class="out"><td class="rn">Next ${word(+h)} months${Mv == null ? "" : " (middle " + pc(Mv, 0) + ")"}</td>${its.map(it => { const r = k == null ? null : R.R[it][k];
        if (r == null) return `<td>–</td>`; const c = Mv == null ? "" : r > Mv ? "ab" : r < Mv ? "bl" : ""; return `<td class="${c}" title="${esc(nm(it))}: ${pc(r)} over the next ${h} months${Mv == null ? "" : "; middle of the group " + pc(Mv)}">${pc(r, 0)}</td>`; }).join("")}</tr>`; });
    $("#vwTm").innerHTML = head + `<tbody>${body}</tbody>`;
    $("#vwTmLead").innerHTML = `What each view said at the end of <b>${esc(mlong(m))}</b>${k == null ? " (live record)" : ""}.`;
    $("#vwTmNote").textContent = `Blue: overweight, red: underweight (darker: the stronger stance); a dot: no stance that month. The last two rows are what each item returned afterwards; blue figures beat the middle of the group, red ones trailed it. A dash: the window has not ended or the item has no prices then.`;
  }
  function renderTm(){
    const ms = tmMonths(); $("#vwTmMonth").min = ms[0]; $("#vwTmMonth").max = ms[ms.length - 1];
    $("#vwTmMonth").addEventListener("change", e => { if (/^\d{4}-\d{2}$/.test(e.target.value)) setTm(e.target.value); });
    document.querySelectorAll("[data-vstep]").forEach(b => b.addEventListener("click", () => setTm(addMonth(S.tmM, +b.dataset.vstep))));
    ctl($("#vwTmL"), [["A", V.level_names.A], ["B", V.level_names.B]], S.tmL, k => { S.tmL = k; drawTm(); });
    const R12 = V.fwd.A["12"].M; let k = R12.length - 1; while (k > 0 && R12[k] == null) k--;
    setTm(V.months[k]);
  }

  /* ---------------------------------------------------------------- live record, context */
  function renderLive(){
    const G = V.ledger;
    if (!G || !G.months.length){ $("#vwLive").textContent = `Every month-end the stance of every view, both baselines and both combinations is written to a record that is only ever added to (branch monitor-record). That record is not part of this build yet.`; return; }
    const first = G.months[0], ap = G.appended[first];
    const due6 = addMonth(ap.slice(0, 7), 6);
    $("#vwLive").textContent = `Every month-end the stance of every view, both baselines and both combinations is written to a record that is only ever added to. Recorded so far: ${G.months.map(mlong).join(", ")} (${num(G.rows)} rows; the first written on ${ap}). A live call is measured from the close of the day its row was written, not from the month-end. Scored live calls: none yet; the first six-month windows end in ${mlong(due6)}. Until the first live review, nothing on this page changes because of the live record.`;
  }
  function renderCtx(){ $("#vwCtx").innerHTML = (V.context_not_scored || []).map(x => `<li>${esc(x)}: not scored.</li>`).join(""); }

  /* ---------------------------------------------------------------- entry */
  function render(){
    V = (typeof D !== "undefined" && D) ? D.views : null;
    const root = document.getElementById("vw-root");
    if (!V){ if (root) root.insertAdjacentHTML("beforeend", `<p class="mon-empty">The views data is not part of this build yet.</p>`); return; }
    V.views.forEach(v => BYID[v.id] = v); V.months.forEach((m, i) => MI2[m] = i);
    N = nowState();
    $("#vwNViews").textContent = cap(word(V.views.length));
    $("#vwAsof").innerHTML = `Stances at the end of <b>${esc(mlong(N.month))}</b>, from the board as it was known then${N.live ? " (live record)" : ""}. ${esc(cap(V.hindsight))}: the record below is a replay, not a test.`;
    renderLean(); renderReadings();
    ctl($("#vwFcH"), [["6", "Six months"], ["12", "Twelve months"]], S.fcH, k => { S.fcH = k; renderForecast(); });
    ctl($("#vwFcL"), [["A", V.level_names.A], ["B", V.level_names.B]], S.fcL, k => { S.fcL = k; renderForecast(); });
    renderForecast(); renderViewsList();
    $("#vwHeadline").textContent = V.headline.text;
    ctl($("#vwSbL"), [["A", V.level_names.A], ["B", V.level_names.B]], S.sbL, k => { S.sbL = k; renderScoreboard(); });
    renderScoreboard();
    $("#vwFlags").innerHTML = V.flags.map(f => `<li>${esc(f)}</li>`).join("");
    renderPaper(); renderTm(); renderLive(); renderCtx();
    document.title = "Macro views - The Macro Book";
  }
  return render;
})();
function drawViews(){ /* every chart uses the theme's CSS variables: nothing to redraw on a theme or width change */ }

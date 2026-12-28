// Render check of risk2Block (gm_site/web/strategy.js) with invented data (checker SHOULD 3, plant S5): prints the
// table cells as JSON for tests/gm_site_smoke.py, which recomputes worst month and worst fall by hand.
// node tests/gm_site_risk2_render.js STRATEGY_JS DATA_JSON
const fs = require("fs");
const src = fs.readFileSync(process.argv[2], "utf8");
const D = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const MON = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const mlab = m => MON[+m.slice(5, 7) - 1] + " " + m.slice(0, 4);
const spct = (x, d) => (x >= 0 ? "+" : "") + (100 * x).toFixed(d) + "%";
const pct = (x, d) => (100 * x).toFixed(d == null ? 1 : d) + "%";
const $$ = () => [], $ = () => ({});
eval(src + "\nglobalThis.__h = risk2Block();");
const h = globalThis.__h;
const rows = [...h.matchAll(/<tr><td>([^<]*)<\/td><td class="n[^"]*"[^>]*>([^<]*)<\/td><td class="n[^"]*"[^>]*>([^<]*)<\/td><\/tr>/g)].map(m => [m[1], m[2], m[3]]);
console.log(JSON.stringify({len: h.length, rows: rows, nan: /NaN|undefined/.test(h), html: h}));

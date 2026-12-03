import sys, json, math, collections, statistics
from bisect import bisect_right, bisect_left
sys.path.insert(0, 'pipeline'); import funds as F
fg = json.load(open('data/funds/figi.json'))
d = json.load(open('data/funds/funds.json'))
latest = json.load(open('data/funds/latest.json'))
shown = [(f['name'], f['cik'], f) for f in d['funds'] + d['honorary']]

def qavg_ratio(k, q):
    """mean adjusted close over the quarter / adjusted close at the quarter end (basis-free)."""
    ds, cs = F.series(k)
    if not ds: return None
    a = F.prevq(q)
    i, j = bisect_right(ds, a), bisect_right(ds, q)
    if j - i < 20 or ds[j-1] < (F.date.fromisoformat(q) - F.timedelta(days=7)).isoformat(): return None
    return (sum(cs[i:j]) / (j - i)) / cs[j-1]

def cost_engine(h, mode):
    """mode 'end' = buys at quarter-end 13F price; 'avg' = buys at the quarter's average price.
    identity = security key when known (CUSIP changes carry over); splits from the price series."""
    ps = sorted(h); pos = {}
    for q in ps:
        rows = {}
        for r in h[q]['rows']:
            if r[4] <= 0 or r[3] <= 0: continue
            k = F.security(r[0], fg, r[1])[0]
            key = k or ('C:' + r[0])
            x = rows.setdefault(key, {'sh': 0.0, 'v': 0.0, 'k': k})
            x['sh'] += r[4]; x['v'] += r[3]
        for key in list(pos):
            if key not in rows: del pos[key]
        for key, x in rows.items():
            sh, px = x['sh'], x['v'] / x['sh']
            adj = F.close_on(x['k'], q)[0] if x['k'] else None
            fac = px / adj if adj else None                 # cumulative split factor still to come after q
            bpx = px
            if mode == 'avg' and x['k']:
                ra = qavg_ratio(x['k'], q)
                if ra: bpx = px * ra
            if key not in pos:
                pos[key] = {'sh': sh, 'cost': bpx, 'px': px, 'fac': fac, 'first': q}; continue
            p = pos[key]
            s = None
            if fac and p['fac']:
                s = p['fac'] / fac                          # shares multiply by s between the two quarter ends
                if abs(math.log(s)) < 0.12: s = None
            else:
                ratio = sh / p['sh']
                if (ratio >= 1.9 or ratio <= 0.55) and abs(math.log((px / p['px']) * ratio)) < math.log(1.10): s = ratio
            if s:
                p['sh'] *= s; p['cost'] /= s
            if sh > p['sh'] * 1.0001:
                p['cost'] = (p['cost'] * p['sh'] + bpx * (sh - p['sh'])) / sh
            p['sh'], p['px'], p['fac'] = sh, px, fac
    return pos

print('%-26s %9s %9s %9s   %s' % ('fund', 'live P&L', 'fixed/end', 'fixed/avg', 'biggest position cost changes (live -> fixed/avg)'))
for name, cik, f in shown:
    h = F.holdings(cik); last = max(h)
    res = {}
    for mode in ('end', 'avg'):
        pos = cost_engine(h, mode)
        num = den = 0
        for key, p in pos.items():
            k = key if not key.startswith('C:') else None
            # latest price on the last 13F's share basis = adjusted last close x factor
            ds, cs = F.series(k) if k else ([], [])
            if not ds or not p['fac']: continue
            lp = cs[-1] * p['fac']
            num += p['sh'] * lp; den += p['sh'] * p['cost']
        res[mode] = (num / den - 1, pos)
    # per-position comparison for the 6 largest
    tot = f['pf']['value']; ch = []
    for x in f['pf']['rows'][:8]:
        k = F.security(x['cu'], fg, x['n'])[0]
        p = res['avg'][1].get(k or 'C:' + x['cu'])
        pe = res['end'][1].get(k or 'C:' + x['cu'])
        if p and x['cost']:
            ch.append('%s %.0f->%.0f/%.0f' % (x['t'], x['cost'], pe['cost'], p['cost']))
    print('%-26s %8.0f%% %8.0f%% %8.0f%%   %s' % (name[:26], 100*f['pf']['pl'], 100*res['end'][0], 100*res['avg'][0], '  '.join(ch)))

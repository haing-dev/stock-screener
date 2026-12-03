import sys, json, math, collections, statistics, glob, os, csv
sys.path.insert(0, 'pipeline'); import funds as F
fg = json.load(open('data/funds/figi.json'))
d = json.load(open('data/funds/funds.json'))
latest = json.load(open('data/funds/latest.json'))
F.LAST_Q = d['last_q']
shown = [(f['name'], f['cik'], f) for f in d['funds'] + d['honorary']]
# --- consensus split factor per (key, quarter) across every stored filer
cons = collections.defaultdict(list)
for p in glob.glob('data/funds/13f/*'):
    cik = os.path.basename(p)
    for q, j in F.holdings(cik).items():
        if q < '2020-12-31': continue
        for r in j['rows']:
            if r[3] <= 0 or r[4] <= 0: continue
            k = F.security(r[0], fg, r[1])[0]
            if not k: continue
            adj = F.close_on(k, q)[0]
            if adj: cons[(k, q)].append((r[3] / r[4]) / adj)
print('== D. filer data errors in top-20 weights (13F price vs every other filer for the same stock and quarter)')
errs = []
for name, cik, f in shown:
    h = F.holdings(cik)
    for a in sorted(h):
        if a < F.WINDOW_FROM or F.nextq(a) > F.LAST_Q: continue
        rows = F.top20(h[a]['rows']); tot = sum(r[3] for r in rows)
        for r in rows:
            k = F.security(r[0], fg, r[1])[0]
            if not k or (k, a) not in cons or len(cons[(k, a)]) < 3: continue
            adj = F.close_on(k, a)[0]; mine = (r[3] / r[4]) / adj; med = statistics.median(cons[(k, a)])
            if abs(math.log(mine / med)) > math.log(1.15):
                x = F.qret(k, a, F.nextq(a))
                errs.append((round(r[3] / tot, 3), name[:14], a, r[1][:22], 'x%.3g' % (mine / med), 'true weight if shares right %.3f' % (r[3] / tot * med / mine), 'next-q return %.2f' % x))
for e in sorted(errs, reverse=True)[:25]: print('  ', e)
print('  total flagged rows:', len(errs))
print('\n== E. splits after the latest quarter end (13F quarter-end price vs series on that day) for current holdings')
for name, cik, f in shown:
    for x in f['pf']['rows']:
        k = F.security(x['cu'], fg, x['n'])[0]
        if not k or not x['qpx']: continue
        adj = F.close_on(k, f['pf']['period'])[0]; ds, cs = F.series(k)
        if not adj: continue
        fac = x['qpx'] / adj
        if abs(math.log(fac)) > 0.12 or (x['px'] and abs(math.log(x['px'] / cs[-1])) > 0.12):
            print('   %-14s %-6s w %.1f%% 13F px %.2f series@qend %.2f latest shown %.2f series last %.2f (%s) -> since shown %s, series says %+.0f%%' % (
                name[:14], x['t'], 100*x['w'], x['qpx'], adj, x['px'] or 0, cs[-1], ds[-1], '%+.0f%%' % (100*x['since']) if x['since'] is not None else None, 100*(cs[-1]/adj-1)))
print('\n== F. accumulation recomputed with company identity (CUSIP changes merged)')
acc = collections.defaultdict(lambda: {'new': [], 'add': [], 'n': ''})
for name, cik, f in shown:
    h = F.holdings(cik); ps = sorted(h); a, b = ps[-2], ps[-1]
    def agg(q):
        o = {}
        for r in h[q]['rows']:
            k = F.security(r[0], fg, r[1])[0] or 'C:' + r[0][:6]
            x = o.setdefault(k, [0.0, r[1]]); x[0] += r[4]
        return o
    A, B = agg(a), agg(b)
    for k, (sh, nm) in B.items():
        acc[k]['n'] = nm
        if k not in A: acc[k]['new'].append(name[:10])
        elif sh > A[k][0] * 1.005: acc[k]['add'].append(name[:10])
fix = {k: v for k, v in acc.items() if len(v['new']) + len(v['add']) >= 2}
live = {(a['t'] or a['n']): a for a in d['intel']}
print('   live table rows:', len(d['intel']), '| with company identity:', len(fix))
for a in d['intel']:
    key = [k for k, v in acc.items() if v['n'][:12].upper() == a['n'][:12].upper() or k == 'T:' + (a['t'] or '')]
    v = acc[key[0]] if key else None
    lb = a['buyers']; fb = (len(v['new']) + len(v['add'])) if v else None
    if fb != lb: print('   CHANGED %-6s live buyers %d (new %d) -> %s (new %s)' % (a['t'], lb, len(a['new']), fb, len(v['new']) if v else None))
print('\n== G. benchmark series: price or total return?')
for t in ('SPY', 'XBI'):
    ds, cs = F.closes(t)
    import bisect
    for q in ('2021-12-31', '2023-12-29', '2024-12-31'):
        i = bisect.bisect_right(ds, q) - 1; print('  ', t, ds[i], round(cs[i], 2))

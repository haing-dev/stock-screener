import sys, json, math, collections, statistics
sys.path.insert(0, 'pipeline'); import funds as F
fg = json.load(open('data/funds/figi.json'))
d = json.load(open('data/funds/funds.json'))
F.LAST_Q = d['last_q']
shown = [(f['name'], f['cik']) for f in d['funds'] + d['honorary']]
print('last_q', d['last_q'], 'q5', d['q5'], 'period', d['period'], 'latest', d['latest'])
# 1-3: price identity, stale series, dropped weight
bad_ratio = []; stale = []; drop = collections.defaultdict(float); tot_w = 0; ok_w = 0; split_w = 0
for name, cik in shown:
    h = F.holdings(cik)
    for a in sorted(h):
        if a < F.WINDOW_FROM: continue
        b = F.nextq(a)
        if b > F.LAST_Q: continue
        rows = F.top20(h[a]['rows']); tot = sum(r[3] for r in rows)
        for r in rows:
            w = r[3] / tot; tot_w += w
            k, t, nm = F.security(r[0], fg, r[1])
            pa, da = F.close_on(k, a) if k else (None, None)
            pb, db = F.close_on(k, b) if k else (None, None)
            if not pa or not pb:
                drop[(name, a)] += w; continue
            ipx = r[3] / r[4]
            ratio = ipx / pa
            if abs(math.log(ratio)) < math.log(1.08): ok_w += w
            else:
                # clean split factor?
                near = min([1/50,1/40,1/30,1/25,1/20,1/15,1/12,1/10,1/8,1/6,1/5,1/4,1/3,1/2,2/3,1.5,2,3,4,5,10], key=lambda s: abs(math.log(ratio/s)))
                if abs(math.log(ratio/near)) < math.log(1.08): split_w += w
                else: bad_ratio.append((round(w,3), name[:14], a, r[1][:22], t, k[:12], round(ipx,2), round(pa,2), round(ratio,3)))
            if da < (F.date.fromisoformat(a) - F.timedelta(days=7)).isoformat() or db < (F.date.fromisoformat(b) - F.timedelta(days=7)).isoformat():
                stale.append((round(w,3), name[:14], a, r[1][:22], t, da, db, round(pb/pa-1,3)))
print('holding-quarters weight: 13F price = series price %.1f%%, differs by a clean split factor %.1f%%, other %.1f%%, no price %.1f%%' % (
    100*ok_w/tot_w, 100*split_w/tot_w, 100*sum(x[0] for x in bad_ratio)/tot_w, 100*sum(drop.values())/tot_w))
print('\nMISMATCH (weight, fund, quarter, 13F name, ticker, key, 13F px, series px, ratio):', len(bad_ratio))
for x in sorted(bad_ratio, reverse=True)[:40]: print(' ', x)
print('\nSTALE series at start or end (weight, fund, start q, name, ticker, date used at start, date used at end, return):', len(stale))
for x in sorted(stale, reverse=True)[:40]: print(' ', x)
print('\nDROPPED weight by fund-quarter (top):')
for k, v in sorted(drop.items(), key=lambda x: -x[1])[:15]: print(' ', k, round(v,3))

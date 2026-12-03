import sys, json, math, collections, statistics
sys.path.insert(0, 'pipeline'); import funds as F
fg = json.load(open('data/funds/figi.json'))
d = json.load(open('data/funds/funds.json'))
latest = json.load(open('data/funds/latest.json'))
shown = [(f['name'], f['cik'], f) for f in d['funds'] + d['honorary']]
print('== A. history available for cost (first stored 13F), gaps')
for name, cik, f in shown:
    h = F.holdings(cik); ps = sorted(h)
    allq = F.qends(ps[0], ps[-1]); gaps = [q for q in allq if q not in h]
    print('  %-28s first %s  filings %d  missing quarters %s' % (name[:28], ps[0], len(ps), gaps))
print('\n== B. split heuristic triggers (same CUSIP, share jump offset by price) vs what the price series says')
trig = []; cusip_change = []; 
for name, cik, f in shown:
    h = F.holdings(cik); ps = sorted(h)
    for i in range(1, len(ps)):
        a, b = ps[i-1], ps[i]
        ra = {r[0]: r for r in h[a]['rows']}; rb = {r[0]: r for r in h[b]['rows']}
        for cu, r in rb.items():
            if cu in ra and ra[cu][4] and r[4] and ra[cu][3] > 0 and r[3] > 0:
                ratio = r[4]/ra[cu][4]; pa = ra[cu][3]/ra[cu][4]; pb = r[3]/r[4]
                if (ratio >= 1.9 or ratio <= 0.55) and abs(math.log((pb/pa)*ratio)) < math.log(1.6):
                    k = F.security(cu, fg, r[1])[0]
                    sa, sb = (F.close_on(k, a)[0], F.close_on(k, b)[0]) if k else (None, None)
                    # series-implied split between a and b: factor f(q) = 13F px / adjusted px
                    imp = (pa/sa)/(pb/sb) if sa and sb else None
                    trig.append((name[:12], b, r[1][:22], round(ratio,3), round(pb/pa,3), None if imp is None else round(imp,3)))
        # CUSIP change: same security key under a new CUSIP while old CUSIP disappears
        ka = collections.defaultdict(list)
        for cu, r in ra.items():
            k = F.security(cu, fg, r[1])[0]
            if k: ka[k].append(cu)
        for cu, r in rb.items():
            if cu in ra: continue
            k = F.security(cu, fg, r[1])[0]
            if k and k in ka and not any(c in rb for c in ka[k]):
                cusip_change.append((name[:12], b, r[1][:24], ka[k][0], cu, round(r[3]/sum(x[3] for x in h[b]['rows']),3)))
print('  triggers:', len(trig), '(fund, quarter, name, share ratio, 13F price ratio, split implied by price series [= share ratio if a real split, 1.0 if not])')
real = [t for t in trig if t[5] is not None and abs(math.log(t[5]/t[3])) < 0.15]
false = [t for t in trig if t[5] is not None and abs(math.log(t[5])) < 0.15]
print('   confirmed real splits', len(real), '| NOT a split per price series (false trigger)', len(false), '| unknown', len(trig)-len(real)-len(false))
for t in false: print('     FALSE', t)
for t in trig:
    if t not in real and t not in false: print('     ?', t)
print('\n== C. CUSIP changed for the same company (cost reset + shown as sold/new):', len(cusip_change))
by_q = collections.Counter((c[0], c[1]) for c in cusip_change)
for k, v in by_q.most_common(12): print('    ', k, v)
lastq = d['period']
for c in cusip_change:
    if c[1] == lastq: print('     LATEST QUARTER', c)

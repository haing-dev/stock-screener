# Checker's descriptive look at HISTORICAL base rates (1990-2025 origins) of some events_v1 events.
# Nothing live; in-sample conditional rates (illustration of how much the sheet's state reveals).
import pandas as pd, numpy as np, sys
MD, SD = sys.argv[1], sys.argv[2]
rd = lambda p: pd.read_csv(p, parse_dates=['date']).set_index('date')['value'].apply(pd.to_numeric, errors='coerce').dropna()
g = rd(MD+'/D__GSPC.csv'); nyse = g.index
vix = rd(MD+'/VIXCLS.csv'); d10 = rd(MD+'/DGS10.csv'); d2 = rd(SD+'/DGS2.csv')
cpi = rd(MD+'/CPILFENS.csv'); ur = rd(MD+'/UNRATE_FR.csv')
spy = rd(SD+'/D_SPY.csv'); ief = rd(SD+'/D_IEF.csv')
def asof(s, d):
    s2 = s[:d]
    return s2.iloc[-1] if len(s2) and (d - s2.index[-1]).days <= 5 else np.nan
orig = nyse[(nyse >= '1990-01-02') & (nyse <= '2025-11-28')]
idx = {d:i for i,d in enumerate(nyse)}
def brier(p,y): return np.mean((p-y)**2)
def report(name, y, cond):
    y = np.asarray(y, float); cond = np.asarray(cond)
    ok = ~np.isnan(y); y=y[ok]; c=cond[ok]
    u = y.mean(); bu = brier(np.full_like(y,u), y)
    pc = np.zeros_like(y)
    for v in np.unique(c): pc[c==v] = y[c==v].mean()
    bc = brier(pc, y)
    print(f"{name:34s} n={len(y):5d} usual={u:.3f}  cond-skill={1-bc/bu:+.3f}  rates by state: " + ", ".join(f"{v}:{y[c==v].mean():.2f}(n{(c==v).sum()})" for v in np.unique(c)))
for h in (20, 63, 252):
    Y = {k: [] for k in ['dn10','dn4','vix25','y10up','y10up25','fall3']}; C = {k: [] for k in Y}
    for o in orig:
        i = idx[o]
        if i+h >= len(nyse): break
        e = nyse[i+h]; b = nyse[i-252] if i>=252 else None
        r = g.iloc[i+h]/g.iloc[i]-1; tr = np.sign(g.iloc[i]-g.iloc[i-252]) if b is not None else 0
        Y['dn10'].append(r < -0.10); C['dn10'].append('up' if tr>=0 else 'dn')
        Y['dn4'].append(r <= -0.04); C['dn4'].append('up' if tr>=0 else 'dn')
        w = vix[(vix.index>o)&(vix.index<=e)]; v0 = asof(vix,o)
        Y['vix25'].append(float(w.max()>25) if len(w) else np.nan); C['vix25'].append(f"vix0>25:{v0>25}")
        a,bb = asof(d10,e), asof(d10,o)
        Y['y10up'].append(float(a>bb) if not np.isnan(a+bb) else np.nan); C['y10up'].append('x')
        Y['y10up25'].append(float(a-bb>=0.25) if not np.isnan(a+bb) else np.nan); C['y10up25'].append('x')
        if h==20:
            gg = g.iloc[i:i+21].values; dd = 1-gg/np.maximum.accumulate(gg)
            Y['fall3'].append(dd.max()>0.03); C['fall3'].append(f"vix0>20:{v0>20}")
    print(f"--- horizon {h} NYSE days")
    report('C3_SPX_DOWN10 (trend reading)', Y['dn10'], C['dn10'])
    report('C2_SPX_DOWN4 (trend reading)', Y['dn4'], C['dn4'])
    report('C3_VIX_ABOVE25 (state VIX(o)>25)', Y['vix25'], C['vix25'])
    report('C1_Y10_UP (unconditional)', Y['y10up'], C['y10up'])
    report('C2_Y10_UP25 (unconditional)', Y['y10up25'], C['y10up25'])
    if h==20: report('C4_FALL3_IN_4W (state VIX(o)>20)', Y['fall3'], C['fall3'])
# CPI events: rule m_d = latest month with last day + 15 <= d
def mrule(d, lag):
    m = (pd.Timestamp(d) - pd.Timedelta(days=lag)).to_period('M') - 1
    # month m counts when last day of m + lag <= d
    while (m+1).end_time.normalize() + pd.Timedelta(days=lag) <= pd.Timestamp(d): m = m+1
    while m.end_time.normalize() + pd.Timedelta(days=lag) > pd.Timestamp(d): m = m-1
    return m
cpim = cpi.copy(); cpim.index = cpim.index.to_period('M'); q = 100*(cpim/cpim.shift(12)-1)
urm = ur.copy(); urm.index = urm.index.to_period('M'); gap = urm - urm.rolling(12).min().shift(1)
for h in (20, 63):
    Yge, Cge, Yup, Cup, Yj, Cj, known = [], [], [], [], [], [], 0
    for o in orig:
        i = idx[o]
        if i+h >= len(nyse): break
        e = nyse[i+h]
        m0, mh = mrule(o,15), mrule(e,15)
        if m0 in q.index and mh in q.index and not np.isnan(q[m0]) and not np.isnan(q[mh]):
            Yge.append(q[mh] >= 3.0); Cge.append(f"q0>=3:{q[m0]>=3.0} same_m:{mh==m0}")
            if mh != m0: Yup.append(q[mh] > q[m0]); Cup.append(f"trend:{np.sign(q[m0]-q[m0-12])}")
        if h==63:
            m0, mh = mrule(o,7), mrule(e,7)
            if m0 in gap.index and mh in gap.index and not np.isnan(gap[m0]) and not np.isnan(gap[mh]):
                Yj.append(gap[mh] >= 0.5); Cj.append(f"g0>=0.5:{gap[m0]>=0.5}")
    print(f"--- monthly events, horizon {h}")
    report('C2_CORE_CPI_GE3 (state + same month)', Yge, Cge)
    report('C1_CORE_CPI_UP (trend reading)', Yup, Cup)
    if h==63: report('C5_JOBLESS_GAP 13w (state g0>=0.5)', Yj, Cj)
# daily stock-bond correlation sign persistence (C3_STOCK_BOND_CORR_D 4w)
rs, rb = spy.pct_change(), ief.pct_change()
Yc, Cc = [], []
for o in orig:
    i = idx[o]
    if o < pd.Timestamp('2003-08-01') or i+20 >= len(nyse): continue
    w1 = nyse[i+1:i+21]; w0 = nyse[i-62:i+1]
    a = pd.concat([rs, rb], axis=1).dropna()
    f = a.loc[a.index.isin(w1)]; p = a.loc[a.index.isin(w0)]
    if len(f) < 15 or len(p) < 50: continue
    Yc.append(f.corr().iloc[0,1] > 0); Cc.append(f"prev>0:{p.corr().iloc[0,1]>0}")
report('C3_STOCK_BOND_CORR_D 4w (prev 63d sign)', Yc, Cc)

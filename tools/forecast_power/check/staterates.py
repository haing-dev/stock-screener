import pandas as pd, numpy as np, sys
MD, SD = sys.argv[1], sys.argv[2]
rd = lambda p: pd.read_csv(p, parse_dates=['date']).set_index('date')['value'].apply(pd.to_numeric, errors='coerce').dropna()
g = rd(MD+'/D__GSPC.csv'); nyse = g.index; idx={d:i for i,d in enumerate(nyse)}
cpi = rd(MD+'/CPILFENS.csv'); vix = rd(MD+'/VIXCLS.csv')
orig = nyse[(nyse >= '1990-01-02') & (nyse <= '2025-11-28')]
cpim = cpi.copy(); cpim.index = cpim.index.to_period('M'); q = 100*(cpim/cpim.shift(12)-1); mm = 100*np.log(cpim/cpim.shift(1))
def mrule(d, lag):
    m = pd.Timestamp(d).to_period('M')
    while m.end_time.normalize() + pd.Timedelta(days=lag) > pd.Timestamp(d): m = m-1
    return m
def rep(name,Y,C):
    Y=np.array(Y,float);C=np.array(C);u=Y.mean();bu=np.mean((u-Y)**2);pc=np.zeros_like(Y)
    for v in np.unique(C): pc[C==v]=Y[C==v].mean()
    print(f"{name:45s} n={len(Y)} usual={u:.3f} Brier(usual)={bu:.4f} cond-skill={1-np.mean((pc-Y)**2)/bu:+.3f}")
Y,Ct,Cb=[],[],[]
for o in orig:
    i=idx[o]; e=nyse[i+20]; m0,mh=mrule(o,15),mrule(e,15)
    if mh==m0 or mh not in q.index or np.isnan(q.get(mh,np.nan)) or np.isnan(q.get(m0,np.nan)): continue
    Y.append(q[mh]>q[m0]); Ct.append(np.sign(q[m0]-q[m0-12]))
    # base effect: the monthly change that drops out (m0+1-12) vs mean of last 3 monthly changes
    Cb.append(np.sign(mm[m0-2:m0].mean()*1 - mm[m0+1-12]) if (m0+1-12) in mm.index else 0)
rep('C1_CORE_CPI_UP 4w, draft trend reading',Y,Ct); rep('C1_CORE_CPI_UP 4w, base-effect reading',Y,Cb)
# VIX above 25: draft trend reading vs state reading
for h in (20,63):
    Y,Ct,Cs=[],[],[]
    for o in orig:
        i=idx[o]; e=nyse[i+h]; w=vix[(vix.index>o)&(vix.index<=e)]
        v0=vix[:o]; v1=vix[:nyse[i-252]] if i>=252 else None
        if len(w)==0 or v1 is None or len(v1)==0: continue
        Y.append(w.max()>25); Ct.append(np.sign(v0.iloc[-1]-v1.iloc[-1])); Cs.append(v0.iloc[-1]>25)
    rep(f'C3_VIX_ABOVE25 h={h}, draft trend reading',Y,Ct); rep(f'C3_VIX_ABOVE25 h={h}, state VIX(o)>25',Y,Cs)
# C2_CORE_CPI_GE3 at 4 weeks: drafted trend reading (sign of q(m_0) - q(m_0-12)) against the state reading (q(m_0) >= 3)
Y,Ct,Cs=[],[],[]
for o in orig:
    i=idx[o]; e=nyse[i+20]; m0,mh=mrule(o,15),mrule(e,15)
    if mh not in q.index or m0 not in q.index or np.isnan(q.get(mh,np.nan)) or np.isnan(q.get(m0,np.nan)) or np.isnan(q.get(m0-12,np.nan)): continue
    Y.append(q[mh]>=3.0); Ct.append(q[m0]-q[m0-12]>=0); Cs.append(q[m0]>=3.0)
rep('C2_CORE_CPI_GE3 4w, draft trend reading',Y,Ct); rep('C2_CORE_CPI_GE3 4w, state q(m_0)>=3',Y,Cs)

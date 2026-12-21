# NYSE calendar 2027-2031 (rule-based holidays) and overlap of successive cycles' 4-week windows.
import datetime as dt
def nth_wd(y,m,wd,n):
    d=dt.date(y,m,1); 
    while d.weekday()!=wd: d+=dt.timedelta(1)
    return d+dt.timedelta(7*(n-1))
def last_wd(y,m,wd):
    d=dt.date(y,m+1,1)-dt.timedelta(1) if m<12 else dt.date(y,12,31)
    while d.weekday()!=wd: d-=dt.timedelta(1)
    return d
def easter(y):
    a=y%19;b=y//100;c=y%100;d=b//4;e=b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30;i=c//4;k=c%4
    l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451;mo=(h+l-7*m+114)//31;da=((h+l-7*m+114)%31)+1
    return dt.date(y,mo,da)
def obs(d):
    if d.weekday()==5: return d-dt.timedelta(1)
    if d.weekday()==6: return d+dt.timedelta(1)
    return d
H=set()
for y in range(2027,2032):
    nyd=dt.date(y,1,1)
    if nyd.weekday()==6: H.add(dt.date(y,1,2))
    elif nyd.weekday()!=5: H.add(nyd)   # NYSE does not observe Sat New Year on Fri Dec 31
    H|={nth_wd(y,1,0,3),nth_wd(y,2,0,3),easter(y)-dt.timedelta(2),last_wd(y,5,0),obs(dt.date(y,6,19)),obs(dt.date(y,7,4)),nth_wd(y,9,0,1),nth_wd(y,11,3,4),obs(dt.date(y,12,25))}
days=[]; d=dt.date(2026,12,1)
while d<dt.date(2032,1,1):
    if d.weekday()<5 and d not in H: days.append(d)
    d+=dt.timedelta(1)
pos={d:i for i,d in enumerate(days)}
def origin(run):  # latest NYSE day earlier than run date
    d=run-dt.timedelta(1)
    while d not in pos: d-=dt.timedelta(1)
    return d
def third_fri(y,m): return nth_wd(y,m,4,3)
def X_of(o):
    y,m=o.year,o.month
    while True:
        t=third_fri(y,m)
        if t>o:
            while t not in pos: t-=dt.timedelta(1)
            return t
        m+=1
        if m>12: m=1;y+=1
for runday,label in ((5,'Saturday runs'),(9,'Tuesday runs (worst case: every cycle at the end of its window)')):
    ov=[];ovx=[];share=0;ovx5=[]
    cyc=[dt.date(2027,1,9)+dt.timedelta(28*j) for j in range(53)]
    os_=[origin(c+dt.timedelta(runday-5)) for c in cyc]
    for j in range(52):
        o,o2=os_[j],os_[j+1]
        e=days[pos[o]+20]
        ov.append(max(0,pos[e]-pos[o2]))
        X,X2=X_of(o),X_of(o2)
        if X==X2: share+=1
        x5=days[pos[X]+5]
        ovx5.append(max(0,pos[x5]-pos[o2]))
        ovx.append(max(0,pos[X]-pos[o2]))
    print(label,': 4-week windows overlapping the next cycle:',sum(1 for v in ov if v>0),'of 52; overlap NYSE days',sorted(set(ov)),
          '| "to X" windows reaching past next origin:',sum(1 for v in ovx if v>0),'| same X twice:',share,
          '| "X to X+5" past next origin:',sum(1 for v in ovx5 if v>0),'max days',max(ovx5))
# mixed: cycle j on Tuesday, cycle j+1 on Saturday
cyc=[dt.date(2027,1,9)+dt.timedelta(28*j) for j in range(53)]
mx=[]
for j in range(52):
    o=origin(cyc[j]+dt.timedelta(4)); o2=origin(cyc[j+1])
    mx.append(pos[days[pos[o]+20]]-pos[o2])
print('cycle j run on Tuesday, j+1 on Saturday: 4-week overlap NYSE days min/max',min(mx),max(mx))
# NYSE days between successive Saturday-run origins
gaps=[pos[origin(cyc[j+1])]-pos[origin(cyc[j])] for j in range(52)]
print('NYSE days between successive Saturday-run origins:',{g:gaps.count(g) for g in sorted(set(gaps))})

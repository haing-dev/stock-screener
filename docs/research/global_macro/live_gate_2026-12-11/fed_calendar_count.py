"""Lead's calendar count for the D5 note: in how many of the 60 earning months 2026-12..2031-11 would the Fed's weekly
H.10 file hold a date on or after the first NYSE day of the next month, on a run of the 4th, the 10th, the 13th?
Model: the week Monday-Friday is published on the following Monday (Tuesday when that Monday is a US federal holiday).
'same day' = a file published on the run's own day is picked up; 'next day' = only files published before that day."""
import datetime as dt

def easter(y):
    a = y % 19; b = y // 100; c = y % 100; d = b // 4; e = b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i = c // 4; k = c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451; mo = (h + l - 7 * m + 114) // 31; da = (h + l - 7 * m + 114) % 31 + 1
    return dt.date(y, mo, da)

def nth(y, m, wd, n):
    d = dt.date(y, m, 1)
    d += dt.timedelta((wd - d.weekday()) % 7)
    return d + dt.timedelta(7 * (n - 1))

def last(y, m, wd):
    d = dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(1)
    return d - dt.timedelta((d.weekday() - wd) % 7)

def obs(d, sat_to_fri):
    if d.weekday() == 6:
        return d + dt.timedelta(1)
    if d.weekday() == 5:
        return d - dt.timedelta(1) if sat_to_fri else None
    return d

def nyse_holidays(y):
    out = set()
    ny = dt.date(y, 1, 1)
    if ny.weekday() == 6: out.add(ny + dt.timedelta(1))          # Sunday -> Monday; Saturday -> not observed
    elif ny.weekday() < 5: out.add(ny)
    out |= {nth(y, 1, 0, 3), nth(y, 2, 0, 3), easter(y) - dt.timedelta(2), last(y, 5, 0), nth(y, 9, 0, 1), nth(y, 11, 3, 4)}
    for m, d in ((6, 19), (7, 4), (12, 25)):
        o = obs(dt.date(y, m, d), True)
        if o: out.add(o)
    return out

def fed_holidays(y):
    out = {nth(y, 1, 0, 3), nth(y, 2, 0, 3), last(y, 5, 0), nth(y, 9, 0, 1), nth(y, 10, 0, 2), nth(y, 11, 3, 4)}
    for m, d in ((1, 1), (6, 19), (7, 4), (11, 11), (12, 25)):
        o = obs(dt.date(y, m, d), True)
        if o: out.add(o)
    o = obs(dt.date(y + 1, 1, 1), True)
    if o and o.year == y: out.add(o)
    return out

def first_nyse(y, m):
    d = dt.date(y, m, 1)
    h = nyse_holidays(y)
    while d.weekday() >= 5 or d in h:
        d += dt.timedelta(1)
    return d

def release(d):
    """publication day of the weekly file that holds date d"""
    r = d + dt.timedelta(7 - d.weekday())                     # the Monday after d's week
    while r.weekday() >= 5 or r in fed_holidays(r.year):
        r += dt.timedelta(1)
    return r

months = []
y, m = 2026, 12
for _ in range(60):
    months.append((y, m)); m += 1
    if m == 13: y, m = y + 1, 1
res = {(day, mode): [] for day in (4, 10, 13) for mode in ("same day", "next day")}
on4 = []
for (y, m) in months:
    ny, nm = (y + (m == 12), m % 12 + 1)
    f = first_nyse(ny, nm)
    r = release(f)
    if f.day == 4: on4.append("%d-%02d" % (ny, nm))
    for day in (4, 10, 13):
        run = dt.date(ny, nm, day)
        if r <= run: res[(day, "same day")].append((y, m))
        if r < run: res[(day, "next day")].append((y, m))
print("earning months:", len(months), "from %d-%02d to %d-%02d" % (months[0] + months[-1]))
print("months whose next month's first NYSE day is the 4th:", on4)
for k in sorted(res):
    miss = [("%d-%02d" % x) for x in months if x not in res[k]]
    print("run of the %2dth, %-8s: complete in %2d of 60%s" % (k[0], k[1], len(res[k]), (" | not: " + ", ".join(miss)) if len(miss) <= 14 else ""))

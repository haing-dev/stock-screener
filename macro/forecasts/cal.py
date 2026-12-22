"""Calendar and clock (4.3). Past NYSE days = the dates of the daily ^GSPC file (monitor-data D__GSPC.csv). Days after
the file's last date are PROJECTED from the NYSE holiday rules below (needed only for dates frozen at the origin: X,
X+5, J, XM+1, the due dates on the sheet, m_h, and the 'first NYSE weekday after o' of the late rule). Dates are
datetime.date; ints are days since 1970-01-01 where arrays are used."""
import datetime as dt
from zoneinfo import ZoneInfo

GRID0 = dt.date(2027, 1, 9)          # 4.3 item 2: cycle Saturdays 2027-01-09 + 28j
STEP = 28
WINDOW_DAYS = 3                       # Saturday 00:00 UTC to the following Tuesday 23:59 UTC
ORIGIN_MAX_AGE = 4                    # 4.3 item 4
NY = ZoneInfo("America/New_York")
EPOCH = dt.date(1970, 1, 1)


def to_int(d):
    return (d - EPOCH).days


def to_date(i):
    return EPOCH + dt.timedelta(days=int(i))


def _easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(y, month, day)


def _nth_weekday(y, m, wd, n):
    d = dt.date(y, m, 1)
    d += dt.timedelta(days=(wd - d.weekday()) % 7)
    return d + dt.timedelta(days=7 * (n - 1))


def _last_weekday(y, m, wd):
    d = dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)
    return d - dt.timedelta(days=(d.weekday() - wd) % 7)


def _observed(d):
    if d.weekday() == 5:
        return d - dt.timedelta(days=1)
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def nyse_holidays(y):
    """Regular NYSE full-day holidays of year y (rules in force since 2022; New Year on a Saturday is not moved to
    Friday 31 December). Unscheduled closures cannot be projected."""
    h = set()
    ny = dt.date(y, 1, 1)
    if ny.weekday() == 6:
        h.add(ny + dt.timedelta(days=1))
    elif ny.weekday() < 5:
        h.add(ny)
    h.add(_nth_weekday(y, 1, 0, 3))                  # Martin Luther King Jr. Day
    h.add(_nth_weekday(y, 2, 0, 3))                  # Washington's Birthday
    h.add(_easter(y) - dt.timedelta(days=2))         # Good Friday
    h.add(_last_weekday(y, 5, 0))                    # Memorial Day
    if y >= 2022:
        h.add(_observed(dt.date(y, 6, 19)))          # Juneteenth
    h.add(_observed(dt.date(y, 7, 4)))
    h.add(_nth_weekday(y, 9, 0, 1))                  # Labor Day
    h.add(_nth_weekday(y, 11, 3, 4))                 # Thanksgiving
    h.add(_observed(dt.date(y, 12, 25)))
    return h


def is_nyse_projected(d):
    return d.weekday() < 5 and d not in nyse_holidays(d.year)


class Calendar:
    """NYSE days: the ^GSPC dates up to its last date, projected by the holiday rules after it."""

    def __init__(self, dates):
        self.days = sorted(set(dates))
        self.pos = {d: i for i, d in enumerate(self.days)}
        self.last = self.days[-1] if self.days else None
        self._proj = []

    def _extend(self, upto):
        d = self._proj[-1] if self._proj else self.last
        while (not self._proj or self._proj[-1] < upto):
            d = d + dt.timedelta(days=1)
            if is_nyse_projected(d):
                self._proj.append(d)

    def is_day(self, d):
        if d <= self.last:
            return d in self.pos
        return is_nyse_projected(d)

    def plus(self, o, k):
        """The k-th NYSE day after o (k > 0) or before (k < 0); projected beyond the file's last date."""
        if k <= 0:
            i = self.pos[o] + k
            return self.days[i] if i >= 0 else None
        if o in self.pos and self.pos[o] + k < len(self.days):
            return self.days[self.pos[o] + k]
        n_in = len(self.days) - 1 - self.pos[o] if o in self.pos else 0
        need = k - n_in
        while len(self._proj) < need:
            self._extend((self._proj[-1] if self._proj else self.last) + dt.timedelta(days=40))
        return self._proj[need - 1]

    def on_or_before(self, d):
        """The NYSE day on or before d (projected beyond the file)."""
        while not self.is_day(d):
            d -= dt.timedelta(days=1)
        return d

    def next_after(self, d):
        d = d + dt.timedelta(days=1)
        while not self.is_day(d):
            d += dt.timedelta(days=1)
        return d


def third_friday(y, m):
    return _nth_weekday(y, m, 4, 3)


def expiry_after(cal, o):
    """X (C4_UP_TO_EXPIRY): the third Friday of the first month whose third Friday is after o; if that Friday is not
    an NYSE day, the NYSE day before it."""
    y, m = o.year, o.month
    while True:
        f = third_friday(y, m)
        if f > o:
            return cal.on_or_before(f)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def jan15_after(cal, o):
    """J: the last NYSE day on or before the first 15 January after o."""
    j = dt.date(o.year + 1, 1, 15) if (o.month, o.day) >= (1, 15) else dt.date(o.year, 1, 15)
    if j <= o:
        j = dt.date(o.year + 1, 1, 15)
    return cal.on_or_before(j)


def march_expiry_after(cal, j):
    """XM: March's expiry after J (third Friday of the first March after J, NYSE day on or before it)."""
    y = j.year if j.month < 3 or (j.month == 3 and third_friday(j.year, 3) > j) else j.year + 1
    return cal.on_or_before(third_friday(y, 3))


def in_season(o):
    """Card 4's seasonal events: origins from 1 October to 14 January."""
    return o.month in (10, 11, 12) or (o.month == 1 and o.day <= 14)


def weekday_plus(o, k):
    """'About' due dates on the sheet: k weekdays after o, holidays ignored (4.4 item 4)."""
    d, n = o, 0
    while n < k:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return d


# ------------------------------------------------------------------ the cycle clock (4.3)
def grid_saturday_for(start_utc):
    """The grid Saturday whose window holds the run start (UTC datetime), or None. Window: Saturday 00:00 to the
    following Tuesday 23:59 UTC."""
    d = start_utc.date()
    k = (d - GRID0).days
    j = k // STEP
    sat = GRID0 + dt.timedelta(days=STEP * j)
    if 0 <= (d - sat).days <= WINDOW_DAYS:
        return sat
    return None


def cycle_number(saturday, first_saturday):
    """Cycle 1 = first_saturday (the first grid Saturday on or after the switch-on); later cycles numbered on."""
    return (saturday - first_saturday).days // STEP + 1


def first_grid_saturday_on_or_after(d):
    k = (d - GRID0).days
    j = max(0, -(-k // STEP))
    return GRID0 + dt.timedelta(days=STEP * j)


def ny_date(start_utc):
    return start_utc.astimezone(NY).date()


def origin(cal_days, start_utc):
    """4.3 item 4: (o, waiting). o = the latest ^GSPC date earlier than the run's start date in New York time;
    waiting = True when o is more than 4 calendar days before that date."""
    d0 = ny_date(start_utc)
    earlier = [d for d in cal_days if d < d0]
    if not earlier:
        return None, True
    o = earlier[-1]
    return o, (d0 - o).days > ORIGIN_MAX_AGE


def late_deadline(cal, o):
    """4.3 item 5: 09:30 New York on the first NYSE weekday after o (projected), as a UTC datetime."""
    d = cal.next_after(o)
    return dt.datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY).astimezone(dt.timezone.utc)

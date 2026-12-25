# Proposal for registration v1.6 (lead, 2026-12-25): the ledger, months and returns, the random books' seed

Closes OPEN-L, OPEN-V and OPEN-M of section 13 and the three points sections 17.1, 17.2 and 18.2 left "with OPEN-L".
Written before any live month of any desk. For an independent referee. It changes no signal, weight or portfolio
rule. Nothing here has been computed on the desk's returns: the cover check of 25 December prints counts only.

## 0. Facts from the cover check (counts; runs 51724337213, 51725796803)
- The Triage panel holds two scan days a month (the 15th and the month-end; 50 scans from 2024-11-15 to 2026-11-30)
  and one return file per scan day: the open-to-open return from the entry day after that scan to the entry day
  after the next.
- Hard-technology desk: 175 companies at 2026-06-30, 164 at 2026-11-30. Of these 170 and 161 have a return in all
  24 periods of the 12 months before; 172 and 164 in at least half.

## 1. Scans, months, returns
1.1 A desk's scans are the panel's month-end scan days. Month t of a desk runs from month-end scan t to month-end
scan t+1.
1.2 A company's return for month t is the product of (1 + return) over the panel's return periods that start at
scan t and before scan t+1 (two periods), minus 1. These are the returns of section 7 (open to open, entry at the
open after the scan day, splits, dividends and delistings as the Triage files hold them).
1.3 A period with no return on file for a company counts as a return of zero for that period: in the book, in
every other list, and in the company's size group (this completes 17.2). The manifest says how many companies of
the desk lacked a period return that month.
1.4 Volatility (section 7): the standard deviation of the company's last 12 monthly returns before the scan, each
formed as in 1.2 from periods that all have a return on file; a month with a missing period is not a monthly
return. With fewer than 6 such months the desk's median is used (section 7). This closes OPEN-V: the manifest
prints how many companies have 12, 6 to 11, and fewer than 6 monthly returns.

## 2. The first scan, and what "before the first live month" means
2.1 The hard-technology desk's first scan is 2026-12-31. Its first month is January 2027.
2.2 A scan is computed from what was known on the scan day: accounts and filings filed before the scan day,
purchases by the feed's rules for that scan, the panel of that scan. The run is made later, when the panel of the
scan day exists.
2.3 Every definition that gives a number of a scan is registered before the scan day. Code that carries a
registered definition out may be finished after the scan day. Each choice in such code that settles a number is
logged in CHANGES.md before the scan is sealed.
2.4 A scan is sealed before the next month-end scan day. A scan that is not sealed by then is not made later: the
desk has no scan for that month, holds its last book through it, and the manifest of the next scan says so. If
the first scan is not sealed by 2027-01-31, the desk starts with the scan of 2027-01-31.
2.5 No code reads a return that starts at or after a scan day before that scan is sealed. Tests use invented data.

## 3. The ledger (branch desk-record)
3.1 One folder per desk and scan. It is written once. Nothing in it is changed or removed afterwards; a correction
is a new folder beside it, named with the scan and the day of the correction and marked 'restated' (section 3 of
the registration).
3.2 Clear files hold hashes and counts only: no company, no ticker, no score, no weight, no return. Everything
else is sealed with the site password, as the screens' record is.
3.3 Sealed per scan: for every desk company its SEC number, market value, size group (17.1), every registry
signal's value and x (weighted and recorded), the family scores, the combined score; the weights of the book, of
the figures book (18.3), of each family's plain book and each shadow judge's plain book (17.4, 17.5); the state of
the 1,000 random books (their holdings and weights); the seat outputs used at the scan with their pack, brief and
model hashes; the feed's signal values. Sealed at the next scan, into that next scan's folder: each company's
return for the month (1.2) with its count of missing periods, and for every list its return, size-matched line,
excess and cost.
3.4 The manifest of a scan (clear): the sha256 of every file of the folder, of every code file that ran, of
desks/registry.json and of the manifest of the scan before (so the chain can be checked without the password);
counts (companies, size groups, companies with each family score, names in each list, missing returns, the lines
of 1.4); the sha256 of the 1,000 random books' weights (4.3); the rank correlation of the count signal P1n with
market value across the desk (closes OPEN-M); which signals could not be computed or were empty (section 5).
3.5 A run refuses to push when any path already in the branch would change. The branch is never force-pushed.

## 4. The random books' seed (completes 18.2)
4.1 The number of company c in random book k of a desk: the first 8 bytes of sha256 of the text
"desk-random-book|" + desk id + "|" + k + "|" + SEC number (k and the SEC number as plain whole numbers, no leading
zeros), read as an unsigned whole number, divided by 2 to the power 64. The desk id of the hard-technology desk is
"hardtech". The number depends on nothing else, so it is the same at every scan and after a company comes back.
4.2 Two companies of a size group with the same number (it will not happen): the lower SEC number counts as higher.
4.3 The sha256 of the random books' weights at a scan: of the text that lists, for k = 1 to 1,000 in order, each
held company's SEC number in rising order with its weight to 10 decimal places.

## 5. Questions for the referee
1. Is a missing period return as zero (1.3) fair to the book, the random books and the size-matched line alike?
   Would "the mean of its size group" be better, and why?
2. Does 2.1 to 2.5 keep the first scan honest when its code is finished in January? What would you add?
3. Is anything in section 3 of this proposal short of what sections 17 and 18 need at the January updates?
4. Is the seed of 4.1 enough for "drawn once and kept for good"?
5. Does any of it count as a change under section 12?

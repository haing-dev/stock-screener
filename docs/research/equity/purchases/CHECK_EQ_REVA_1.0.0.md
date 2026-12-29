# Independent re-read of `eq_reva` 1.0.0 (2026-12-29)

Reader: Sonnet, a fresh agent, on a private copy of branch `agents/eq-reva-1.0.0` at a02b34cd in which the lead had
planted three defects the reader was not told about (a reserve investor's 13F filer number with two digits swapped,
in the module and in the test; the guard on the purchase table's outcome columns reading the shorter list; the guard
on T2's later-price columns skipping the first of the five). The builder's own test passed with all three in place.

**Planted defects found: 3 of 3.** The check counts.

## Real findings (none of them planted)

| id | where | what |
|---|---|---|
| F4 (C) | `pull` | No check per filer number: the pull says it is complete when the stored set exists, even if a number brought no row; in the report such an investor reads "below 20", the same words as "too few purchases". |
| F6 (C, unsure) | `pull` | Every stored data set is loaded twice only to see that it exists. |
| F7 (C) | the test | The list of filer numbers it expects is typed by hand; nothing compares the module's list with the inventory. |
| test gaps | the test | 11 of the reader's 14 own faults were not caught: neither guard is ever triggered; the hash check of the imported file is never exercised; the counts line beyond its first three fields, the order of the profile-set line, the boundary of exactly 20 purchases, the share in the registered universe with missing values and the limits text are not compared. |
| F8 (D) | output | Beside table T2 and the industry block the report prints one line of counts per investor, T2's two header lines (profile set; sectors and sizes) and the limits. A22 item 4 says "and nothing else". No outcome is among them. |
| F11 (D) | seal entry | The job-name pattern admits all eight added names; taking a reserve is a matter of procedure (A22 item 2), not of code. |

Checked and found right: the seal entry and the three jobs (only `pull` and `report` with the registered
arguments); `eq_rev.py` unchanged (sha256 8dcf46f3...); Greenblatt's one filer number is the one the record rule
read; the count of holders (a measure) does not see the added group's rows; the books read the added group's set
only and the roster list is put back; profile-set rule, the floor of 20 and T2's columns as the specification has
them; no outcome reaches the purchase table; no company, identifier, filing or other investor is printed; nothing
pooled.

Not checked: anything on real WRDS data (time and memory for a book of about 900 names; the cost of the loads).

## What follows
The first run uses 1.0.0 as re-read (no finding changes a figure). Correction round 1 (operational points and the
test gaps) makes 1.0.1; the run record of A22 says which version printed what.

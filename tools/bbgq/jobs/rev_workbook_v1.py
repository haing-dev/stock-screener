"""rev_workbook_v1 (runs on the user's PC): turns the purchase study's named file into a workbook for the user.

Source: Documents\\Screenerdata\\data\\eq_rev_positions.csv.gz (exported from WRDS by job eq_rev_v1; V04_REGISTRATION A19,
spec section 9). Output: G:\\My Drive\\Screener project\\Investor purchases\\Investor purchases 2010-2025 (v1).xlsx.
The rows stay on the PC: this job prints counts, sheet names and the file size only (no company, no value).
"""
import os
import sys
import time

sys.path[:0] = [os.path.join(os.getcwd(), "lib"), os.path.join(os.getcwd(), "pylib")]
import pandas as pd  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

T0 = time.time()
SRC = os.environ.get("REV_SRC") or os.path.join(os.path.expanduser("~"), "Documents", "Screenerdata", "data",
                                                "eq_rev_positions.csv.gz")
OUT_DIR = os.environ.get("REV_OUT") or r"G:\My Drive\Screener project\Investor purchases"
OUT = os.path.join(OUT_DIR, "Investor purchases 2010-2025 (v1).xlsx")

# (column in the file, header in the workbook, number format, group)
COLS = [
    ("company", "Company", None, "Purchase"), ("ticker", "Ticker", None, "Purchase"),
    ("purchase_quarter", "Bought in", None, "Purchase"), ("kind", "Kind", None, "Purchase"),
    ("weight_pct", "Weight %", "0.0", "Purchase"), ("rank_in_book", "Rank in book", "0", "Purchase"),
    ("largest_weight_pct", "Largest weight %", "0.0", "Purchase"), ("quarters_held", "Quarters held", "0", "Purchase"),
    ("status", "Status", None, "Purchase"), ("sector", "Sector", None, "Purchase"),
    ("market_value_bn", "Market value $bn", "0.0", "Purchase"),
    ("pe", "P/E", "0.0", "Price paid for"), ("forward_pe", "Forward P/E", "0.0", "Price paid for"),
    ("ev_ebit", "EV/EBIT", "0.0", "Price paid for"), ("ev_sales", "EV/Sales", "0.0", "Price paid for"),
    ("price_to_book", "Price/Book", "0.0", "Price paid for"), ("fcf_yield_pct", "FCF yield %", "0.0", "Price paid for"),
    ("dividend_yield_pct", "Dividend yield %", "0.0", "Price paid for"),
    ("roe_pct", "ROE %", "0", "Quality"), ("return_on_capital_pct", "Return on capital %", "0", "Quality"),
    ("gross_margin_pct", "Gross margin %", "0", "Quality"), ("operating_margin_pct", "Operating margin %", "0", "Quality"),
    ("fcf_margin_pct", "FCF margin %", "0", "Quality"), ("piotroski", "Piotroski (0-9)", "0.0", "Quality"),
    ("loss_years_of_10", "Loss years of 10", "0", "Quality"),
    ("sales_growth_1y_pct", "Sales growth 1y %", "0", "Growth"), ("sales_growth_3y_pct", "Sales growth 3y % a year", "0", "Growth"),
    ("eps_growth_5y_pct", "EPS growth 5y % a year", "0", "Growth"),
    ("expected_eps_growth_pct", "Expected EPS growth %", "0", "Growth"),
    ("analyst_long_term_growth_pct", "Analysts' long-term growth %", "0", "Growth"),
    ("net_debt_to_ebitda", "Net debt/EBITDA", "0.0", "Balance sheet"), ("net_debt_to_assets_pct", "Net debt/assets %", "0", "Balance sheet"),
    ("share_count_3y_change_pct", "Share count 3y %", "0", "Balance sheet"), ("capex_to_sales_pct", "Capex/sales %", "0", "Balance sheet"),
    ("return_12m_before_pct", "Return 12m before %", "0", "Share price before"), ("return_6m_before_pct", "Return 6m before %", "0", "Share price before"),
    ("vs_12m_high_pct", "Against 12m high %", "0", "Share price before"), ("return_3y_before_pct", "Return 3y before %", "0", "Share price before"),
    ("analysts", "Analysts", "0", "Share price before"), ("holders_13f", "13F holders", "0", "Share price before"),
    ("excess_in_purchase_quarter_pts", "In the purchase quarter: against peers (pts)", "0", "What happened"),
    ("return_12m_pct", "Next 12m: return %", "0", "What happened"), ("excess_12m_pts", "Next 12m: against peers (pts)", "0", "What happened"),
    ("result_12m", "Next 12m: result", None, "What happened"),
    ("return_36m_pct", "Next 36m: return %", "0", "What happened"), ("excess_36m_pts", "Next 36m: against peers (pts)", "0", "What happened"),
    ("result_36m", "Next 36m: result", None, "What happened"),
    ("excess_12m_from_filing_pts", "12m from the filing: against peers (pts)", "0", "What happened"),
    ("return_while_held_pct", "While held: return %", "0", "What happened"),
    ("excess_while_held_pts", "While held: against peers (pts)", "0", "What happened"),
    ("months_in_held_window", "While held: months", "0", "What happened"),
]
README = [
    "Investor purchases 2010-2025: what the top-performer roster bought, what the company looked like then, and what happened",
    "",
    "Source: 13F reports (US-listed long positions at each quarter-end) with CRSP, Compustat and analyst data, built on WRDS by job eq_rev_v1.",
    "This file is for your own use on this PC. It holds licensed data: do not publish or share it. Claude has not read its rows.",
    "",
    "One row = one purchase: a new position, or an addition large enough to count as a conviction purchase.",
    "Kind: 'New, 1%+' = a new position of at least 1% of the reported book; 'New, small' = a smaller new position; 'Addition' = shares raised by a fifth or more.",
    "Bought in = the quarter in which the position first appears (or is raised). The exact day and price are not known.",
    "The company's figures are those known at the quarter-end BEFORE that quarter (prices of that day, accounts already announced, estimates of that month).",
    "Accounts are Compustat figures as they stand today (restated), dated by when they were announced.",
    "",
    "What happened:",
    "  return = total return of the share over the months after the purchase quarter-end.",
    "  against peers = that return minus the average return of the other stocks of the same sector and size fifth over the same months, in percentage points.",
    "  result = winner (top fifth of those peers), loser (bottom fifth) or middle.",
    "  12m from the filing = the same, starting two months later (the first date someone reading the 13F could buy).",
    "  while held = from the purchase quarter-end to the quarter-end after the last report that shows the position.",
    "Blank cells: the figure does not exist (for example no earnings, a company listed too recently, a window that ends after 2025-12),",
    "or the company is outside the study's stock set (foreign-incorporated companies, very small ones).",
    "",
    "Sheets: 'Summary' (one line per investor), one sheet per roster investor, 'Comparison group' (six investors not picked on their record),",
    "and 'Places' (for every purchase, where each of the 37 measures stood inside the company's sector, 0 = lowest, 100 = highest).",
    "",
    "Limits: purchases outside the US, short positions, options and bonds are not in 13F reports. Firm-wide filers (Harris Associates,",
    "Horizon Kinetics) report the whole firm. Peers remove sector and size, not style. These investors were chosen for their results",
    "over these same years, so their purchases are expected to look good here: this file describes, it does not prove.",
]
GREEN, RED, HEAD, GROUP = "C6E9C9", "F4C7C3", "1F3A5F", "DCE6F1"


def kind(r):
    if bool(r.get("new_position")):
        return "New, 1%+" if bool(r.get("new_position_1pct")) else "New, small"
    return "Addition"


def status(r):
    if bool(r.get("still_held_at_last_filing")):
        return "Still held at the last report"
    q = r.get("last_reported_quarter_end")
    qs = "%dQ%d" % (int(q) // 100, (int(q) % 100) // 3) if pd.notna(q) else ""
    if bool(r.get("reports_break_off")):
        return "Last reported %s (no sale seen: a gap in the reports)" % qs
    return "Last reported %s" % qs


def write_sheet(wb, title, d):
    ws = wb.create_sheet(title[:31])
    groups = [c[3] for c in COLS]
    for j, (key, head, fmt, grp) in enumerate(COLS, 1):
        c0 = ws.cell(row=1, column=j, value=grp if (j == 1 or groups[j - 2] != grp) else None)
        c0.font, c0.fill = Font(bold=True), PatternFill("solid", fgColor=GROUP)
        c = ws.cell(row=2, column=j, value=head)
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor=HEAD)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[get_column_letter(j)].width = 28 if key == "company" else (12 if fmt else 14)
    ws.row_dimensions[2].height = 48
    for i, r in enumerate(d.to_dict("records"), 3):
        for j, (key, head, fmt, grp) in enumerate(COLS, 1):
            v = r.get(key)
            if v is None or (isinstance(v, float) and v != v):
                continue
            c = ws.cell(row=i, column=j, value=v)
            if fmt:
                c.number_format = fmt
            if key in ("result_12m", "result_36m") and v in ("winner", "loser"):
                c.fill = PatternFill("solid", fgColor=GREEN if v == "winner" else RED)
    ws.freeze_panes = "C3"
    ws.auto_filter.ref = "A2:%s%d" % (get_column_letter(len(COLS)), max(len(d) + 2, 2))
    return len(d)


def main():
    print("=== rev_workbook_v1 ===")
    if not os.path.exists(SRC):
        print("SOURCE NOT FOUND: %s (run eq_rev_v1 first; the runner downloads the export)" % SRC)
        return
    P = pd.read_csv(SRC, low_memory=False)
    print("rows read: %d, columns: %d" % (len(P), P.shape[1]))
    for b in ("new_position", "new_position_1pct", "addition", "conviction_purchase", "still_held_at_last_filing",
              "reports_break_off"):
        if b in P.columns:
            P[b] = P[b].astype(str).str.lower().isin(["true", "1", "1.0"])
    P["kind"] = [kind(r) for r in P.to_dict("records")]
    P["status"] = [status(r) for r in P.to_dict("records")]
    P = P.sort_values(["investor", "first_seen_quarter_end", "weight_pct"], ascending=[True, True, False])
    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    for i, line in enumerate(README, 1):
        c = ws.cell(row=i, column=1, value=line)
        if i == 1:
            c.font = Font(bold=True, size=14)
    ws.column_dimensions["A"].width = 150
    # summary: one line per investor (counts and averages of the rows in this file)
    sm = wb.create_sheet("Summary")
    heads = ["Investor", "Group", "Purchases", "New positions of 1%+", "With a 12-month result", "Winners %", "Losers %",
             "Ahead of the middle peer %", "Average against peers, next 12m (pts)", "Median against peers, next 12m (pts)",
             "Average against peers, 12m from the filing (pts)", "Average against peers while held (pts)"]
    for j, h in enumerate(heads, 1):
        c = sm.cell(row=1, column=j, value=h)
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor=HEAD)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        sm.column_dimensions[get_column_letter(j)].width = 30 if j == 1 else 16
    sm.row_dimensions[1].height = 62
    order = list(P[P.group == "roster"].investor.drop_duplicates()) + list(P[P.group != "roster"].investor.drop_duplicates())
    for i, name in enumerate(order, 2):
        d = P[P.investor == name]
        x = d[d.excess_12m_pts.notna()]
        vals = [name, d.group.iloc[0], len(d), int((d.kind == "New, 1%+").sum()), len(x),
                100.0 * (x.result_12m == "winner").mean() if len(x) else None,
                100.0 * (x.result_12m == "loser").mean() if len(x) else None,
                100.0 * (x.place_12m > 50).mean() if len(x) else None,
                x.excess_12m_pts.mean() if len(x) else None, x.excess_12m_pts.median() if len(x) else None,
                d.excess_12m_from_filing_pts.mean() if d.excess_12m_from_filing_pts.notna().any() else None,
                d.excess_while_held_pts.mean() if d.excess_while_held_pts.notna().any() else None]
        for j, v in enumerate(vals, 1):
            if v is None or (isinstance(v, float) and v != v):
                continue
            c = sm.cell(row=i, column=j, value=v)
            if j >= 6:
                c.number_format = "0.0"
    sm.freeze_panes = "B2"
    done = []
    for name in list(P[P.group == "roster"].investor.drop_duplicates()):
        done.append((name, write_sheet(wb, name, P[P.investor == name])))
    ctl = P[P.group != "roster"]
    if len(ctl):
        global COLS
        keep = COLS
        COLS = [("investor", "Investor", None, "Purchase")] + COLS
        done.append(("Comparison group", write_sheet(wb, "Comparison group", ctl)))
        COLS = keep
    # places
    pl = wb.create_sheet("Places")
    pcols = [c for c in P.columns if c.startswith("place_") and c not in ("place_12m", "place_36m")]
    heads = ["Investor", "Company", "Ticker", "Bought in"] + [c[6:] for c in pcols]
    for j, h in enumerate(heads, 1):
        c = pl.cell(row=1, column=j, value=h)
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor=HEAD)
    for i, r in enumerate(P[["investor", "company", "ticker", "purchase_quarter"] + pcols].to_dict("records"), 2):
        for j, k in enumerate(["investor", "company", "ticker", "purchase_quarter"] + pcols, 1):
            v = r[k]
            if v is None or (isinstance(v, float) and v != v):
                continue
            c = pl.cell(row=i, column=j, value=v)
            if j > 4:
                c.number_format = "0"
    pl.freeze_panes = "E2"
    pl.column_dimensions["A"].width, pl.column_dimensions["B"].width = 26, 28
    os.makedirs(OUT_DIR, exist_ok=True)
    wb.save(OUT)
    print("workbook written: %s (%.1f MB)" % (OUT, os.path.getsize(OUT) / 1e6))
    print("sheets: Read me, Summary, %s, Places (%d rows, %d measures)" % (
        ", ".join("%s %d" % (n, k) for n, k in done), len(P), len(pcols)))
    print("done %.0f s" % (time.time() - T0))


main()

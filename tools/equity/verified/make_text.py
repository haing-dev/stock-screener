"""Write the page texts of the says-and-does screens into screens/data/criteria.json, from screens/data/verified.json
and the tables below (plain words; what the investor says is paraphrased, no purchase figure appears here).

  python3 tools/equity/verified/make_text.py            check (exit 1 if criteria.json differs)
  python3 tools/equity/verified/make_text.py --write    write
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CRIT = os.path.join(ROOT, "screens", "data", "criteria.json")
SPEC = os.path.join(ROOT, "screens", "data", "verified.json")
SPEC_X = os.path.join(ROOT, "screens", "data", "verified_x.json")      # the screens of screens/verx.py (A22)
UP, LOW = "Upper half of its sector", "Lower half of its sector"
# (measure, side) -> group, title, plain, number, column head, column sub-head
RULE = {
    ("ey", "+"): ("Price", "Cheap on operating earnings", "Operating earnings of the last 12 months, against market value "
                  "plus net debt, are above the middle of its sector.", UP, "Earnings yield", "whole company"),
    ("fcfy", "+"): ("Price", "Cheap on free cash flow", "Free cash flow of the last 12 months against market value is "
                    "above the middle of its sector.", UP, "Cash yield", "vs price"),
    ("ep", "+"): ("Price", "Cheap on profit", "Net profit of the last 12 months against market value is above the "
                  "middle of its sector.", UP, "Profit yield", "vs price"),
    ("bp", "+"): ("Price", "Cheap on book value", "Shareholders' equity against market value is above the middle of "
                  "its sector.", UP, "Book value", "vs price"),
    ("p03", "-"): ("Price", "Out of favour", "The share price is further below its 12-month high than at the middle "
                   "company of its sector.", LOW, "From high", "12 months"),
    ("roc", "+"): ("Business", "Earns well on its capital", "Operating earnings against the capital at work (working "
                   "capital plus plant) are above the middle of its sector.", UP, "Return", "on capital"),
    ("fcfm", "+"): ("Business", "Turns sales into cash", "Free cash flow against sales is above the middle of its "
                    "sector.", UP, "Cash margin", "of sales"),
    ("gr3", "+"): ("Business", "Growing sales", "Sales growth over the last three fiscal years is above the middle of "
                   "its sector.", UP, "Sales growth", "3 years"),
    ("g02", "+"): ("Business", "Growing earnings per share", "Growth of earnings per share over five years is above "
                   "the middle of its sector.", UP, "EPS growth", "5 years"),
    ("dopm", "+"): ("Business", "Rising margin", "The operating margin has gained more over three years than at the "
                    "middle company of its sector.", UP, "Margin", "3-year change"),
    ("s01", "-"): ("Business", "Few loss years", "A lower place on loss-making years in the last ten than the middle "
                   "of its sector (in most sectors that means none). Needs ten full fiscal years.", LOW, "Loss years",
                   "last 10"),
    ("s02", "-"): ("Business", "Steady margins", "The operating margin has swung less over ten years than at the "
                   "middle company of its sector. Needs ten full fiscal years.", LOW, "Margin swings", "10 years"),
    ("c01", "-"): ("Business", "Needs little capital spending", "Capital spending against sales is below the middle "
                   "of its sector.", LOW, "Capital spending", "of sales"),
    ("c04q", "-"): ("Capital", "Share count held down", "The share count against three years ago is below the middle "
                    "of its sector: buybacks, little dilution.", LOW, "Share count", "3-year change"),
    ("b01", "-"): ("Capital", "Little debt", "Net debt against a year's cash earnings is below the middle of its "
                   "sector.", LOW, "Debt", "vs cash earnings"),
    ("size", "+"): ("Size", "A larger company", "Market value above the middle of its sector, among the companies "
                    "the screen holds.", UP, "Size", "market value"),
    ("size", "-"): ("Size", "A smaller company", "Market value below the middle of its sector, among the companies "
                    "the screen holds.", LOW, "Size", "market value"),
    ("sg", "+"): ("Business", "Faster sales growth last year", "Sales growth over the last fiscal year is above the "
                  "middle of its sector.", UP, "Sales growth", "last year"),
    ("opm", "+"): ("Business", "High operating margin", "Operating earnings of the last 12 months against sales are "
                   "above the middle of its sector.", UP, "Op. margin", "of sales"),
    # reading round 3 (A22, 2026-12-30): the forms of VERIFIED_CRITERIA_SPEC_v1.md section 10a built in ver-live-1.2.0
    ("sp", "+"): ("Price", "Cheap on sales", "Sales of the last 12 months, against market value plus net debt, are "
                  "above the middle of its sector.", UP, "Sales", "whole company"),
    ("roe", "+"): ("Business", "Earns well on its equity", "Net profit of the last 12 months against shareholders' "
                   "equity is above the middle of its sector (equity must be above zero).", UP, "Return", "on equity"),
    ("lev", "-"): ("Capital", "Less debt against its assets", "Net debt against total assets is below the middle of its "
                   "sector.", LOW, "Net debt", "vs assets"),
}
SRC = {"A": "He said it by 2016; his purchases from 2018 on show it",
       "B": "He says it; his purchases of 2010-2025 show it"}
TEXT = {
    "v_nyg": {
        "label": "Nygren and Fitch", "short": "They",
        "one_line": "Companies that are out of favour, cheap on operating earnings and free cash flow, turn sales "
                    "into cash, earn well on their capital and are holding their share count down.",
        "why": {"ey": "They value a business on its operating earnings against the price of the whole company, debt "
                      "included, and compare that with similar companies.",
                "fcfy": "Fitch: the aim is to buy as much future free cash flow as possible for each dollar invested.",
                "roc": "Nygren calls a business high quality when it earns a high return on the capital it puts to work.",
                "fcfm": "He looks for companies that generate a lot of free cash, and asks whether growth needs "
                        "capital or throws off cash.",
                "c04q": "Since 2002 he has praised managers who raise value per share by buying back stock.",
                "p03": "He says he generally owns out-of-favour companies and hunts for misunderstood ones."},
        "blind": ["Their own estimate of what the whole business is worth, and the 60% of it they will pay",
                  "Whether managers act like owners", "Earnings the accounts understate (spending on growth booked as cost)",
                  "Whether value per share plus the dividend will grow at least as fast as the market",
                  "Whether a business is impaired for good or only out of favour"],
        "blind_note": "Their decisive test is price against their own estimate of value seven years out. No filing "
                      "holds that number.",
        "changed": "Size is no longer a rule. They say they invest only in big businesses, and also that the fund "
                   "rarely owns the very largest companies. A point said both ways is not used."},
    "v_rob": {
        "label": "Robotti", "short": "He",
        "one_line": "Smaller companies far below their 12-month high that are cheap on profit, free cash flow and "
                    "book value and still earn a good return on capital.",
        "why": {"fcfy": "He judges a price against the cash the business can produce.",
                "ep": "A low price against earnings is one of his idea screens, and he buys at a deep discount to "
                      "normal earnings.",
                "bp": "He looks for assets worth more than the balance sheet shows, bought below book value or "
                      "replacement cost.",
                "roc": "He likes industries with few players, barriers to entry and high returns on capital.",
                "p03": "He screens stocks at 52-week lows and says the opportunities are in what is beaten down "
                       "and forgotten.",
                "size": "He says the companies he looks at tend to be small and very small ones."},
        "blind": ["Where an industry stands in its cycle of capital coming and going", "What the assets would cost to replace",
                  "Earning power hidden by a down-cycle", "Whether owner-managers use the cash well",
                  "Whether the industry is consolidating behind barriers to entry"],
        "blind_note": "He buys cyclical businesses at the low point. Whether a low is a low is his judgement, not a "
                      "figure. The screen holds no company below $5 a share or $2m traded a day, where he often buys.",
        "changed": "A smaller company is now a rule: he states it in a talk that the first reading had not covered."},
    "v_zla": {
        "label": "Zlatev", "short": "He",
        "one_line": "Larger companies with rising margins, strong cash generation, little debt and a share count "
                    "held down.",
        "why": {"fcfm": "He wants his long positions to generate cash.", "dopm": "He wants rising operating margins.",
                "b01": "He asks for a strong balance sheet; the earlier reading of his rules put it at net debt below "
                       "two years of cash earnings.",
                "c04q": "He likes companies that hand cash back through buybacks.",
                "size": "His field is the 500 to 600 hard-technology companies worth more than $1bn."},
        "blind": ["Whether the company leads a theme that is turning up (AI, the electronics in cars)",
                  "Its share of the market and whether it can defend it", "Pricing power",
                  "The price against earnings two to three years out (needs forecasts)"],
        "blind_note": "He picks the leaders of themes at a turning point. The screen sees the accounts of such "
                      "companies, not the theme."},
    "v_kan": {
        "label": "Kantesaria", "short": "He",
        "one_line": "Larger companies with high, steady and rising margins, few loss years, faster growth in sales "
                    "and earnings per share, little capital spending and a share count held down.",
        "why": {"opm": "He says a screen for high operating margins narrows the field to the businesses he wants.",
                "sg": "He asks for strong growth from the business itself.",
                "s01": "He will not trade away reliability: value should compound year after year.",
                "s02": "He wants businesses he can predict, with steady margins.",
                "gr3": "He wants sales to grow faster than at most companies.",
                "g02": "He wants earnings per share to grow faster than at most companies.",
                "dopm": "He looks for margins that rise over time.", "c04q": "He wants a share count that does not rise.",
                "c01": "He looks for businesses that need little capital to grow.",
                "size": "He buys established companies, at least $2bn in his own terms."},
        "blind": ["Whether the company dominates its market, and will in ten years", "Pricing power above inflation",
                  "Whether customers stay by choice or because they are locked in", "How well management uses the cash",
                  "His own estimate of what the business is worth"],
        "blind_note": "This screen keeps only rules that both his words and his purchases support. His price rule "
                      "(a cash yield above the 10-year Treasury) and his industry exclusions are part of the other "
                      "Kantesaria screen.",
        "changed": "A high operating margin and sales growth of the last year are now rules: he states both in "
                   "interviews that were read afresh for this version."},
    "v_hoh": {
        "label": "Hohn", "short": "He",
        "one_line": "Larger companies that earn more on their capital and have had fewer loss years than most of "
                    "their sector, outside the industries he calls bad businesses.",
        "why": {"roc": "He owns a few businesses of very high quality; the earlier reading of his rules put that as a "
                       "high return on capital.",
                "s01": "He has no confidence in businesses whose earning power he cannot predict; the earlier reading "
                       "of his rules put that as no loss year.",
                "size": "He thinks large companies are more likely to beat small ones in an industry."},
        "blind": ["Barriers to entry that last: assets nobody can rebuild, network effects, customers who cannot switch",
                  "Whether the product is essential", "Pricing power",
                  "Whether competition or a new technology can break the business",
                  "The price against the cash the business will earn over many years"],
        "blind_note": "He holds ten to fifteen dominant businesses for many years: airports, toll roads, aircraft "
                      "engines, payments, rating agencies. Dominance is his judgement; the screen sees only its trace "
                      "in the accounts. Two of the three rules come from the earlier reading of his interviews, not "
                      "from the reading done for this screen."},
    "v_pil": {
        "label": "Pilecki", "short": "He",
        "one_line": "Financial companies that are cheap on profit and on book value, out of favour and buying back "
                    "their shares.",
        "why": {"ep": "For banks and insurers he pays attention at eight times earnings or less.",
                "bp": "He looks for profitable banks priced below their tangible book value.",
                "c04q": "He screens every quarter for companies that are cutting their share count.",
                "p03": "He looks for beaten-down stocks where the possible gain is far larger than the loss."},
        "blind": ["Whether a bank grows its book value per share by lending, not by buying other banks",
                  "Credit quality of the loan book", "Whether the stock can double in three years as its valuation recovers"],
        "blind_note": "He invests in financial companies only and knows them one by one.",
        "changed": "Cheap on book value is now a rule: he names the figure in his letters.",
        "changed3": "Health plans are left out of his field: the industry codes class them as health care, so they "
                    "were never measured against financial companies. The four rules are those of the second "
                    "version."},
    "v_blo": {
        "label": "Bloomstran", "short": "He",
        "one_line": "Companies that are cheap on profit, on book value and on sales, earn well on their equity, carry "
                    "little debt and are cutting their share count, each against their sector.",
        "why": {"ep": "He likes to buy the businesses he favours at an earnings yield of about ten per cent.",
                "bp": "He uses book value as a yardstick: banks, he says, are to be bought only after a crisis, at "
                      "about half of book.",
                "sp": "He is wary of large multiples of sales on businesses without profit, where everything has to "
                      "go right.",
                "roe": "He wants businesses with good returns on equity that reinvest what they keep.",
                "lev": "His analysis starts with the debt and with the liabilities that sit off the balance sheet.",
                "c04q": "A rising share count hurts an owner's return; he wants buybacks, and only below fair value."},
        "blind": ["Durable moats and industries with a few disciplined players",
                  "Whether management is honest and its accounting plain", "Pay tied to returns on capital",
                  "The price paid for buybacks against fair value",
                  "Whether an industry is moving from fierce competition to a few players"],
        "blind_note": "He calls himself a price zealot: protection comes from the quality of the business and the "
                      "price paid. Quality and fair value are his judgement; the screen sees only their trace in the "
                      "accounts. His documents in the library are all from 2023 on, so every rule is class B."},
    "v_grb": {
        "label": "Greenblatt", "short": "He",
        "one_line": "Companies that are cheap on operating earnings, on profit and on cash flow, earn high returns on "
                    "capital and on equity, carry little debt and are cutting their share count, each against their "
                    "sector.",
        "why": {"ey": "He values a business on pre-tax operating earnings against the whole value of the company, "
                      "debt included; his own study buys a high earnings yield.",
                "fcfy": "He looks at value as a private buyer would, from the cash the business produces.",
                "ep": "He compares the earnings yield with the ten-year bond and never uses a required yield below "
                      "six per cent.",
                "roe": "For financial companies he uses the price against earnings and the return on equity.",
                "roc": "He pays more for a business with a high return on capital; his study pairs it with the high "
                       "earnings yield.",
                "lev": "Debt shrinks the margin of safety; he does not want a cyclical business to carry it.",
                "c04q": "He wants management to buy back shares with spare cash, not waste it."},
        "blind": ["Whether he can value the business at all", "Earning power hidden in a complicated situation",
                  "What management is paid and owns, against how it acts",
                  "Where the business will be in several years",
                  "Good businesses hurt by too much debt or by one bad unit"],
        "blind_note": "The two central rules, a high earnings yield with a high return on capital, are the ones he "
                      "published as a formula; most of his statements here are from his 2005 lectures. His firm's "
                      "filed book holds about 900 names; the purchases checked are its conviction positions, by the "
                      "purchase study's rule."},
    # reading round 4 (A23 item 2, 2027-01-01)
    "v_dav": {
        "label": "Davis", "short": "He",
        "one_line": "Companies that are cheap on profit, earn well on their equity, grow their sales, are out of "
                    "favour and are holding their share count down, each against their sector.",
        "why": {"ep": "He is comfortable paying about 14 to 15 times earnings and wants the return to come from the "
                      "earnings yield, not from a higher valuation.",
                "roe": "He wants decent, lasting returns on equity; a low price against book value is not enough when "
                       "the business reinvests at a poor return.",
                "gr3": "He says profitable growth is worth more.",
                "c04q": "He describes the companies that kept doing well as ones whose share count did not rise.",
                "p03": "He looks for large mispricings in sectors and companies that are out of favour."},
        "blind": ["Whether the business has a lasting competitive advantage",
                  "Returns on the new capital the business puts to work",
                  "The culture of a financial company: how it reserves for losses and takes risk",
                  "The balance sheet and the risks he weighs one by one",
                  "Whether growth can last while the price stays low"],
        "blind_note": "He buys durable growth at a low price and holds for many years. A liking for larger companies "
                      "is read into his words, not stated, so it is not a rule. The filing checked is his firm's "
                      "(Davis Selected Advisers), so the purchases are the firm's. His documents in the library are "
                      "all from 2024 on, so every rule is class B."},
}
UNIVERSE = ("Every US company in this site's data with a share price of $5 or more, $2m or more traded a day and a "
            "known industry: about 1,750 companies (the rule allows up to the 3,000 largest; the data holds few banks, "
            "insurers and property companies). Every figure is ranked inside the company's own sector (eleven broad "
            "sectors).")
FORM = ("The paper portfolio holds the first 20 companies of the list at equal weight and is formed again at each "
        "quarter-end. That is the rule of this record, not his own sizing.")
RANKING = ("The list is ordered by the match score: how far the company sits on his side of the sector middle, "
           "averaged over the rules.")
NO_HISTORY = ("No back-test was run for this screen, on purpose. The investors were chosen on 2011-2025 returns, so "
              "those years cannot prove a rule drawn from the same investors. In the purchase study, stocks that "
              "merely resembled an investor's purchases on such figures did not beat similar stocks (between 1.3 "
              "points behind and 2.5 ahead over 12 months, none clear of chance), while the purchases themselves "
              "did, by 6.5 points. The screen is judged only on the lists it forms from 31 December 2026 on.")
DAY = {"2026-12-22": "22 December 2026", "2026-12-23": "23 December 2026", "2026-12-30": "30 December 2026",
       "2026-12-31": "31 December 2026", "2027-01-01": "1 January 2027"}
PICKS_NOTE = ("The number in brackets is the company's place inside its sector, from 0 (lowest) to 100. Sectors come "
              "from SEC industry codes, which class a few companies differently from the purchase study. This is a "
              "paper screen, not advice.")


def entry(spec):
    t = TEXT[spec["key"]]
    two = " and " in spec["investor"]
    rules = []
    sec = spec.get("sector")
    if sec:
        focus = sec["mode"] == "focus"
        rules.append({"id": "sector", "group": "Sector", "title": "Inside his field" if focus else "Not a sector he avoids",
                      "plain": ("The company is in %s." if focus else "The company is not in %s.") % sec["label"],
                      "number": "His stated field" if focus else "His stated exclusions",
                      "source": "his words", "src": "He states it; his purchases keep to it",
                      "why": sec["why"], "col": "Sector", "col_sub": ""})
    for i, (m, d) in enumerate(spec["criteria"]):
        g, title, plain, number, col, sub = RULE[(m, d)]
        r = {"id": m, "group": g, "title": title, "plain": plain, "number": number, "source": "our reading",
             "src": SRC[spec["class"][m]] if not two else SRC[spec["class"][m]].replace("He said", "They said").replace(
                 "He says", "They say").replace("his purchases", "their purchases"),
             "why": t["why"][m], "col": col, "col_sub": sub}
        if i < 2:
            r["phone"] = True
        rules.append(r)
    e = {"label": t["label"], "sub": "says and does",
         "from": "From what %s %s and what %s purchases show (%s)" % (
             spec["investor"], "say" if " and " in spec["investor"] else "says",
             "their" if " and " in spec["investor"] else "his", spec["firm"]),
         "one_line": t["one_line"], "universe": UNIVERSE, "form": FORM, "rules": rules, "ranking": RANKING,
         "blind": t["blind"], "blind_note": t["blind_note"],
         "labels": ["Paper screen, no edge shown", "Rules fixed on %s from his words and his purchases "
                    "of 2010-2025; each rule keeps only the side of the sector middle, not his own number" % DAY[spec["frozen"]]],
         "no_history": NO_HISTORY, "no_history_title": "%s: no back-test, on purpose" % t["label"],
         "picks_note": PICKS_NOTE, "no_y10": True, "frozen": spec["frozen"], "first_formation": "2026-12-31"}
    if spec.get("earlier") and len(spec["earlier"]) == 2:      # a third version (v_pil, 2026-12-31): both earlier ones
        e["labels"].append("Third version of these rules. The first, of %s, was replaced after the rest of %s documents "
                           "was read; the second, of %s, before it ran. %s" % (
                               DAY[spec["earlier"][0]["frozen"]], "their" if two else "his",
                               DAY[spec["earlier"][1]["frozen"]], t["changed3"].rstrip(".")))
    elif spec.get("earlier"):                    # a second version: say so, and what changed
        e["labels"].append("Second version of these rules. The first, of %s, was replaced after the rest of %s "
                           "documents was read, before it formed a list. %s" % (
                               DAY[spec["earlier"][-1]["frozen"]], "their" if two else "his", t["changed"].rstrip(".")))
    if " and " in spec["investor"]:
        e["labels"][1] = e["labels"][1].replace("his words and his", "their words and their").replace("his own", "their own")
        e["form"] = FORM.replace("his own", "their own")
        e["ranking"] = RANKING.replace("his side", "their side")
    if not spec.get("live", True):
        del e["first_formation"]                 # no record until it is switched on
        e["pending"] = {"title": "Live picks are not switched on",
                        "text": "%s invests in %s. The rules are on the Criteria page." % (
                            t["short"], spec.get("not_live") or "a field the public data does not cover")}
    return e


def build():
    crit = json.load(open(CRIT, encoding="utf-8"))
    spec = json.load(open(SPEC, encoding="utf-8"))
    spec["screens"] += json.load(open(SPEC_X, encoding="utf-8"))["screens"]      # page order: ver's, then verx's
    keep = [k for k in crit["order"] if not k.startswith("v_")]
    for k in [k for k in crit["screens"] if k.startswith("v_")]:
        del crit["screens"][k]
    for s in spec["screens"]:
        crit["screens"][s["key"]] = entry(s)
    # on the site: the live screens, then the ones that cannot run yet (a screen switched off without a reason is
    # in rehearsal and stays off the site)
    live = [s["key"] for s in spec["screens"] if s.get("live", True)]
    crit["order"] = keep + live + ([s["key"] for s in spec["screens"] if not s.get("live", True) and s.get("not_live")]
                                   if live else [])
    return crit


if __name__ == "__main__":
    txt = json.dumps(build(), indent=1, ensure_ascii=False) + "\n"
    if "--write" in sys.argv:
        open(CRIT, "w", encoding="utf-8").write(txt)
        print("written", CRIT)
    else:
        ok = open(CRIT, encoding="utf-8").read() == txt
        print("criteria.json matches" if ok else "criteria.json DIFFERS")
        sys.exit(0 if ok else 1)

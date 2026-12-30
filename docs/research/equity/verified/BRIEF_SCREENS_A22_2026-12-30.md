# Build brief: the screens that follow from reading round 3 (A22 items 2, 3 and 6; 2026-12-30)

Builder: Opus. Start from main, own branch `agents/screens-a22-1`, own clone under `/tmp`, commit and push after every
step (`[skip actions]`, author `Claude <noreply@anthropic.com>`); never push to main. Read first:
`docs/research/equity/V04_REGISTRATION.md` addendum A22 items 2, 3 and 6; `docs/research/equity/verified/
VERIFIED_CRITERIA_SPEC_v1.md` sections 7 and 10a; `verified/CHECK_VER_CODE_V2_2026-12-23.md` (what the last check of
this code found); `screens/ver.py`; `tools/equity/verified/make_spec.py`, `make_text.py`, `sectors.py`; the pins in
`tests/screens_smoke.py`.

## What the registered rule gave (public part only)

Round 3 read David Einhorn, Chris Bloomstran and Joel Greenblatt (six blind readers, three second readers, every quote
found by the script; verdicts by the fixed rule on the purchase profiles of `eq_reva_v1`). By A22 item 3 (three
verified criteria of kind explicit or direct with a public form):

| key | investor, firm | criteria (measure, side, class), in this order | sector rule |
|---|---|---|---|
| `v_blo` | Chris Bloomstran, Semper Augustus | ep + B, bp + B, sp + B, roe + B, lev - B, c04q - B | none |
| `v_grb` | Joel Greenblatt, Gotham | ey + A, fcfy + B, ep + B, roe + A, roc + A, lev - A, c04q - A | none |

Einhorn: one such criterion, so no screen. Both screens: version 1, frozen 2026-12-30, live. The statements, the
verdict tables and the industry tables are private and you do not need them: do not open `/home/claude/rev_private`,
`/home/claude/said_work` or `/home/claude/newsys`.

## What to build

1. **Three public forms, exactly as spec section 10a fixes them** (quote its table rows in the code comments):
   `roe`, `lev`, `sp`. If total assets is not among the concepts the company store reads, add it the way the other
   balance-sheet concepts are read (as filed, at the latest balance sheet) and say in your report what that needed.
   A missing figure fails the criterion (section 7). `ENGINE` becomes `ver-live-1.2.0`; `RULE` stays
   `ver-live-1.0.0`; the sixteen existing forms and the hash of every existing screen must not change: show it with
   a test (same rows, same lists, same hashes before and after on the test panel).
2. **`make_spec.py`**: the two rows above in `SCREENS` (a date constant for 2026-12-30), `--write`, nothing typed by
   hand into `verified.json`. First formation: the module's rule as it stands (A22 item 6: the first quarter-end
   scan after a screen is frozen and runs; do not change `FIRST_FORMATION`).
3. **`make_text.py`**: `RULE` entries for (sp, +), (roe, +), (lev, -) in the style of the others, a `DAY` entry, and
   the two `TEXT` entries below, word for word; `--write`.
4. **Everything that lists the screens** (the order on the site, the status, `run.py`, the workflows' counts-only
   lines, `tests/screens_smoke.py` pins `PIN_SPEC` and `PIN_CODE`, the page check) so that both screens run like the
   other says-and-does screens. Keep changes to `screens/run.py` and to the workflows as small as you can: a second
   branch (the screens feed) changes those files tonight and is merged before yours; you will be asked to rebase.
   Do not touch `screens/kan.py`, `screens/artifact/`, `desks/*`.
5. **Tests**: every rule of the three new forms (each missing-value case of section 10a; equity not positive; the
   sum of market value and net debt not positive; total assets missing or not positive), the two new specs, at
   least 12 planted faults of your own caught. `tests/screens_smoke.py` passes (its line 192 is known to fail in
   about 3% of runs: run again once before reading a failure there). Never run `tests/run_tests.py`.
6. **Rehearsal**: `gh workflow run screens_dry.yml --ref agents/screens-a22-1` (counts only; if the workflow answers
   404 right after a push, look at `gh run list` before trying again). Report its run id and the counts it prints
   for the two new screens (companies with every figure, passers), no company.

Hard rules: the repository is public: no company, ticker or single return in any file, log or commit; no purchase
figure of any investor. Report counts only: head, test counts, planted faults caught and missed, the rehearsal's run
id and counts, every point not done or done differently with one line why.

## Page texts (public paraphrase; word for word)

```python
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
```

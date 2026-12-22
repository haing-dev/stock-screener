"""Independent code check of part 4 (CHECK_PART4_CODE.md): M3 at resolution. A cycle is written with the stub CLI on an
INVENTED store; afterwards a market's history BEFORE o is changed (a 'restated' download) so that a choice re-made on
the new store differs; the resolve step must still read the market frozen at the cycle. Prints FROZEN KEPT / REMADE.

    python3 tools/forecast_power/check/remake_check.py
"""
import datetime as dt
import json
import os
import shutil
import sys
import tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import forecasts_fixtures as FX  # noqa: E402
from macro.forecasts import ai as AI, cycle as CY, data as D, events as E, ledger as LG, resolve as RS  # noqa: E402


def main():
    d = tempfile.mkdtemp(prefix="remake_")
    mon, fc = FX.make(d, end=dt.date(2026, 12, 18))
    os.environ.update({"FORECAST_CLAUDE_BIN": os.path.join(ROOT, "tests", "forecasts_stub_claude.py"),
                       "FORECAST_STUB_MODE": "ok", "FORECAST_STUB_DIR": d})
    os.environ.pop("FORECAST_RUN_COUNTER", None)
    led_dir = os.path.join(d, "led")
    os.makedirs(led_dir)
    led = LG.Ledger(led_dir)
    o = dt.date(2026, 6, 12)
    tiles = [{"id": "vix", "name": "VIX", "what": "w", "value": 15.0, "unit": "", "score": 30, "fifth": 2,
              "data_month": "2026-05", "age": 0, "group": "priced", "cls": "A"}]
    prep = CY.prepare(mon, fc, o, {"cycle": "1"}, board_fn=lambda o_: {"tiles": tiles, "group_scores": {}})
    an = CY.run_analysts(prep, AI.Guard(26), log=lambda *a: None)
    CY.write_cycle(led, prep, an, (None, "not run", [], ""), "1", dt.date(2026, 6, 13),
                   {"id": "t", "attempt": 1, "start": ""}, False, "claude-opus-5-5", "stub", False)
    ev = next(e for e in E.load()[0]["events"] if e["id"] == "C3_MOVE_EXTENDS")
    k0 = int(prep["frozen"]["C3_MOVE_EXTENDS"]["mk"][0])
    m0 = RS.MOVE_MARKETS[k0]
    # restate another market's history before o with a big 6-month move so that a re-made choice picks it
    other = "GLD" if m0 != "GLD" else "SPY"
    p = os.path.join(fc, "D_%s.csv" % other)
    rows = D.read_csv(p)
    import math
    a = dt.date(2025, 11, 1)
    new, j = [], 0
    for x, v in rows:
        if a <= x:
            j += 1
            v = 100.0 * math.exp(0.004 * j + 0.0005 * math.sin(j))      # a smooth, strong 6-month rise
        new.append((x, v))
    FX._w(p, new)
    ctx_o = RS.Ctx(D.Data(mon, fc, D.series_map(E.load()[0]), cut=o))
    k1 = int(RS.freeze(ctx_o, ev, np.array([ctx_o.n - 1]))["mk"][0])
    CY.resolve_due(led, mon, fc, "r", dt.datetime(2027, 6, 30, tzinfo=dt.timezone.utc))
    used = [json.loads(r["values_used"]) for r in led.rows("forecast_outcomes.csv")
            if r["event_id"] == "C3_MOVE_EXTENDS" and r["status"] == "resolved"]
    keys = {k for u in used for k in u}
    print("frozen %s, re-made on the restated store %s, resolution read %s" % (m0, RS.MOVE_MARKETS[k1], sorted(keys)))
    if k1 == k0:
        print("INCONCLUSIVE (the restatement did not move the choice)")
    print("FROZEN KEPT" if keys == {m0} else "REMADE")
    shutil.rmtree(d)


if __name__ == "__main__":
    main()

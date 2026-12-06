"""mon_lseg_v1: market monitor LSEG fifths (MONITOR_PROTOCOL.md part 1, class L). Reads the saved monitor workbooks
MON1-MON3 (history, refreshed once) and MONW_weekly (refreshed every week) and prints, per licensed indicator, the
real-time fifth (1-5) and flag (score 80 or more) for every month, plus block statuses, counts, dates and the formula
that worked per role. NO VALUE IS PRINTED (licence: values stay on the PC). The cloud side turns this report into
macro/site_data/monitor/lseg_buckets.csv with tools/bbgq/mon_lseg_from_report.py.
Folder: env MON_LSEG_DIR, else G:\\My Drive\\Screener project\\LSEG\\11_monitor. Needs local\\lib\\lsegdata.py (deployed)
and local\\lib\\mon_lseg.py (copy tools/bbgq/lib/mon_lseg.py there and read it back before queuing)."""
import os
import sys

sys.path[:0] = [os.path.join(os.getcwd(), "lib"), os.path.join(os.getcwd(), "pylib")]

import datetime as dt  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

T0 = time.time()
FOLDER = os.environ.get("MON_LSEG_DIR") or r"G:\My Drive\Screener project\LSEG\11_monitor"
print("=== mon_lseg_v1 ===", dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
if not os.path.isdir(FOLDER):
    print("FOLDER NOT FOUND", FOLDER)
    print("=== END ===")
    sys.exit(0)
try:
    import lsegdata as LD
    import mon_lseg as ML
    for line in ML.report(FOLDER, LD):
        print(line)
except Exception as e:  # noqa: BLE001
    print("FAILED", type(e).__name__, str(e)[:300])
    print("".join(traceback.format_exc().splitlines(True)[-6:]))
print("=== END === %.0fs" % (time.time() - T0))

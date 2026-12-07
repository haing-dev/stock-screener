"""mon_lseg_v1: market monitor LSEG fifths (MONITOR_PROTOCOL.md part 1, class L; monitor-1.0.1). Reads the saved monitor
workbooks MON1-MON3 (history, refreshed once) and MONW_weekly (refreshed every week), computes per licensed indicator the
real-time fifth (1-5) and flag (score 80 or more) for every month, and prints only block statuses, counts, dates and the
formula that worked per role. NO VALUE AND NO FIFTH IS PRINTED IN READABLE FORM (licence; check M5): the fifths are
sealed with the site password that the user saved once in <folder>\\site_key.txt (AES-256-GCM; tools/bbgq/lib/mon_seal.py)
and printed as ENC lines (ciphertext, base64); the job also saves <folder>\\lseg_buckets.enc. Without site_key.txt it
writes no fifths at all and says so. The cloud side turns the report into macro/site_data/monitor/lseg_buckets.enc with
tools/bbgq/mon_lseg_from_report.py; the site build decrypts it into its encrypted payload.
Folder: env MON_LSEG_DIR, else G:\\My Drive\\Screener project\\LSEG\\11_monitor. Needs local\\lib\\lsegdata.py (deployed)
and local\\lib\\mon_lseg.py + local\\lib\\mon_seal.py (copy tools/bbgq/lib/mon_lseg.py and mon_seal.py there and read
them back before queuing)."""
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
    for line in ML.report(FOLDER, LD, key_path=os.path.join(FOLDER, ML.KEY_FILE)):
        print(line)
except Exception as e:  # noqa: BLE001
    # check S9: the exception type and where it happened only; a message or traceback text could echo a cell value
    tb = traceback.extract_tb(e.__traceback__)
    where = ["%s:%d" % (os.path.basename(f.filename), f.lineno) for f in tb[-3:]]
    print("FAILED", type(e).__name__, "at", " <- ".join(reversed(where)))
print("=== END === %.0fs" % (time.time() - T0))

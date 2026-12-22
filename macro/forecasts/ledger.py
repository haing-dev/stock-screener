"""Part 4's ledger files on branch monitor-record (4.12): append-only. A manifest (forecasts_manifest.json) records the
sha256 of every part-4 file as last written by this code; before any step the files are compared with it and every step
stops ("LEDGER CHANGED", 4.15) if a row was changed or removed or a file was added by anything else. views_ledger.csv
(part 3) is not part 4's and is not checked here. Files under forecast_packs/, reads/ and checkpoints/ are written once
and never rewritten."""
import csv
import hashlib
import io
import json
import os

MANIFEST = "forecasts_manifest.json"
COLS = {
    "forecasts_cycles.csv": ["cycle", "saturday", "status", "reason", "origin", "run_id", "run_attempt", "started_utc",
                             "pushed_utc", "late", "events_sha256", "sheet_sha256", "model_id", "cli_version",
                             "ai_calls", "discards", "tokens_in", "tokens_out"],
    "forecasts_ledger.csv": ["cycle", "origin", "analyst", "event_id", "horizon", "end_rule", "p_run1", "p_run2",
                             "p_run3", "n_valid_runs", "n_replaced", "p", "usual_rate", "usual_n", "trend_sign",
                             "trend_rate", "trend_n", "status", "late", "sheet_sha256", "events_sha256",
                             "prompt_sha256", "card_sha256", "model_id"],
    "forecast_outcomes.csv": ["cycle", "event_id", "horizon", "end_day", "resolved_utc", "run_id", "outcome", "status",
                              "reason", "values_used", "store_commits"],
    "scenarios_ledger.csv": ["cycle", "origin", "scenario", "name", "components", "p", "usual_product", "hist_joint",
                             "control_product", "priced_ids", "status"],
    "scenarios_outcomes.csv": ["cycle", "scenario", "resolved_utc", "outcome", "status", "reason"],
    "situations_ledger.csv": ["week", "board_month", "board_sha256", "situation", "version", "industry", "state",
                              "switch_on", "counted", "main_target", "horizon_months", "H", "E", "u", "odds", "scored",
                              "behaving", "behaving_move_sd"],
    "situations_odds_other.csv": ["week", "situation", "target", "horizon_months", "H", "E", "u", "odds"],
    "board_ledger.csv": ["week", "board_sha256", "tile", "class", "value", "score", "fifth", "data_month"],
    "monitor_portfolio_ledger.csv": ["week", "moves_active", "weight_us_stocks", "weight_tsy_7_10", "note"],
    "model_changes.csv": ["date", "first_cycle", "old_id", "new_id", "reason", "code_version"],
}
WRITE_ONCE_DIRS = ("forecast_packs", "reads", "checkpoints")


class LedgerChanged(RuntimeError):
    """4.15: a part-4 ledger file differs from what the code expects: every step stops."""


def _sha(b):
    return hashlib.sha256(b).hexdigest()


class Ledger:
    def __init__(self, root):
        self.root = root
        self.man_path = os.path.join(root, MANIFEST)
        self.man = json.load(open(self.man_path)) if os.path.exists(self.man_path) else {"files": {}}

    def _part4_files(self):
        out = []
        for name in COLS:
            if os.path.exists(os.path.join(self.root, name)):
                out.append(name)
        for d in WRITE_ONCE_DIRS:
            base = os.path.join(self.root, d)
            for dp, _dn, fns in os.walk(base):
                for fn in fns:
                    out.append(os.path.relpath(os.path.join(dp, fn), self.root).replace(os.sep, "/"))
        return sorted(out)

    def check(self):
        """Raise LedgerChanged if any part-4 file differs from the manifest (changed, missing or unknown)."""
        have = set(self._part4_files())
        want = set(self.man["files"])
        bad = []
        for f in sorted(want - have):
            bad.append("missing %s" % f)
        for f in sorted(have - want):
            bad.append("not written by this code: %s" % f)
        for f in sorted(have & want):
            if _sha(open(os.path.join(self.root, f), "rb").read()) != self.man["files"][f]:
                bad.append("changed %s" % f)
        if bad:
            raise LedgerChanged("LEDGER CHANGED: " + "; ".join(bad[:10]))
        return True

    def _record(self, rel):
        self.man["files"][rel] = _sha(open(os.path.join(self.root, rel), "rb").read())
        with open(self.man_path, "w") as f:
            json.dump(self.man, f, indent=1, sort_keys=True)

    def rows(self, name):
        p = os.path.join(self.root, name)
        if not os.path.exists(p):
            return []
        with open(p, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def append(self, name, rows):
        """Append rows (dicts) to a ledger CSV; the existing bytes stay an unchanged prefix. -> rows written."""
        rows = list(rows)
        if not rows:
            return 0
        self.check()
        p = os.path.join(self.root, name)
        cols = COLS[name]
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n", extrasaction="raise")
        new = not os.path.exists(p)
        if new:
            w.writeheader()
        for r in rows:
            w.writerow({c: _cell(r.get(c)) for c in cols})
        old = b"" if new else open(p, "rb").read()
        with open(p, "wb") as f:
            f.write(old + buf.getvalue().encode("utf-8"))
        assert open(p, "rb").read()[:len(old)] == old
        self._record(name)
        return len(rows)

    def write_once(self, rel, data):
        """Write a file under forecast_packs/, reads/ or checkpoints/; refuse if it exists (never rewritten)."""
        assert rel.split("/")[0] in WRITE_ONCE_DIRS
        p = os.path.join(self.root, rel)
        if os.path.exists(p):
            raise LedgerChanged("refused: %s exists (written once, never rewritten)" % rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        self._record(rel)


def _cell(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        if v != v:
            return ""
        return "%.10g" % v
    return str(v)

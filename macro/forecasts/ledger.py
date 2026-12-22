"""Part 4's ledger files on branch monitor-record (4.12): append-only. A manifest (forecasts_manifest.json) records the
sha256 of every part-4 file as last written by this code; before any step the files are compared with it and every step
stops ("LEDGER CHANGED", 4.15) if a row was changed or removed or a file was added by anything else. views_ledger.csv
(part 3) is not part 4's and is not checked here. Files under forecast_packs/, reads/ and checkpoints/ are written once
and never rewritten."""
import contextlib
import csv
import hashlib
import io
import json
import os
import subprocess

MANIFEST = "forecasts_manifest.json"
COLS = {
    "forecasts_cycles.csv": ["cycle", "saturday", "status", "reason", "origin", "run_id", "run_attempt", "started_utc",
                             "pushed_utc", "late", "events_sha256", "sheet_sha256", "model_id", "cli_version",
                             "ai_calls", "discards", "tokens_in", "tokens_out"],
    "forecasts_ledger.csv": ["cycle", "origin", "analyst", "event_id", "horizon", "end_rule", "p_run1", "p_run2",
                             "p_run3", "n_valid_runs", "n_replaced", "p", "usual_rate", "usual_n", "trend_sign",
                             "trend_rate", "trend_n", "trend_note", "status", "late", "sheet_sha256", "events_sha256",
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


MANIFEST_NOTE = ("4.20 item 4: forecasts_manifest.json holds the sha256 of every part-4 file as last written by the code; "
                 "it is the one part-4 file that is rewritten (at every write).")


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

    def check_history(self, refs=("HEAD", "HEAD~1")):
        """Check S8: the manifest alone cannot catch a CSV edited together with it. For each ref that exists in the
        checkout's git history (the previous commits of monitor-record), the bytes of each part-4 CSV there must be a
        prefix of the current file, and every file under forecast_packs/, reads/ and checkpoints/ there must be
        unchanged and still present. -> number of refs checked. Raises LedgerChanged."""
        if not os.path.isdir(os.path.join(self.root, ".git")):
            return 0
        done, bad = 0, []
        for ref in refs:
            ls = subprocess.run(["git", "-C", self.root, "ls-tree", "-r", "--name-only", ref], capture_output=True,
                                text=True)
            if ls.returncode != 0:
                continue
            done += 1
            for rel in ls.stdout.split("\n"):
                rel = rel.strip()
                if not rel or rel == MANIFEST:
                    continue
                csv_file = rel in COLS
                once = rel.split("/")[0] in WRITE_ONCE_DIRS
                if not (csv_file or once):
                    continue
                old = subprocess.run(["git", "-C", self.root, "show", "%s:%s" % (ref, rel)], capture_output=True).stdout
                p = os.path.join(self.root, rel)
                if not os.path.exists(p):
                    bad.append("%s removed since %s" % (rel, ref))
                    continue
                cur = open(p, "rb").read()
                if csv_file and not cur.startswith(old):
                    bad.append("%s: rows changed or removed since %s" % (rel, ref))
                if once and cur != old:
                    bad.append("%s: changed since %s (written once)" % (rel, ref))
        if bad:
            raise LedgerChanged("LEDGER CHANGED: " + "; ".join(bad[:10]))
        return done

    @contextlib.contextmanager
    def transaction(self):
        """Check S2: a cycle is written whole or not at all. Inside the block, appends and write-once files are kept
        only if the block ends without an exception; otherwise every part-4 file and the manifest are put back."""
        snap = {}
        for name in list(COLS) + [MANIFEST]:
            p = os.path.join(self.root, name)
            snap[name] = open(p, "rb").read() if os.path.exists(p) else None
        before = set(self._part4_files())
        man = json.loads(json.dumps(self.man))
        try:
            yield self
        except BaseException:
            for rel in set(self._part4_files()) - before:
                os.remove(os.path.join(self.root, rel))
            for name, b in snap.items():
                p = os.path.join(self.root, name)
                if b is None:
                    if os.path.exists(p):
                        os.remove(p)
                else:
                    with open(p, "wb") as f:
                        f.write(b)
            self.man = man
            raise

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


def record_model_change(led, date, first_cycle, old_id, new_id, reason, code_version):
    """Check S11: the writer of model_changes.csv (4.5 item 9, 4.12). Called once, by the logged code version that
    changes the pinned model id (prompts.PINNED_MODEL), before that version's first cycle. -> rows written (0 if the
    same change is already recorded)."""
    for r in led.rows("model_changes.csv"):
        if r["old_id"] == old_id and r["new_id"] == new_id and r["first_cycle"] == str(first_cycle):
            return 0
    if not (old_id and new_id and old_id != new_id and reason and code_version):
        raise ValueError("a model change needs an old id, a different new id, a reason and the code version")
    return led.append("model_changes.csv", [{"date": date, "first_cycle": first_cycle, "old_id": old_id,
                                             "new_id": new_id, "reason": reason, "code_version": code_version}])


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

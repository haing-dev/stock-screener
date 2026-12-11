"""Pinned inputs of the view system (MONITOR_PROTOCOL.md 3.12 items 1-3, 12) and the board readings a view reads.

- pins(): checks every pinned hash of 3.12 item 12 (sha256 of board_history.json and states_deciding.csv; the commits of
  the raw store and of situations-inputs must resolve in the repository) and assembles the raw store (macro-data
  264d0a2 + monitor-data d28d93a as cache/macro/raw/monitor) and the menu / targets files (situations-inputs 8a941ade)
  into a work folder with `git archive` / `git show`. Stops (SystemExit) if anything differs. When the weekly rebuild
  has moved the working board_history.json on, the pinned board is read from the git history of its path (3.13 (i)).
- Readings: S(x), G(g), val(x) (only where x is scored, 3.12 item 1), FF (FRED FEDFUNDS monthly from the pinned raw
  store, read as fed_gate reads it, 3.12 item 2), the board's S&P 500 month-end level (3.12 item 3) and the deciding
  states of part 2 (V15). From 1975-01 everything comes from the pinned board_history.json; months before 1975 (needed
  for look-backs and t - 6 at the start) come from the runner's full grid: macro.monitor.board.compute on the same
  pinned raw store, rounded exactly as board_history.json stores it (scores and group scores whole numbers, values to 4
  significant digits, S&P to 6), and the full grid must equal board_history.json from 1975-01 (else stop). The
  alternative reading (no board reading before 1975-01) is available as pre1975='none' for the checker
  (BUILD_NOTE, 'needs the checker' item 1).

Every loader takes a cut date (the truncation test): board history rows after the cut month are dropped, the raw store is
read with the board's own cut, the menu / targets rows after the cut month are dropped."""
import hashlib
import io
import json
import os
import subprocess
import tarfile
import tempfile

import numpy as np
import pandas as pd

from . import registry as VR

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _git(repo, *args, binary=False):
    r = subprocess.run(["git", "-C", repo] + list(args), capture_output=True)
    if r.returncode != 0:
        raise SystemExit("git %s failed: %s" % (" ".join(args), r.stderr.decode(errors="replace")[-300:]))
    return r.stdout if binary else r.stdout.decode()


def pinned_from_git(repo, rel, want, out_dir=None, log=print):
    """3.13 (i): the content of `rel` with sha256 `want` from the git history of that path (commits that touched it,
    newest first). -> path of a copy OUTSIDE the repository (sha256 checked after writing), or None when no commit
    holds it (also in a shallow clone, or outside a git repository)."""
    r = subprocess.run(["git", "-C", repo, "log", "--format=%H", "--", rel], capture_output=True)
    commits = r.stdout.decode().split() if r.returncode == 0 else []
    dest = os.path.join(out_dir or tempfile.gettempdir(),
                        "views_pinned_%s_%s%s" % (os.path.splitext(os.path.basename(rel))[0], want[:12],
                                                  os.path.splitext(rel)[1]))
    for c in commits:
        s = subprocess.run(["git", "-C", repo, "show", "%s:%s" % (c, rel)], capture_output=True)
        if s.returncode != 0 or hashlib.sha256(s.stdout).hexdigest() != want:
            continue
        if not (os.path.exists(dest) and sha256(dest) == want):        # an existing copy is reused only if it checks
            tmp = "%s.%d.tmp" % (dest, os.getpid())
            with open(tmp, "wb") as f:
                f.write(s.stdout)
            os.replace(tmp, dest)
        if sha256(dest) != want:
            raise SystemExit("PIN DIFFERS: the copy of %s from commit %s does not have the pinned sha256: no view is "
                             "computed" % (rel, c[:7]))
        log("pinned board read from commit %s: the working file has moved on (weekly rebuild)" % c[:7])
        return dest
    return None


def check_pins(repo=REPO, board=None, states=None, log=print):
    """3.12 item 12: every pinned hash; -> dict of what was checked. Stops if any differs. 3.13 (i): when the working
    board_history.json has moved on (weekly rebuild) and no board path is given, the pinned board is read from the git
    history of its path; a board path given explicitly is checked strictly."""
    out = {}
    for key in ("board_history", "states_deciding"):
        rel, want = VR.PINS[key]
        given = {"board_history": board, "states_deciding": states}[key]
        p = given or os.path.join(repo, rel)
        got = sha256(p) if os.path.exists(p) else None
        if key == "board_history" and not given and got != want:
            q = pinned_from_git(repo, rel, want, log=log)
            if q is None:
                raise SystemExit("PIN DIFFERS: %s sha256 %s, pinned %s, and no commit in the git history of that path "
                                 "holds the pinned content (fetch main's full history, e.g. git fetch --unshallow "
                                 "origin main): no view is computed" % (rel, got or "(file missing)", want))
            p, got = q, sha256(q)
        if got is None:
            raise SystemExit("pinned input missing: %s" % p)
        if got != want:
            raise SystemExit("PIN DIFFERS: %s sha256 %s, pinned %s: no view is computed" % (rel, got, want))
        out[key] = {"path": p, "sha256": got}
    for key in ("monitor_data", "macro_data", "situations_inputs"):
        want = VR.PINS[key]
        got = _git(repo, "rev-parse", "--verify", "-q", want + "^{commit}").strip()
        if got != want:
            raise SystemExit("PIN DIFFERS: commit %s not found in %s (fetch the branches first)" % (want, repo))
        out[key] = got
    h = json.load(open(out["board_history"]["path"]))
    if h.get("version") != VR.BOARD_VERSION:
        raise SystemExit("board version %s, pinned %s" % (h.get("version"), VR.BOARD_VERSION))
    log("pins OK: board_history %s..., states_deciding %s..., monitor-data %s, macro-data %s, situations-inputs %s" % (
        out["board_history"]["sha256"][:12], out["states_deciding"]["sha256"][:12], out["monitor_data"][:7],
        out["macro_data"][:7], out["situations_inputs"][:7]))
    return out


def assemble(work, repo=REPO, log=print):
    """Raw store and menu / targets at the pinned commits into `work` (reused when the stamp matches)."""
    raw = os.path.join(work, "raw")
    sit = os.path.join(work, "situations_inputs")
    stamp = os.path.join(work, "STAMP.json")
    want = {k: VR.PINS[k] for k in ("monitor_data", "macro_data", "situations_inputs")}
    if os.path.exists(stamp) and json.load(open(stamp)) == want:
        return raw, sit
    os.makedirs(os.path.join(raw, "monitor"), exist_ok=True)
    os.makedirs(sit, exist_ok=True)
    for commit, dest in ((VR.PINS["macro_data"], raw), (VR.PINS["monitor_data"], os.path.join(raw, "monitor"))):
        data = _git(repo, "archive", commit, binary=True)
        with tarfile.open(fileobj=io.BytesIO(data)) as tf:
            tf.extractall(dest, filter="data")
    for name in ("menu.csv", "targets.csv", "fund_start.json", "menu_first.csv", "manifest.json"):
        with open(os.path.join(sit, name), "wb") as f:
            f.write(_git(repo, "show", "%s:%s" % (VR.PINS["situations_inputs"], name), binary=True))
    json.dump(want, open(stamp, "w"))
    log("assembled pinned raw store and situations inputs in %s" % work)
    return raw, sit


# ================================================================== readings
def _rnd_score(x):
    return np.nan if pd.isna(x) else float(int(round(x)))


class Readings:
    """Board readings on a monthly index from the full grid's first month to the board's last month.

    S, V: DataFrames (indicator columns); G: group scores; spx, FF: Series; states: DataFrame of S01..S14 (1, 0, NaN)."""

    def __init__(self, months, S, V, G, spx, FF, states, first_board, meta=None):
        self.months = months
        self.S, self.V, self.G, self.spx, self.FF, self.states = S, V, G, spx, FF, states
        self.first_board = first_board
        self.meta = meta or {}
        self.pos = {p: k for k, p in enumerate(months)}
        self._S = {c: S[c].values for c in S.columns}
        self._V = {c: V.where(S.notna())[c].values for c in V.columns}      # val(x) only where x is scored
        self._G = {c: G[c].values for c in G.columns}
        self._spx = spx.values
        self._FF = FF.values
        self._st = {c: states[c].values for c in states.columns}

    def S_(self, x, k):
        if k < 0:
            return None
        v = self._S[x][k]
        return None if v != v else float(v)

    def val(self, x, k):
        if k < 0:
            return None
        v = self._V[x][k]
        return None if v != v else float(v)

    def G_(self, g, k):
        if k < 0:
            return None
        v = self._G[g][k]
        return None if v != v else float(v)

    def ff(self, k):
        if k < 0:
            return None
        v = self._FF[k]
        return None if v != v else float(v)

    def spx_(self, k):
        if k < 0:
            return None
        v = self._spx[k]
        return None if v != v else float(v)

    def state(self, sid, k):
        if k < 0 or sid not in self._st:
            return None
        v = self._st[sid][k]
        return None if v != v else float(v)


def load_history(path, cut_month=None):
    h = json.load(open(path))
    months = pd.PeriodIndex(h["months"], freq="M")
    keep = np.ones(len(months), bool) if cut_month is None else (months <= cut_month)
    months = months[keep]
    f = lambda d: pd.DataFrame({k: [np.nan if v is None else float(v) for v in np.asarray(arr, dtype=object)[keep]]
                                for k, arr in d.items()}, index=months)
    S, V, G = f(h["score"]), f(h["value"]), f(h["group_score"])
    spx = pd.Series([np.nan if v is None else float(v) for v in np.asarray(h["spx"], dtype=object)[keep]], index=months)
    return {"months": months, "S": S, "V": V, "G": G, "spx": spx, "version": h.get("version")}


def load_states(path, cut_month=None):
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    idx = pd.PeriodIndex(df.pop("month"), freq="M")
    out = df.apply(lambda c: pd.to_numeric(c.replace("", np.nan), errors="coerce"))
    out.index = idx
    if cut_month is not None:
        out = out[out.index <= cut_month]
    return out


def full_grid(raw, cut=None):
    """The runner's full grid (board.compute on the pinned raw store), rounded as board_history.json stores it."""
    from ..monitor import board as B
    res = B.compute(raw, cut=cut)
    S = res["scores"].apply(lambda c: c.map(_rnd_score))
    G = res["groups"].apply(lambda c: c.map(_rnd_score))
    V = res["values"].apply(lambda c: c.map(lambda x: np.nan if pd.isna(x) else B._r(float(x))))
    spx = res["spx"].map(lambda x: np.nan if pd.isna(x) else B._r(float(x), 6))
    return {"S": S, "V": V, "G": G, "spx": spx.astype(float), "grid": res["store"].grid}


def fed_funds(raw, grid, cut=None):
    """3.12 item 2: FRED FEDFUNDS monthly average from the pinned raw store, month m read at the end of m (as fed_gate:
    Store.monthly with the board's default carry)."""
    from ..monitor.store import Store
    from ..monitor import registry as MR
    st = Store(raw, MR.GRID_START, cut=cut)
    return st.monthly("FEDFUNDS").v.reindex(grid)


USED_VALUES = ("oil_12m", "dollar_12m", "curve", "baa_speed", "m2", "trend", "core_cpi", "realyield", "y10_12m",
               "oil_curve", "fed_gate", "cpi_speed")


def readings(raw, board_path, states_path, cut=None, pre1975="grid", grid_frame=None, check=True, log=print):
    """-> Readings. cut: a date (YYYY-MM-DD) for the truncation test. grid_frame: a precomputed full_grid() of the same
    raw store and cut (to avoid recomputing)."""
    cm = pd.Period(cut, "M") if cut is not None else None
    H = load_history(board_path, cm)
    st = load_states(states_path, cm)
    fg = grid_frame if grid_frame is not None else full_grid(raw, cut=cut)
    last = H["months"][-1]
    first = H["months"][0]
    grid = fg["grid"]
    months = grid[grid <= last]
    meta = {"board_version": H["version"], "pre1975": pre1975}
    if check:
        # the full grid must equal board_history.json from its first month (scores, group scores, the used values, spx)
        bad = {}
        for name, a, b in (("score", H["S"], fg["S"]), ("group", H["G"], fg["G"])):
            x, y = a, b.reindex(H["months"])[a.columns]
            d = ~((x == y) | (x.isna() & y.isna()))
            if d.values.any():
                bad[name] = int(d.values.sum())
        x, y = H["V"][list(USED_VALUES)], fg["V"].reindex(H["months"])[list(USED_VALUES)]
        d = ~((x == y) | (x.isna() & y.isna()))
        if d.values.any():
            bad["value (used readings)"] = int(d.values.sum())
        d = ~((H["spx"] == fg["spx"].reindex(H["months"])) | (H["spx"].isna() & fg["spx"].reindex(H["months"]).isna()))
        if d.any():
            bad["spx"] = int(d.sum())
        meta["grid_vs_history_mismatches"] = bad
        if bad:
            raise SystemExit("full grid differs from board_history.json: %s: no view is computed" % bad)

    def stitch(hist, grid_df):
        pre = grid_df.reindex(index=months[months < first], columns=hist.columns)
        if pre1975 == "none":
            pre = pre * np.nan
        return pd.concat([pre, hist]).reindex(months)

    S = stitch(H["S"], fg["S"])
    V = stitch(H["V"], fg["V"])
    G = stitch(H["G"], fg["G"])
    pre_spx = fg["spx"].reindex(months[months < first])
    if pre1975 == "none":
        pre_spx = pre_spx * np.nan
    spx = pd.concat([pre_spx, H["spx"]]).reindex(months)
    FF = fed_funds(raw, months, cut=cut)
    states = st.reindex(months)
    return Readings(months, S, V, G, spx, FF, states, first, meta)

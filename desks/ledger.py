"""The desks' ledger (SYSTEM_REGISTRATION_v1.md section 3 and 24.5-24.14): branch desk-record, append-only, never
force-pushed. Layout of a checkout of the branch:

  <desk id>/<scan day>/part1/manifest.json          the scan (24.11), or the record of a scan not made (24.9)
  <desk id>/<scan day>/part1/<name>.seal            sealed with the site password (screens' Sealer: gzip + AES-GCM)
  <desk id>/<scan day>/part2/...                    the month that ended at that scan day (24.12)
  <desk id>/<scan day>/part2-restated-<day>/...     a restated month (24.14)
  <desk id>/rekey-<day>/manifest.json + copies      the sealed files written again under a new password (24.10)

Every manifest is clear (24.13) and holds the sha256 of every file of its part as stored, of the code that ran, of
desks/registry.json and of CHANGES.md, and the sha256 of the manifest written before it for the same desk (seq and
prev), so that the chain is checked without the password (ledger_check). A part is written once: a write refuses
any path that exists already, and verify_append refuses a tree in which any earlier path changed or went away.
"""
import hashlib
import json
import os
from datetime import date, datetime, timedelta, timezone

VERSION = "ledger-1.0.2"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALT = os.path.join(ROOT, "screens", "data", "site_salt.json")
LATE_DAYS = 10
MAN = "manifest.json"


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(path):
    with open(path, "rb") as f:
        return sha_bytes(f.read())


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------------------------------------- times (24.7)
def easter(y):
    """Gregorian Easter Sunday (anonymous algorithm)"""
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    month = (h + l_ - 7 * m + 114) // 31
    return date(y, month, (h + l_ - 7 * m + 114) % 31 + 1)


def _weekday_back(d):
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


def next_month_end(scan):
    """24.19: the last day from Monday to Friday of the calendar month after the scan day's month; when that day is
    Good Friday or the last Monday of May (Memorial Day), the day from Monday to Friday before it"""
    d = date.fromisoformat(scan)
    y, m = (d.year + (d.month == 12), d.month % 12 + 1)
    y2, m2 = (y + (m == 12), m % 12 + 1)
    day = _weekday_back(date(y2, m2, 1) - timedelta(days=1))
    good_friday = easter(y) - timedelta(days=2)
    memorial = day if (m == 5 and day.weekday() == 0) else None
    if day == good_friday or day == memorial:
        day = _weekday_back(day - timedelta(days=1))
    return day.isoformat()


def in_time(scan, sealed_at):
    """24.7: part 1 is sealed before the next month-end scan day"""
    return sealed_at[:10] < next_month_end(scan)


def late(scan, sealed_at):
    """24.7: sealed more than 10 days after the scan day"""
    return date.fromisoformat(sealed_at[:10]) > date.fromisoformat(scan) + timedelta(days=LATE_DAYS)


# ------------------------------------------------------------------------------------------------- the ledger
class LedgerError(Exception):
    pass


class Ledger:
    def __init__(self, root, desk, password, old=(), salt=SALT):
        self.root, self.desk = root, desk
        self.password = password or ""
        self.old = [o for o in old if o and o != self.password]
        self.salt = salt
        self._sealers = {}

    # -- paths
    def dpath(self, *p):
        return os.path.join(self.root, self.desk, *p)

    def part_dir(self, scan, part):
        return self.dpath(scan, part)

    # -- sealing
    def _sealer(self, pw):
        from qs.portal import Sealer
        if not pw:
            raise LedgerError("no site password: nothing is sealed")
        if pw not in self._sealers:                      # the key is derived once per password (PBKDF2 is slow)
            self._sealers[pw] = Sealer(pw, self.salt)
        return self._sealers[pw]

    def seal(self, obj):
        return self._sealer(self.password).seal(obj)

    def open_bytes(self, blob):
        for pw in [self.password] + self.old:
            try:
                return self._sealer(pw).open(blob)
            except Exception:  # noqa: BLE001 - not this password
                continue
        raise LedgerError("no password opens a sealed file")

    # -- manifests and the chain
    def manifests(self):
        """[(seq, relative path, manifest)] of the desk, in seq order"""
        out = []
        base = self.dpath()
        if not os.path.isdir(base):
            return out
        for dp, _dn, fn in os.walk(base):
            if MAN in fn:
                p = os.path.join(dp, MAN)
                with open(p, encoding="utf-8") as f:
                    m = json.load(f)
                out.append((m.get("seq"), os.path.relpath(p, self.root), m))
        out.sort(key=lambda x: x[0])
        return out

    def head(self):
        ms = self.manifests()
        if not ms:
            return 0, None
        seq, rel, _m = ms[-1]
        return seq, sha_file(os.path.join(self.root, rel))

    def write_part(self, rel_dir, sealed, clear, lines, code_shas, registry_sha, changes_sha, scan, run=None,
                   sealed_at=None):
        """write one part: sealed {name: obj} -> <name>.seal, clear {name: obj} -> <name>.json (counts only),
        then manifest.json with the hashes and the chain. Refuses when the folder exists."""
        d = os.path.join(self.root, self.desk, rel_dir)
        if os.path.exists(d):
            raise LedgerError("refused: %s exists already in the ledger" % os.path.relpath(d, self.root))
        blobs = {}
        for name, obj in sealed.items():
            blobs[name + ".seal"] = self.seal(obj)
        for name, obj in clear.items():
            blobs[name + ".json"] = json.dumps(obj, sort_keys=True, indent=1).encode("utf-8")
        seq, prev = self.head()
        man = {"seq": seq + 1, "prev": prev, "desk": self.desk, "part": rel_dir, "scan": scan,
               "sealed_at": sealed_at or now_utc(), "run": run, "ledger": VERSION,
               "files": {n: sha_bytes(b) for n, b in sorted(blobs.items())}, "code": code_shas,
               "registry_sha256": registry_sha, "changes_sha256": changes_sha}
        man.update(lines)
        os.makedirs(d)
        for n, b in blobs.items():
            with open(os.path.join(d, n), "wb") as f:
                f.write(b)
        with open(os.path.join(d, MAN), "w", encoding="utf-8") as f:
            json.dump(man, f, sort_keys=True, indent=1)
        return man

    def has(self, scan, part="part1"):
        return os.path.exists(os.path.join(self.part_dir(scan, part), MAN))

    def manifest(self, scan, part="part1"):
        with open(os.path.join(self.part_dir(scan, part), MAN), encoding="utf-8") as f:
            return json.load(f)

    def read(self, scan, part, name):
        """a sealed file of a part; the newest copy written under a later password is preferred (24.10)"""
        return self.read_with_path(scan, part, name)[0]

    def read_with_path(self, scan, part, name):
        """(content, path relative to the desk folder of the copy that was read): newest password copy first"""
        rel = os.path.join(scan, part, name + ".seal")
        base = self.dpath()
        cands = [os.path.join(r, rel) for r in sorted((x for x in os.listdir(base) if x.startswith("rekey-")),
                                                       reverse=True)] + [rel]
        for r in cands:
            p = os.path.join(base, r)
            if os.path.exists(p):
                try:
                    with open(p, "rb") as f:
                        return self.open_bytes(f.read()), r
                except LedgerError:
                    continue
        raise LedgerError("cannot read %s" % rel)

    def write_try(self, scan, part, check, counts, at, run=None):
        """24.21: a failed try leaves one clear line, outside the scan's folder: the check, its counts, the time, the
        workflow run (one file per try; nothing is ever appended to an existing file)"""
        d = self.dpath("tries", scan)
        os.makedirs(d, exist_ok=True)
        name = "%s_%s_%s.json" % (part, at.replace(":", "").replace("-", ""), run or "local")
        p = os.path.join(d, name)
        if os.path.exists(p):
            raise LedgerError("refused: the try line exists already")
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"part": part, "check": check, "counts": counts, "time": at, "run": run}, f, sort_keys=True)
        return p

    def tries(self, scan, part=None):
        """the clear lines of the earlier failed tries of a scan, oldest first"""
        d = self.dpath("tries", scan)
        if not os.path.isdir(d):
            return []
        out = []
        for n in sorted(os.listdir(d)):
            if part is None or n.startswith(part + "_"):
                with open(os.path.join(d, n), encoding="utf-8") as f:
                    out.append(json.load(f))
        return out

    def scans(self):
        """scan days of the desk that have a part 1 (made or not made)"""
        base = self.dpath()
        if not os.path.isdir(base):
            return []
        return sorted(x for x in os.listdir(base) if len(x) == 10 and x[4] == "-" and self.has(x))

    def made(self, scan):
        return self.has(scan) and self.manifest(scan).get("kind") == "scan"

    def last_made(self, before):
        ms = [s for s in self.scans() if s < before and self.made(s)]
        return ms[-1] if ms else None

    def part2_latest(self, scan):
        """the part 2 written last for the month that ended at the scan day (24.14), or None"""
        d = self.dpath(scan)
        if not os.path.isdir(d):
            return None
        ps = [x for x in os.listdir(d) if (x == "part2" or x.startswith("part2-restated-"))
              and os.path.exists(os.path.join(d, x, MAN))]
        if not ps:
            return None
        return max(ps, key=lambda x: self.manifest(scan, x)["seq"])

    # -- the password change (24.10)
    def rekey(self, new_password, day, run=None, code=None, registry_sha=None, changes_sha=None):
        """every sealed file written again under the new password beside the old one; contents checked equal; the
        manifest pairs each old file with its new one"""
        rel_root = "rekey-%s" % day
        top = self.dpath(rel_root)
        if os.path.exists(top):
            raise LedgerError("refused: %s exists already" % rel_root)
        new = Ledger(self.root, self.desk, new_password, salt=self.salt)
        pairs, blobs = {}, {}
        base = self.dpath()
        for dp, _dn, fn in os.walk(base):
            rel = os.path.relpath(dp, base)
            if rel.startswith("rekey-"):
                continue
            for n in fn:
                if not n.endswith(".seal"):
                    continue
                scan_, part_ = rel.split(os.sep, 1)
                obj, src = self.read_with_path(scan_, part_, n[:-len(".seal")])   # the newest copy that opens
                b = new.seal(obj)
                if new.open_bytes(b) != obj:
                    raise LedgerError("a content changed when sealed again")
                r = os.path.join(rel, n)
                blobs[r] = b
                pairs[src] = os.path.join(rel_root, r)
        seq, prev = self.head()
        man = {"seq": seq + 1, "prev": prev, "desk": self.desk, "part": rel_root, "kind": "rekey", "scan": day,
               "sealed_at": now_utc(), "run": run, "ledger": VERSION, "pairs": pairs,
               "files": {r: sha_bytes(b) for r, b in sorted(blobs.items())}, "code": code,
               "registry_sha256": registry_sha, "changes_sha256": changes_sha}
        for r, b in blobs.items():
            p = os.path.join(top, r)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(b)
        with open(os.path.join(top, MAN), "w", encoding="utf-8") as f:
            json.dump(man, f, sort_keys=True, indent=1)
        return man


# ------------------------------------------------------------------------------------------------- checks
def snapshot(root):
    """{relative path: sha256} of every file under root"""
    out = {}
    for dp, _dn, fn in os.walk(root):
        if ".git" in dp.split(os.sep):
            continue
        for n in fn:
            p = os.path.join(dp, n)
            out[os.path.relpath(p, root)] = sha_file(p)
    return out


def verify_append(before, root):
    """24.10: [paths that changed or went away]; a push is refused when the list is not empty"""
    now = snapshot(root)
    return sorted(p for p, h in before.items() if now.get(p) != h)


def ledger_check(root, desk):
    """the hash chain and the file hashes, without the password. Returns (problems, number of manifests)"""
    L = Ledger(root, desk, "")
    ms = L.manifests()
    probs = []
    prev = None
    for i, (seq, rel, m) in enumerate(ms):
        if seq != i + 1:
            probs.append("%s: seq %s where %d was due" % (rel, seq, i + 1))
        if m.get("prev") != prev:
            probs.append("%s: chain broken (prev does not match the manifest before it)" % rel)
        d = os.path.dirname(os.path.join(root, rel))
        listed = set(m.get("files") or {})
        for n, h in (m.get("files") or {}).items():
            p = os.path.join(d, n)
            if not os.path.exists(p):
                probs.append("%s: file missing: %s" % (rel, n))
            elif sha_file(p) != h:
                probs.append("%s: file changed after sealing: %s" % (rel, n))
        if m.get("kind") != "rekey":
            for n in os.listdir(d):
                if n != MAN and n not in listed and os.path.isfile(os.path.join(d, n)):
                    probs.append("%s: file not in the manifest: %s" % (rel, n))
        prev = sha_file(os.path.join(root, rel))
    return probs, len(ms)

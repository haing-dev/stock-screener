"""Pushes to monitor-record (4.13): pull --rebase first, never forced, two failed pushes = ERROR for that step."""
import subprocess


def _git(d, *a, check=True):
    return subprocess.run(["git", "-C", d] + list(a), capture_output=True, text=True, check=check)


def commit_push(d, message, branch="monitor-record", remote_url=None):
    """Commit every change in the ledger checkout d and push it. -> (ok, info). Never force-pushes."""
    _git(d, "add", "-A")
    if _git(d, "diff", "--cached", "--quiet", check=False).returncode == 0:
        return True, "nothing to commit"
    _git(d, "-c", "user.name=forecast-bot", "-c", "user.email=forecast-bot@users.noreply.github.com", "commit", "-q",
         "-m", message)
    url = remote_url or "origin"
    for attempt in range(2):
        _git(d, "pull", "-q", "--rebase", url, branch, check=False)
        r = _git(d, "push", "-q", url, "HEAD:%s" % branch, check=False)
        if r.returncode == 0:
            return True, "pushed"
    return False, "ERROR: push to %s failed twice" % branch

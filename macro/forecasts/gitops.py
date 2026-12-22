"""Git for the ledger checkout (4.13; check M3). The AI steps only COMMIT locally (commit_local); a separate push step
that alone holds GH_TOKEN pushes (push): pull --rebase first, never forced, two failed pushes = failure. The push URL
is built inside that step from its own token (push_url) and is never printed, logged or written to a file."""
import os
import subprocess

IDENT = ["-c", "user.name=forecast-bot", "-c", "user.email=forecast-bot@users.noreply.github.com"]


def _git(d, *a, check=True):
    return subprocess.run(["git", "-C", d] + list(a), capture_output=True, text=True, check=check)


def push_url(env=None):
    """https URL with the push step's own GH_TOKEN (never logged). None without a token or repository."""
    env = env if env is not None else os.environ
    tok, repo = env.get("GH_TOKEN", ""), env.get("GITHUB_REPOSITORY", "")
    if not tok or not repo:
        return None
    return "https://x-access-token:%s@github.com/%s.git" % (tok, repo)


def commit_local(d, message):
    """Commit every change in the ledger checkout d (no push). -> the commit's subject, or None (nothing to commit)."""
    _git(d, "add", "-A")
    if _git(d, "diff", "--cached", "--quiet", check=False).returncode == 0:
        return None
    _git(d, *IDENT, "commit", "-q", "-m", message)
    return message.split("\n", 1)[0]


def head_subject(d):
    r = _git(d, "log", "-1", "--format=%s", check=False)
    return r.stdout.strip() if r.returncode == 0 else None


def push(d, url, branch="monitor-record"):
    """pull --rebase then push HEAD to branch, twice at most; never forced. -> True / False. Messages carry no URL."""
    for _attempt in range(2):
        r = _git(d, *IDENT, "pull", "-q", "--rebase", url, branch, check=False)
        if r.returncode != 0:
            _git(d, "rebase", "--abort", check=False)
            continue
        if _git(d, "push", "-q", url, "HEAD:%s" % branch, check=False).returncode == 0:
            return True
    return False


def drop_head(d, subject):
    """Remove the local commit whose subject is `subject` when it is HEAD (a cycle commit whose push failed: it must not
    be pushed later by another step). -> True if dropped."""
    if head_subject(d) != subject:
        return False
    _git(d, "reset", "-q", "--hard", "HEAD~1")
    return True


def commit_push(d, message, branch="monitor-record", remote_url=None):
    """Commit and push in one call (kept for tests and hand use; the workflow uses commit_local + push)."""
    if commit_local(d, message) is None:
        return True, "nothing to commit"
    if push(d, remote_url or "origin", branch):
        return True, "pushed"
    return False, "ERROR: push to %s failed twice" % branch

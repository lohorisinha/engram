import subprocess
from pathlib import Path

from engram.state import State

MAX_DIFF_CHARS = 8000
SECRET_SUFFIXES = (".env", ".pem", ".key", ".p12", ".pfx")
SECRET_WORDS = ("secret", "credential", "id_rsa", "id_ed25519")


def git(repo: str, *args: str) -> str:
    result = subprocess.run(
        ["git", "--literal-pathspecs", "-C", repo, *args],
        capture_output=True,
        text=True,
        errors="replace",
        check=True,
    )
    return result.stdout


def has_commits(repo: str) -> bool:
    result = subprocess.run(
        ["git", "-C", repo, "rev-parse", "--verify", "--quiet", "HEAD"],
        capture_output=True,
    )
    return result.returncode == 0


def is_secret(path: str) -> bool:
    parts = Path(path.lower()).parts
    name = parts[-1]
    return (
        name.startswith(".env")
        or name.endswith(SECRET_SUFFIXES)
        or any(word in part for part in parts for word in SECRET_WORDS)
    )


def read_git(state: State) -> State:
    root = git(state["repo_path"], "rev-parse", "--show-toplevel").strip()

    raw = git(root, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all")
    entries = [e for e in raw.split("\0") if e and not is_secret(e[3:])]
    tracked = [e[3:] for e in entries if not e.startswith("??")]

    commits = []
    diff = ""
    committed = has_commits(root)
    if committed:
        commits = git(root, "log", "-10", "--pretty=%h %ar %s").splitlines()
    if tracked:
        base = "HEAD" if committed else "--cached"
        diff = git(root, "diff", base, "--no-renames", "--no-ext-diff", "--no-textconv", "--", *tracked)
    if len(diff) > MAX_DIFF_CHARS:
        diff = diff[:MAX_DIFF_CHARS] + "\n[diff truncated]"

    return {
        "repo_path": root,
        "branch": git(root, "branch", "--show-current").strip() or "(detached HEAD)",
        "commits": commits,
        "changes": entries,
        "diff": diff,
    }
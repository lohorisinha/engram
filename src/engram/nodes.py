import subprocess

from engram.state import State


def git(repo: str, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", repo, *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def read_git(state: State) -> State:
    repo = state["repo_path"]
    branch = git(repo, "branch", "--show-current").strip()
    commits = git(repo, "log", "-10", "--pretty=%h %ar %s").splitlines()
    return {"branch": branch, "commits": commits}
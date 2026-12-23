from typing import TypedDict

class State(TypedDict, total=False):
    repo_path: str
    branch: str
    commits: list[str]
    changes: list[str]
    diff: str
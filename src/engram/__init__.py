import sys

from engram.graph import build_graph


def main() -> None:
    repo = sys.argv[1] if len(sys.argv) > 1 else "."
    result = build_graph().invoke({"repo_path": repo})
    for key, value in result.items():
        print(f"\n== {key} ==")
        print("\n".join(value) if isinstance(value, list) else value)
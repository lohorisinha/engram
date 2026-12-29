from langgraph.graph import END, START, StateGraph
from engram.nodes import read_git
from engram.state import State

def build_graph():
    builder=StateGraph(State)
    builder.add_node("read_git", read_git)
    builder.add_edge(START, "read_git")
    builder.add_edge("read_git", END)
    return builder.compile()
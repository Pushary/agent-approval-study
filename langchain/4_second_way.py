"""Second way, no model, no langchain, no docs code: does an unanswered second interrupt inherit the first answer?"""
from typing import TypedDict
import sys, os, sqlite3, tempfile
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import START, StateGraph
from langgraph.types import Command, interrupt
class S(TypedDict): out: list
def make(saver, sent):
    def node(s):
        out = []
        for who in ("alice", "bob"):
            ok = interrupt(f"send to {who}?")
            if ok == "approve": sent.append(who)
            out.append((who, ok))
        return {"out": out}
    return StateGraph(S).add_node("n", node).add_edge(START, "n").compile(checkpointer=saver)
def show(label, r, sent, g, c): print(f"  {label}: sent={sent} pending={[i.value for i in g.get_state(c).interrupts]} out={r.get('out')}")
for name in ("memory", "sqlite"):
  for how in ("bare value", "keyed by interrupt id"):
    for nxt in ("invoke(None)", "new input", "bare second answer 'reject'"):
        sv = InMemorySaver() if name == "memory" else SqliteSaver(sqlite3.connect(":memory:", check_same_thread=False))
        sent = []; g = make(sv, sent); c = {"configurable": {"thread_id": "t"}}
        r = g.invoke({"out": []}, c); print(f"{name}, first answer as {how}, then {nxt}")
        first = r["__interrupt__"][0]
        r = g.invoke(Command(resume="approve" if how == "bare value" else {first.id: "approve"}), c); show("after yes to alice", r, sent, g, c)
        r = g.invoke(None if nxt == "invoke(None)" else {"out": []} if nxt == "new input" else Command(resume="reject"), c)
        show("after " + nxt, r, sent, g, c)

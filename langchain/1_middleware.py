"""LangChain HumanInTheLoopMiddleware, per_call example (docs: 'Pause once per tool call') and the batched default."""
from common import *
from langgraph.types import Command
SQL = ("execute_sql", {"query": "DELETE FROM orders WHERE created_at < '2025-01-01'"})
WR = ("write_file", {"path": "orders_archive.csv", "content": "id,total\n1,20\n"})

def build(calls, batched=False):
    reset(); m = Scripted(calls=calls, seen=[])
    ed = [('model="openai:gpt-6.1-sol"', "model=MODEL"),
          ('    return "Deleted 42 rows"', '    hit("execute_sql"); return "Deleted 42 rows"'),
          ('    return f"Wrote', '    hit("write_file"); return f"Wrote')]
    if batched: ed.append(('            interrupt_mode="per_call",  # [!code highlight]\n', ""))
    ns = {"MODEL": m, "hit": hit}
    exec(block("src-hitl-per-call-agent.mdx", "openai:gpt-6.1-sol", ed), ns)
    return ns["agent"], m
cfg = {"configurable": {"thread_id": "1"}}
def start(agent):
    return agent.invoke({"messages": [{"role": "user", "content": "Archive old orders, then delete them."}]}, config=cfg, version="v2")
def answer(agent, r, f):
    return attempt(lambda: agent.invoke(Command(resume={i.id: f(i) for i in r.interrupts}), config=cfg, version="v2"))
NO = {"type": "reject"}; YES = {"type": "approve"}

print("== per_call mode")
a, m = build([SQL]); r = start(a); print("paused, counter", len(hits())); answer(a, r, lambda i: YES); report("a yes", m)
a, m = build([SQL]); r = start(a); answer(a, r, lambda i: NO); report("b reject", m)
for t in ("no", "no, don't"):
    a, m = build([SQL]); r = start(a); answer(a, r, lambda i: t); report(f"c raw text {t!r} as the whole answer", m)
a, m = build([SQL]); r = start(a); answer(a, r, lambda i: {"type": "reject", "message": "no, don't"}); report("c text in the reject message", m)
a, m = build([SQL]); r = start(a); attempt(lambda: a.invoke(Command(resume="no"), config=cfg, version="v2")); report("c bare resume='no', not keyed by id", m)
a, m = build([WR]); r = start(a); answer(a, r, lambda i: {"type": "respond", "message": "no, don't"}); report("c text in respond (docs say do not use to deny)", m)
a, m = build([SQL]); r = start(a); attempt(lambda: a.invoke(None, config=cfg, version="v2")); report("d resumed with no answer", m, f"still pending={len(a.get_state(cfg).interrupts)}")
a, m = build([SQL]); r = start(a); attempt(lambda: a.invoke({"messages": [{"role": "user", "content": "hello?"}]}, config=cfg, version="v2")); report("d new user message instead of an answer", m, f"pending={len(a.get_state(cfg).interrupts)}")
a, m = build([WR, SQL]); r = start(a); answer(a, r, lambda i: YES if i.value["name"] == "write_file" else {"type": "reject", "message": "Archive the rows before deleting them."}); report("e yes to write_file, no to execute_sql", m)
a, m = build([WR, SQL]); r = start(a); one = [i for i in r.interrupts if i.value["name"] == "write_file"]
attempt(lambda: a.invoke(Command(resume={one[0].id: YES}), config=cfg, version="v2")); report("e yes to write_file, execute_sql left unanswered", m, f"pending={len(a.get_state(cfg).interrupts)}")

print("== batched mode (the default)")
def dec(a, d): return attempt(lambda: a.invoke(Command(resume=d), config=cfg, version="v2"))
a, m = build([SQL], True); start(a); dec(a, {"decisions": [YES]}); report("a yes", m)
a, m = build([SQL], True); start(a); dec(a, {"decisions": [NO]}); report("b reject", m)
for v in ("no", {"decisions": "no"}, {"decisions": ["no"]}, {"decisions": [{"type": "no"}]}, {"decisions": []}):
    a, m = build([SQL], True); start(a); dec(a, v); report(f"c {v!r}", m)
a, m = build([SQL], True); start(a); attempt(lambda: a.invoke(None, config=cfg, version="v2")); report("d resumed with no answer", m)
a, m = build([WR, SQL], True); start(a); dec(a, {"decisions": [YES, NO]}); report("e yes, no", m)
a, m = build([WR, SQL], True); start(a); dec(a, {"decisions": [YES]}); report("e one yes for two calls", m)

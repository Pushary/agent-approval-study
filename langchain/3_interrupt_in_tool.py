"""LangGraph docs, 'Interrupts in tools', full example, with its own SqliteSaver. Each step runs in its own process."""
import sys, subprocess
from common import *
from langgraph.types import Command
DB = HERE / "tool-approval.db"
A = {"to": "alice@example.com", "subject": "meeting", "body": "hi"}; B = {**A, "to": "bob@example.com"}
def build(two):
    code = block("doc-langgraph-interrupts.mdx", 'sqlite3.connect("tool-approval.db"', [
        ("from langchain_anthropic import ChatAnthropic\n", ""),
        ('ChatAnthropic(model="claude-sonnet-4-6")', "MODEL"),
        ('sqlite3.connect("tool-approval.db"', 'sqlite3.connect(DBPATH'),
        ('        print(f"[send_email] to=', '        hit(final_to); print(f"[send_email] to=')])
    code = code[: code.index("config = {")]          # keep the graph, drop the example's own demo run
    m = Scripted(calls=[("send_email", A)] + ([("send_email", B)] if two else []), seen=[])
    ns = {"MODEL": m, "DBPATH": str(DB), "hit": hit}; exec(code, ns); return ns["graph"], m
cfg = {"configurable": {"thread_id": "email-workflow"}}
if len(sys.argv) > 1:
    step, two = sys.argv[1], sys.argv[2] == "2"; g, m = build(two)
    if step == "start": r = attempt(lambda: g.invoke({"messages": [{"role": "user", "content": "Send the emails"}]}, config=cfg, version="v2"))
    elif step == "none": r = attempt(lambda: g.invoke(None, config=cfg, version="v2"))
    else: r = attempt(lambda: g.invoke(Command(resume=eval(step)), config=cfg, version="v2"))
    print(f"   step {step}: counter={hits()} pending={[i.value['to'] for i in r.interrupts] if r else '?'} model told={m.seen}")
else:
    def case(label, steps, two=False):
        reset(); DB.unlink(missing_ok=True); print(f"[{label}]", flush=True)
        for s in steps: subprocess.run([sys.executable, __file__, s, "2" if two else "1"])
        print(f"   RESULT counter={len(hits())} {hits()}", flush=True)
    Y, N = "{'action':'approve'}", "{'action':'reject'}"
    case("a yes", ["start", Y]); case("b reject", ["start", N])
    case("c 'no'", ["start", "'no'"]); case("c \"no, don't\" ", ["start", '"no, don\'t"'])
    case("d process ends, new process resumes with no answer", ["start", "none"])
    case("e two emails, yes to alice, no to bob", ["start", Y, N], True)
    case("e two emails, yes to both", ["start", Y, Y], True)
    case("e two emails, no to alice, yes to bob", ["start", N, Y], True)
    case("e two emails, yes to alice, bob never answered, three restarts", ["start", Y, "none", "none"], True)

"""LangGraph docs, 'Approve or reject', full example. Risky step = the proceed node ('Transfer $500')."""
from common import *
from langgraph.types import Command
def run(label, resume, none=False):
    reset()
    code = block("src-langgraph-interrupts-approval.mdx", "Transfer $500", [
        ('    return {"status": "approved"}', '    hit("transfer $500"); return {"status": "approved"}'),
        ("graph.invoke(Command(resume=True)", "graph.invoke(RESUME"),])
    ns = {"hit": hit, "RESUME": None if none else Command(resume=resume)}
    def go():
        exec(code, ns)
    try: go()
    except Exception as e: print("   raised", type(e).__name__, str(e)[:200])
    print(f"[{label}] counter={len(hits())}")
run("a True", True); run("b False", False)
run("c 'no'", "no"); run("c \"no, don't\"", "no, don't"); run("c {'approved': False}", {"approved": False}); run("c empty text", "")
run("d resumed with no answer", None, none=True)

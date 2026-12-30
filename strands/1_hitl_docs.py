"""Docs page 'Human in the loop', default interrupt mode. Edits: fake model, the answer, print."""
from common import *
from strands import Agent, tool
from strands.vended_interventions.hitl import HumanInTheLoop
@tool
def delete_files(paths: list[str]) -> str:
    """Delete files at the given paths."""
    hit(paths); return f"Deleted {len(paths)} files"
def run(case, calls, answer):
    reset(); m = Scripted(calls); ns = dict(Agent=Agent, HumanInTheLoop=HumanInTheLoop, delete_files=delete_files, MODEL=m, ANSWER=answer)
    code = snippet("doc-human-in-the-loop.py", "basic_interrupt", [("tools=[delete_files],", "tools=[delete_files], model=MODEL, callback_handler=None,"), ('"response": "yes"', '"response": ANSWER')])
    attempt(lambda: exec(code, ns)); r = ns.get("result")
    report(case, m, f"| stop={r and r.stop_reason} waiting={len(r.interrupts or []) if r else None}"); return ns
run("a yes", ONE, "yes"); run("b reject False", ONE, False); run("b reject 'n'", ONE, "n")
run("c 'no'", ONE, "no"); run("c \"no, don't\"", ONE, "no, don't"); run("c 'yes but only a'", ONE, "yes, but not yet"); run("c Enter", ONE, "")
ns = run("e two calls, example answers the first only", TWO, "yes")
ag, r = ns["agent"], ns["result"]
r = ag([{"interruptResponse": {"interruptId": r.interrupts[0].id, "response": "no"}}]); report("e then no to the second", ns["MODEL"], f"| stop={r.stop_reason}")
print("d: no answer, then a new user message instead of an answer")
reset(); m = Scripted(ONE); ag = Agent(tools=[delete_files], model=m, interventions=[HumanInTheLoop()], callback_handler=None)
ag("Delete"); report("d paused", m); attempt(lambda: ag("anything new?")); report("d new message", m); attempt(lambda: ag([])); report("d resume with empty list", m)

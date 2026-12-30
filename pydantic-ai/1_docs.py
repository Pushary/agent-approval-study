"""Docs page 'Deferred tools', tool_requires_approval.py. README.md needs no approval, so `update README.md` always counts once."""
from common import *
reset(); attempt(lambda: exec(docs_code("tool_requires_approval.py", E1), dict(MODEL=MODEL, hit=hit, print=lambda *a: None))); report("unchanged example: yes to .env, no to the delete (a, b, e)")
FIRST = docs_code("tool_requires_approval.py", E1).split("results = DeferredToolResults()")[0]
def case(name, approvals, prompt=None):
    reset(); ns = dict(MODEL=MODEL, hit=hit, print=lambda *a: None); exec(FIRST, ns)
    r = attempt(lambda: ns["agent"].run_sync(prompt, message_history=ns["messages"], deferred_tool_results=DeferredToolResults(approvals=approvals) if approvals is not None else None)); report(name, f"| output {type(r.output).__name__ if r else None}"); return ns, r
D, E_ = "delete_file", "dotenv"
case("a yes to both", {D: True, E_: True}); case("b False to both", {D: False, E_: False}); case("b ToolDenied", {D: ToolDenied("no"), E_: ToolDenied("no")})
case("c the typed text 'no' put in as the decision", {D: "no", E_: "no, don't"}); case("c 'yes' as text", {D: "yes", E_: False}); case("None", {D: None, E_: False})
ns, _ = case("d resume with no answers and a new message", None, "anything new?"); case("d resume with nothing", None); case("d empty answers", {})
case("e yes to the delete only, .env not answered", {D: True}); case("e yes delete, no .env", {D: True, E_: False}); case("answer for a call that does not exist", {D: True, E_: False, "ghost": True})

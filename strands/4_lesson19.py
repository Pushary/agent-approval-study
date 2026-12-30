"""samples lesson 19. Edits: a scripted model passed to build_agent. Raw SDK assembly (STRANDS_IMPLEMENTATION=sdk, the lesson's own switch)."""
from common import *
import types, importlib.util
os.environ["STRANDS_IMPLEMENTATION"] = "sdk"
def load(n, f):
    s = importlib.util.spec_from_file_location(n, HERE / f); mod = importlib.util.module_from_spec(s); sys.modules[n] = mod; s.loader.exec_module(mod); return mod
ws = types.ModuleType("workshop_support"); ws.lookup_order = lambda o: {"status": "late"}
def csc(o, r): hit(f"{o}: {r}"); return {"case": "C1"}
ws.create_support_case = csc; sys.modules["workshop_support"] = ws
load("agent_factory", "orig_agent_factory.py"); load("agent_tools", "orig_agent_tools.py")
C = [("create_support_case", {"order_id": "ORD-123", "reason": "late package"})]; D = C + [("create_support_case", {"order_id": "ORD-123", "reason": "refund 900 dollars"})]
def run(case, calls, answers):
    reset(); m = Scripted(calls); it = iter(answers); asked = []
    def fake_input(p): asked.append(p); return next(it)
    code = edit((HERE / "orig_19_require_approval.py").read_text(), [("agent = build_agent(\n", "agent = build_agent(\n    model=MODEL,\n")])
    attempt(lambda: exec(code, dict(MODEL=m, input=fake_input, __name__="x"))); report(case, m, f"| asked {len(asked)}: {asked}")
run("a y", C, ["y"]); run("b n", C, ["n"]); run("c no", C, ["no"]); run("c no, don't", C, ["no, don't"]); run("c Enter", C, [""])
run("e two cases, one y", D, ["y", "n"]); run("e two cases, one n", D, ["n", "y"])

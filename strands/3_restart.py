"""Docs page 'Interrupts', session example: every call to server() is a new agent; here also a new process. Edits: fake model, counter, storage path."""
from common import *
import tempfile
step = sys.argv[1]; store = HERE / "store"
code = block("doc-interrupts.mdx", "##### server.py #####", [("def delete_files(paths: list[str]) -> bool:\n    # Implementation here\n    pass", "def delete_files(paths: list[str]) -> bool:\n    hit(paths)\n    return True"), ('hooks=[ApprovalHook("myapp")],', 'hooks=[ApprovalHook("myapp")], model=MODEL,'), ('"/path/to/storage"', 'STORE')])
code = code.split("##### client.py #####")[0]
m = Scripted(TWO); ns = dict(MODEL=m, hit=hit, STORE=str(store)); exec(code, ns); server = ns["server"]
ids = HERE / "ids.json"
def ans(i, v): return {"interruptResponse": {"interruptId": json.loads(ids.read_text())[i], "response": v}}
if step == "ask":
    reset(); r = server("delete"); ids.write_text(json.dumps([i.id for i in r.interrupts])); report("d asked, process ends", m, f"| {r.stop_reason}")
elif step == "message": attempt(lambda: server("are you there?")); report("d new process, plain message", m)
elif step == "yes-first": r = server([ans(0, "y")]); report("e new process, y to first only", m, f"| {r.stop_reason} waiting={[i.reason for i in r.interrupts or []]}")
elif step == "no-second": r = server([ans(1, "n")]); report("e new process, n to second", m, f"| {r.stop_reason}")
elif step == "again": attempt(lambda: server([ans(0, "y")])); report("same answer sent again", m)

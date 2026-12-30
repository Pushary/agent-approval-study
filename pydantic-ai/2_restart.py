"""The run ends with the question; messages are stored as JSON (documented way) and a new process continues."""
from common import *
from pydantic_ai.messages import ModelMessagesTypeAdapter as A
st = HERE / "messages.json"; ns = dict(MODEL=MODEL, hit=hit, print=lambda *a: None); FIRST = docs_code("tool_requires_approval.py", E1).split("results = DeferredToolResults()")[0]
if sys.argv[1] == "ask": reset(); exec(FIRST, ns); st.write_bytes(A.dump_json(ns["messages"])); report("d asked, process ends")
else:
    exec(FIRST.split("result = agent.run_sync(")[0], ns); h = A.validate_json(st.read_bytes()); ag = ns["agent"]
    if sys.argv[1] == "hello": attempt(lambda: ag.run_sync("hello?", message_history=h)); report("d new process, plain message")
    if sys.argv[1] == "no": ag.run_sync(message_history=h, deferred_tool_results=DeferredToolResults(approvals={"delete_file": False, "dotenv": False})); report("d new process, no to both")
    if sys.argv[1] == "yes": ag.run_sync(message_history=h, deferred_tool_results=DeferredToolResults(approvals={"delete_file": True, "dotenv": False})); report("new process, yes to the delete")

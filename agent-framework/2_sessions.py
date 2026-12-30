"""function_tool_with_approval_and_sessions.py. Edits: fake client, counter. Then the same agent and session driven by hand for d and e, also in a new process."""
from common import *
ED = [("client=FoundryChatClient(credential=AzureCliCredential())", "client=CLIENT", 2), ("    print(f\">>> EXECUTING", "    hit(event_name)\n    print(f\">>> EXECUTING", 1)]
C1 = [("add_to_calendar", {"event_name": "one", "date": "d"})]; C2 = C1 + [("add_to_calendar", {"event_name": "two", "date": "d"})]
from agent_framework import Agent, AgentSession
st = HERE / "session.json"
def mk(calls): f = Fake(calls); g = load("orig_function_tool_with_approval_and_sessions.py", ED, CLIENT=f); return f, g, Agent(client=f, name="CalendarAgent", tools=[g["add_to_calendar"]])
def R(q, ok): return Message("user", [q.to_function_approval_response(approved=ok)])
async def main(step):
    if step == "all":
        for calls, n in ((C1, "one call"), (C2, "two calls")):
            for fn in ("approval_example", "rejection_example"):
                reset(); f, g, _ = mk(calls); await attempt(g[fn]()); report(f"unchanged {fn}, {n}", f)
        reset(); f, g, a = mk(C2); s = a.create_session(); r = await a.run("add", session=s); q = r.user_input_requests
        r = await a.run(R(q[0], True), session=s); report("e yes to the first only", f, f"| still asking {len(r.user_input_requests)}"); q2 = r.user_input_requests
        r = await a.run("hello", session=s); report("e then a plain message", f, f"| still asking {len(r.user_input_requests)}")
        r = await attempt(a.run(R(q[1], False), session=s)); report("e then no to the second", f)
        reset(); f, g, a = mk(C1); s = a.create_session(); r = await a.run("add", session=s); q = r.user_input_requests[0]
        await attempt(a.run("hello, no don't", session=s)); report("c/d plain text instead of an answer", f); await attempt(a.run(R(q, True), session=s)); report("d late yes", f); await attempt(a.run(R(q, True), session=s)); report("same yes sent again", f)
        reset(); f, g, a = mk(C1); s = a.create_session(); r = await a.run("add", session=s); q = r.user_input_requests[0]; await attempt(a.run(R(q, False), session=s)); await attempt(a.run(R(q, True), session=s)); report("no, then a late yes", f)
        for v in ("no", "false"):
            reset(); f, g, a = mk(C1); s = a.create_session(); r = await a.run("add", session=s); await attempt(a.run(R(r.user_input_requests[0], v), session=s)); report(f"extra: approved={v!r} (a string, against the type)", f)
    if step == "ask": reset(); f, g, a = mk(C1); s = a.create_session(); r = await a.run("add", session=s); st.write_text(json.dumps({"s": s.to_dict(), "q": r.user_input_requests[0].to_dict()})); report("d asked, process ends", f)
    if step in ("hello", "no", "yes"):
        f, g, a = mk(C1); d = json.loads(st.read_text()); s = AgentSession.from_dict(d["s"]); q = Content.from_dict(d["q"])
        r = await attempt(a.run("hello" if step == "hello" else R(q, step == "yes"), session=s)); report(f"d new process, {step}", f)
asyncio.run(main(sys.argv[1]))

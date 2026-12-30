"""adk-python sample human_tool_confirmation (linked from the docs as the complete example). Edits: SAMPLE in common.py."""
from common import *
from google.adk.runners import InMemoryRunner
async def case(name, calls, *steps, docs=False):
    reset(); m = Scripted(calls=calls, seen=[]); ns = sample(m)
    if docs:
        t = (HERE / "doc-confirmation.md").read_text(); i = t.index("    def request_time_off(days: int, tool_context"); code = textwrap.dedent(t[i:t.index("    ```", i)])
        code = edit(code, [("    return {\n        'status': 'ok',", "    hit(f'time off {approved_days}')\n    return {\n        'status': 'ok',")]); ns2 = dict(ToolContext=ns["ToolContext"], hit=hit); exec(code, ns2)
        ns["root_agent"].tools = [ns2["request_time_off"]]
    r = InMemoryRunner(app=ns["app"]); s = await r.session_service.create_session(app_name=r.app_name, user_id="u")
    asks = await drive(r, s.id, text("please do it")); print(f"  asked {len(asks)}: {[a.args.get('toolConfirmation') for a in asks][:1]}")
    for st in steps:
        await attempt(drive(r, s.id, text(st) if isinstance(st, str) else answer(*[(asks[i].id, v) for i, v in st.items()]))); report(f"{name} after {st}", m)
Y, N = {"confirmed": True}, {"confirmed": False}
async def main():
    await case("a", R1, {0: Y}); await case("b", R1, {0: N}); await case("b empty response", R1, {0: {}})
    await case("b confirmed 'no' as a string", R1, {0: {"confirmed": "no"}})
    await case("c plain chat text", R1, "no", "no, don't", "yes"); await case("d never answered, late yes", R1, "anything new?", {0: Y}, {0: Y})
    await case("d late no then yes", R1, {0: N}, {0: Y})
    await case("e yes to one, other not answered", R2, {0: Y}, "please" if 0 else "hello", {1: N}); await case("e yes and no together", R2, {0: Y, 1: N}); await case("e no and yes together", R2, {0: N, 1: Y})
    await case("days a", OFF, {0: {"confirmed": True, "payload": {"approved_days": 5}}}); await case("days b", OFF, {0: {"confirmed": False, "payload": {"approved_days": 5}}})
    print("--- request_time_off as printed on the docs page (it never reads `confirmed`)")
    await case("docs a", OFF, {0: {"confirmed": True, "payload": {"approved_days": 5}}}, docs=True); await case("docs b", OFF, {0: {"confirmed": False, "payload": {"approved_days": 5}}}, docs=True); await case("docs b, default payload left as is", OFF, {0: {"confirmed": False, "payload": {"approved_days": 0}}}, docs=True); await case("docs b, no payload", OFF, {0: N}, docs=True); await case("docs yes without payload", OFF, {0: Y}, docs=True)
asyncio.run(main())

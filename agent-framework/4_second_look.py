"""Second way: (1) the checkpoint sample with the real input() and stdin; (2) every message the model gets when a yes comes after a plain message."""
import builtins, runpy
from common import *
if sys.argv[1] == "stdin":
    os.environ.update(FOUNDRY_PROJECT_ENDPOINT="x", FOUNDRY_MODEL="x"); src = (HERE / "orig_checkpoint_with_human_in_the_loop.py").read_text(); block = src[src.index("        client=FoundryChatClient("):src.index('        instructions="Write concise')]
    reset(); f = Fake(texts=["draft 1", "draft 2"]); g = load("orig_checkpoint_with_human_in_the_loop.py", [(block, "        client=CLIENT,\n", 1), ("            await ctx.yield_output(original_request.draft)", "            hit('released: ' + original_request.draft); await ctx.yield_output(original_request.draft)", 1)], CLIENT=f); g["TEMP_DIR"] = HERE / "cp"; g["TEMP_DIR"].mkdir(exist_ok=True)
    asyncio.run(attempt(g["main"]())); print(); report("stdin " + sys.argv[2], f)
else:
    from agent_framework import Agent, tool
    @tool(approval_mode="always_require")
    def add_to_calendar(event_name: str) -> str: hit(event_name); return "Added"
    class Log(Fake):
        def _next(self, ms):
            print("  model gets:", [(m.role, [c.type if c.type != "text" else c.text for c in m.contents]) for m in ms]); return [Content.from_text("hi")] if len(ms) > 1 else super()._next(ms)
    async def main():
        reset(); a = Agent(client=Log([("add_to_calendar", {"event_name": "one"})]), tools=[add_to_calendar]); s = a.create_session(); q = (await a.run("add", session=s)).user_input_requests[0]
        await a.run("what is the time?", session=s); r = await a.run(Message("user", [q.to_function_approval_response(approved=True)]), session=s); print("late yes: counter", hits(), "text", r.text)
    asyncio.run(main())

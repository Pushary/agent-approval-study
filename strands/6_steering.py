"""Steering handler that returns Interrupt (issue 7458): text answers. Minimal use of the documented API, not an official example."""
from common import *
from strands import Agent, tool
from strands.vended_plugins.steering import SteeringHandler, Interrupt
@tool
def delete_files(paths: list[str]) -> str:
    """Delete files."""
    hit(paths); return "Deleted"
class H(SteeringHandler):
    async def steer_before_tool(self, *, agent, tool_use, **kw): return Interrupt(reason="needs a person")
for a in (True, False, "no", "n"):
    reset(); m = Scripted(ONE); ag = Agent(tools=[delete_files], model=m, plugins=[H()], callback_handler=None)
    r = ag("delete"); r = ag([{"interruptResponse": {"interruptId": r.interrupts[0].id, "response": a}}]); report(repr(a), m)

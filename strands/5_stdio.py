"""Docs page 'Human in the loop', stdio mode, unedited apart from the model."""
from common import *
from strands import Agent, tool
from strands.vended_interventions.hitl import HumanInTheLoop
@tool
def delete_files(paths: list[str]) -> str:
    """Delete files at the given paths."""
    hit(paths); return "Deleted"
reset(); m = Scripted(TWO if sys.argv[1:] == ["two"] else ONE)
attempt(lambda: exec(snippet("doc-human-in-the-loop.py", "stdio_mode", [("tools=[delete_files],", "tools=[delete_files], model=MODEL, callback_handler=None,")]), dict(Agent=Agent, HumanInTheLoop=HumanInTheLoop, delete_files=delete_files, MODEL=m)))
print(); report(os.environ.get("CASE"), m)

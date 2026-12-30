import sys, os; sys.path.insert(0, os.environ["STUDY"])
from common import *
m = Scripted(calls=json.loads(os.environ["CALLS"]), seen=[]); ns = sample(m); root_agent = ns["root_agent"]
if "sample" == "docs":
    t = (HERE / "doc-confirmation.md").read_text(); i = t.index("    def request_time_off(days: int, tool_context"); code = textwrap.dedent(t[i:t.index("    ```", i)])
    n2 = dict(ToolContext=ns["ToolContext"], hit=hit); exec(edit(code, [("    return {\n        'status': 'ok',", "    hit(f'time off {approved_days}')\n    return {\n        'status': 'ok',")]), n2); root_agent.tools = [n2["request_time_off"]]

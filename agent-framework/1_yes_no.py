"""function_tool_with_approval.py (the y/n sample). Edits: fake client, counter in the approval tool."""
from common import *
import io, contextlib
ED = [("client = OpenAIChatClient()", "client = CLIENT", 1), ('    """Get the current weather for a given location."""\n    # Simulate weather data\n    return (\n', '    """Get the current weather for a given location."""\n    hit(location)\n    return (\n', 1)]
D = lambda *c: [("get_weather_detail", {"location": x}) for x in c]
async def case(name, calls, answers, stream=False):
    reset(); f = Fake(calls); i = typed(*answers); g = load("orig_function_tool_with_approval.py", ED, CLIENT=f, input=i)
    with contextlib.redirect_stdout(io.StringIO()): await g["run_weather_agent_with_approval"](stream=stream)
    report(name, f, f"| asked {len(i.asked)}")
async def main():
    for s in (False, True):
        print("--- streaming" if s else "--- not streaming")
        await case("a y", D("Seattle"), ["y"], s); await case("a 'yes' in full", D("Seattle"), ["yes"], s); await case("b n", D("Seattle"), ["n"], s); await case("c no", D("Seattle"), ["no"], s); await case("c no, don't", D("Seattle"), ["no, don't"], s); await case("c Enter", D("Seattle"), [""], s)
        await case("e y then n", D("Seattle", "Paris"), ["y", "n"], s); await case("e n then y", D("Seattle", "Paris"), ["n", "y"], s)
asyncio.run(main())

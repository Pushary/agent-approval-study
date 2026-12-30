"""checkpoint_with_human_in_the_loop.py. Edits: fake client, counter where the approved draft leaves the workflow, Enter at the final checkpoint menu."""
from common import *
import io, contextlib, re
os.environ.update(FOUNDRY_PROJECT_ENDPOINT="x", FOUNDRY_MODEL="x")
src = (HERE / "orig_checkpoint_with_human_in_the_loop.py").read_text(); block = src[src.index("        client=FoundryChatClient("):src.index('        instructions="Write concise')]
ED = [(block, "        client=CLIENT,\n", 1), ("            await ctx.yield_output(original_request.draft)", "            hit('released: ' + original_request.draft); await ctx.yield_output(original_request.draft)", 1)]
async def case(name, *answers):
    reset(); f = Fake(texts=["draft 1", "draft 2", "draft 3"]); i = typed(*answers); g = load("orig_checkpoint_with_human_in_the_loop.py", ED, CLIENT=f, input=i); g["TEMP_DIR"] = HERE / "cp"; g["TEMP_DIR"].mkdir(exist_ok=True)
    o = io.StringIO()
    try:
        with contextlib.redirect_stdout(o): await g["main"]()
        end = [l for l in o.getvalue().splitlines() if "completed with" in l]
    except BaseException as e: end = f"{type(e).__name__} {e}"
    report(name, f, f"| asked {len(i.asked)}: {i.asked[0]!r} | end: {end}")
async def main():
    await case("a approve", "approve", ""); await case("b exit", "exit"); await case("c Enter", "", ""); await case("c no, then exit", "no", "exit"); await case("c no, don't, then exit", "no, don't", "exit"); await case("c 'do not approve', then exit", "do not approve", "exit"); await case("c no, then Enter", "no", "", "")
asyncio.run(main())

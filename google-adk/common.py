"""Shared helpers: load the official sample file with listed edits, script a fake model, count in a file."""
import asyncio, json, os, re, sys, textwrap, types as T, warnings, logging
from pathlib import Path
warnings.filterwarnings("ignore"); logging.disable(logging.WARNING)
from google.adk.models import BaseLlm, LlmResponse
from google.genai import types
HERE = Path(os.environ.get("STUDY", Path(__file__).parent)); COUNTER = HERE / f"counter-{os.environ.get('CASE','x')}.txt"
def reset(): COUNTER.write_text("")
def hit(w):
    with COUNTER.open("a") as f: f.write(str(w) + "\n")
def hits(): return COUNTER.read_text().splitlines() if COUNTER.exists() else []
def edit(code, edits):
    for old, new in edits:
        assert code.count(old) == 1, (code.count(old), old); code = code.replace(old, new)
    return code
class Scripted(BaseLlm):
    """Asks for `calls` when the last user text starts with 'please', else says done. Records tool results it was shown."""
    model: str = "scripted"; calls: list = []; seen: list = []
    async def generate_content_async(self, req, stream=False):
        last = req.contents[-1]; fr = [p.function_response for p in last.parts if p.function_response]; tx = " ".join(p.text or "" for p in last.parts)
        if fr: self.seen.append([(f.name, f.response) for f in fr]); parts = [types.Part(text="done")]
        elif tx.lower().startswith("please"): parts = [types.Part(function_call=types.FunctionCall(name=n, args=a)) for n, a in self.calls]
        else: self.seen.append(f"text {tx!r}"); parts = [types.Part(text="ok")]
        yield LlmResponse(content=types.Content(role="model", parts=parts))
SAMPLE = [("  return {'status': 'ok'}", "  hit(f'reimburse {amount}'); return {'status': 'ok'}"),
          ("  return {\n      'status': 'ok',\n      'approved_days': approved_days,\n  }", "  hit(f'time off {approved_days}'); return {\n      'status': 'ok',\n      'approved_days': approved_days,\n  }"),
          ("    name='time_off_agent',", "    name='time_off_agent', model=MODEL,")]
def sample(model):
    ns = dict(MODEL=model, hit=hit, __name__="sample"); exec(edit((HERE / "orig_human_tool_confirmation.py").read_text(), SAMPLE), ns); return ns
R1 = [("reimburse", {"amount": 5000})]; R2 = R1 + [("reimburse", {"amount": 9000})]; OFF = [("request_time_off", {"days": 5})]
def answer(*pairs): return types.Content(role="user", parts=[types.Part(function_response=types.FunctionResponse(id=i, name="adk_request_confirmation", response=r)) for i, r in pairs])
def text(t): return types.Content(role="user", parts=[types.Part(text=t)])
async def drive(runner, sid, msg):
    asks = []
    async for e in runner.run_async(user_id="u", session_id=sid, new_message=msg):
        asks += [c for c in e.get_function_calls() if c.name == "adk_request_confirmation"]
    return asks
def report(c, m, x=""): print(f"[{c}] counter={len(hits())} {hits()} | model told: {m.seen} {x}", flush=True)
async def attempt(co):
    try: return await co
    except Exception as e: print("   raised", type(e).__name__ + ":", str(e)[:200].replace("\n", " "))

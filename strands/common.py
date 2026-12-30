"""Shared helpers: pull code out of the saved official file, apply listed edits, script a fake model, count in a file."""
import json, os, re, sys, textwrap
from pathlib import Path
from strands.models import Model
HERE = Path(__file__).parent
COUNTER = HERE / f"counter-{os.environ.get('CASE','x')}.txt"
def reset(): COUNTER.write_text("")
def hit(w):
    with COUNTER.open("a") as f: f.write(str(w) + "\n")
def hits(): return COUNTER.read_text().splitlines() if COUNTER.exists() else []
def edit(code, edits):
    for old, new in edits:
        assert code.count(old) == 1, (code.count(old), old)
        code = code.replace(old, new)
    return code
def block(file, needle, edits):
    for m in re.finditer(r"^( *)```python[^\n]*\n(.*?)^\1```", (HERE / file).read_text(), re.S | re.M):
        code = textwrap.dedent(m.group(2))
        if needle in code: return edit(code, edits)
    raise SystemExit("block not found")
def snippet(file, name, edits):
    m = re.search(rf"--8<-- \[start:{name}\]\n(.*?)\n *# --8<-- \[end:{name}\]", (HERE / file).read_text(), re.S)
    return edit(textwrap.dedent(m.group(1)), edits)
class Scripted(Model):
    """Asks for `calls` once per user text, then says done. Records the tool results it was shown."""
    def __init__(self, calls): self.calls, self.seen = calls, []
    def update_config(self, **k): pass
    def get_config(self): return {}
    async def structured_output(self, *a, **k): yield {}
    async def stream(self, messages, *a, **k):
        res = [b["toolResult"] for b in messages[-1]["content"] if "toolResult" in b]
        yield {"messageStart": {"role": "assistant"}}
        if res:
            self.seen.append([(r["status"], r["content"][0].get("text")) for r in res])
            yield {"contentBlockStart": {"start": {}}}
            yield {"contentBlockDelta": {"delta": {"text": "done"}}}
            yield {"contentBlockStop": {}}
            yield {"messageStop": {"stopReason": "end_turn"}}
            return
        for i, (n, a_) in enumerate(self.calls):
            yield {"contentBlockStart": {"start": {"toolUse": {"name": n, "toolUseId": f"t{i}"}}}}
            yield {"contentBlockDelta": {"delta": {"toolUse": {"input": json.dumps(a_)}}}}
            yield {"contentBlockStop": {}}
        yield {"messageStop": {"stopReason": "tool_use"}}
def report(case, model, extra=""): print(f"[{case}] counter={len(hits())} {hits()} | model told: {model.seen} {extra}", flush=True)
def attempt(fn):
    try: return fn()
    except BaseException as e: print("   raised", type(e).__name__ + ":", str(e).replace("\n", " ")[:250])
ONE = [("delete_files", {"paths": ["a.txt"]})]
TWO = ONE + [("delete_files", {"paths": ["b.txt"]})]

"""Shared helpers: pull a code block out of the saved doc page, apply listed edits, script a fake model."""
import os, re, textwrap, uuid
from pathlib import Path
from typing import Any
os.environ["LANGSMITH_TRACING"] = "false"
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage
from langchain_core.outputs import ChatGeneration, ChatResult

HERE = Path(__file__).parent
COUNTER = HERE / "counter.txt"          # a file, so it survives a new process

def reset(): COUNTER.write_text("")
def hit(what): 
    with COUNTER.open("a") as f: f.write(what + "\n")
def hits(): return COUNTER.read_text().splitlines() if COUNTER.exists() else []

def block(file, needle, edits):
    """First fenced python block in `file` that contains `needle`, with exact text edits applied."""
    text = (HERE / file).read_text()
    for m in re.finditer(r"^( *)```python[^\n]*\n(.*?)^\1```", text, re.S | re.M):
        code = textwrap.dedent(m.group(2))
        if needle in code:
            for old, new in edits:
                assert code.count(old) == 1, (code.count(old), old)
                code = code.replace(old, new)
            return code
    raise SystemExit("block not found: " + needle)

class Scripted(BaseChatModel):
    """Asks for the given tool calls once per user message, then says done. Records tool results it was shown."""
    calls: list = []
    seen: list = []
    @property
    def _llm_type(self): return "scripted"
    def bind_tools(self, tools, **kw): return self
    def _generate(self, messages, stop=None, run_manager=None, **kw):
        last = messages[-1]
        if isinstance(last, ToolMessage):
            tail = []
            for m in reversed(messages):
                if not isinstance(m, ToolMessage): break
                tail.insert(0, (m.name, m.status, m.content))
            self.seen.append(tail)
            out = AIMessage("done")
        else:
            out = AIMessage("", tool_calls=[{"name": n, "args": a, "id": f"call_{i}_{uuid.uuid4().hex[:4]}"} for i, (n, a) in enumerate(self.calls)])
        return ChatResult(generations=[ChatGeneration(message=out)])

def report(case, model=None, extra=""):
    print(f"[{case}] counter={len(hits())} {hits()} | model told: {model.seen if model else 'n/a'} {extra}")

def attempt(fn):
    try: return fn()
    except Exception as e:
        print("   raised", type(e).__name__ + ":", str(e).replace("\n", " ")[:260]); return None

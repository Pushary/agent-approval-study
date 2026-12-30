"""Shared helpers: the block 'tool_requires_approval.py' from the docs page, with listed edits, and a fake model."""
import json, os, re, sys
from pathlib import Path
from pydantic_ai import *
from pydantic_ai import Agent
from pydantic_ai.messages import *
from pydantic_ai.models.function import AgentInfo, FunctionModel
HERE = Path(__file__).parent; COUNTER = HERE / f"counter-{os.environ.get('CASE','x')}.txt"
def reset(): COUNTER.write_text("")
def hit(w):
    with COUNTER.open("a") as f: f.write(w + "\n")
def hits(): return COUNTER.read_text().splitlines() if COUNTER.exists() else []
seen = []
def fake(messages, info):
    last = messages[-1]; rets = [p for p in last.parts if isinstance(p, ToolReturnPart)]; users = [p.content for p in last.parts if isinstance(p, UserPromptPart)]
    if rets: seen.append([(p.tool_name, p.content, getattr(p, "outcome", None)) for p in rets])
    if users and str(users[0]).startswith("Delete"):
        return ModelResponse(parts=[ToolCallPart("delete_file", {"path": "__init__.py"}, "delete_file"), ToolCallPart("update_file", {"path": "README.md", "content": "Hello, world!"}, "readme"), ToolCallPart("update_file", {"path": ".env", "content": ""}, "dotenv")])
    if users and not rets: seen.append(f"text {users}")
    return ModelResponse(parts=[TextPart("done")])
MODEL = FunctionModel(fake)
def edit(code, edits):
    for a, b in edits:
        assert code.count(a) == 1, (code.count(a), a); code = code.replace(a, b)
    return code
def docs_code(title, edits):
    return edit(re.search(r'```python \{title="' + title + r'"[^\n]*\n(.*?)\n```', (HERE / "doc-deferred-tools.md").read_text(), re.S).group(1), edits)
E1 = [("Agent('{{ openai:medium }}',", "Agent(MODEL,"), ("    return f'File {path!r} deleted'", "    hit(f'delete {path}'); return f'File {path!r} deleted'"), ("    return f'File {path!r} updated: {content!r}'", "    hit(f'update {path}'); return f'File {path!r} updated: {content!r}'")]
def report(c, x=""): print(f"[{c}] counter={len(hits())} {hits()} | model told: {seen} {x}", flush=True); seen.clear()
def attempt(fn):
    try: return fn()
    except Exception as e: print("   raised", type(e).__name__ + ":", str(e)[:230].replace("\n", " "))

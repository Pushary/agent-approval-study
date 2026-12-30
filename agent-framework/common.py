"""Shared helpers: load the official sample files with listed edits, script a fake chat client, count in a file."""
import asyncio, json, os, sys, types as T, uuid
from pathlib import Path
from agent_framework import BaseChatClient, ChatMiddlewareLayer, ChatResponse, ChatResponseUpdate, Content, FunctionInvocationLayer, Message, ResponseStream
HERE = Path(__file__).parent; COUNTER = HERE / f"counter-{os.environ.get('CASE','x')}.txt"
def reset(): COUNTER.write_text("")
def hit(w):
    with COUNTER.open("a") as f: f.write(w + "\n")
def hits(): return COUNTER.read_text().splitlines() if COUNTER.exists() else []
class Fake(FunctionInvocationLayer, ChatMiddlewareLayer, BaseChatClient):
    """Asks for `calls` when the last message is user text without 'hello', else answers text. Records tool results it was shown."""
    def __init__(self, calls=(), texts=(), **k): super().__init__(); self.calls, self.texts, self.seen, self.n = list(calls), list(texts), [], 0
    def _next(self, messages):
        last = messages[-1]; res = [c for m in messages for c in m.contents if c.type == "function_result"]
        if self.texts: self.seen.append(last.text[-60:]); self.n += 1; return [Content.from_text(self.texts[min(self.n, len(self.texts)) - 1])]
        if last.contents and last.contents[-1].type == "function_result": self.seen.append([(c.call_id, str(c.result)[:90]) for c in res]); return [Content.from_text("done")]
        if "hello" in (last.text or "") or not last.text: self.seen.append(f"{last.role} {last.text!r} {[c.type for c in last.contents]}"); return [Content.from_text("hi")]
        return [Content.from_function_call(call_id=f"c{i}", name=n, arguments=json.dumps(a)) for i, (n, a) in enumerate(self.calls)]
    def _inner_get_response(self, *, messages, stream=False, options=None, **k):
        out = self._next(messages)
        if stream:
            async def g(): yield ChatResponseUpdate(role="assistant", contents=out)
            return ResponseStream(g(), finalizer=ChatResponse.from_updates)
        async def r(): return ChatResponse(messages=[Message("assistant", out)], response_id=uuid.uuid4().hex)
        return r()
def load(file, edits, **ns):
    for mod, names in {"dotenv": ["load_dotenv"], "agent_framework.openai": ["OpenAIChatClient"], "agent_framework.foundry": ["FoundryChatClient"], "azure.identity": ["AzureCliCredential"]}.items():
        m = T.ModuleType(mod); [setattr(m, n, lambda *a, **k: None) for n in names]; sys.modules[mod] = m
    code = (HERE / file).read_text()
    for a, b, n in edits:
        assert code.count(a) == n, (code.count(a), a); code = code.replace(a, b)
    g = dict(__name__="sample", __file__=str(HERE / file), hit=hit, **ns); sys.modules["sample"] = T.ModuleType("sample"); exec(compile(code, file, "exec"), g); sys.modules["sample"].__dict__.update(g); return g
def report(c, m, x=""): print(f"[{c}] counter={len(hits())} {hits()} | model told: {m.seen} {x}", flush=True)
async def attempt(co):
    try: return await co
    except BaseException as e: print("   raised", type(e).__name__ + ":", str(e)[:220].replace("\n", " "))
def typed(*a):
    it = iter(a); asked = []
    def f(p=""): asked.append(p); return next(it)
    f.asked = asked; return f

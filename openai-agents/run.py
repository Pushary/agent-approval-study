"""Runs OpenAI's own example files with the SDK's own ScriptedModel. Answers go in through stdin, as a person would type them.
Only edits: the tool body also writes to counter.txt, and the agent gets the scripted model."""
import sys, os, subprocess, asyncio, json, types, shutil
from pathlib import Path
H = Path(__file__).parent; C = H / "counter.txt"; ST = H / ".cache/agent_patterns/human_in_the_loop/result.json"
os.chdir(H); os.environ["OPENAI_AGENTS_DISABLE_TRACING"] = "1"
FILES = {"weather": ("orig_human_in_the_loop.py", '    return f"The temperature', '    hit(city); return f"The temperature'),
         "publish": ("orig_human_in_the_loop_custom_rejection.py", '    return f"Published', '    hit(title); return f"Published')}
def hit(x): C.open("a").write(x + "\n")
def child(which, n, mode):
    from agents.testing import ScriptedModel, assistant_message, function_call
    import agents
    auto = types.ModuleType("examples.auto_mode"); exec((H / "orig_auto_mode.py").read_text(), auto.__dict__)
    sys.modules["examples"] = types.ModuleType("examples"); sys.modules["examples.auto_mode"] = auto
    f, old, new = FILES[which]; src = (H / f).read_text(); assert src.count(old) == 1
    if which == "weather": calls = [function_call("get_temperature", {"city": c}, call_id=f"call_{c}") for c in ["Oakland", "West Oakland"][:n]]
    else: calls = [function_call("publish_announcement", {"title": t, "body": "b"}, call_id=f"call_{t}") for t in ["First", "Second"][:n]]
    done = [assistant_message("Done.")]
    model = ScriptedModel([done] * 4 if mode == "resume" else [calls, done, done])
    real = agents.Agent
    ns = {"__name__": "example", "hit": hit}
    exec(compile(src.replace(old, new), f, "exec"), ns)
    if which == "weather": ns["agent"].model = model
    else: ns["Agent"] = lambda **k: real(model=model, **k)
    async def resume():                                     # new process, saved state, nobody answered
        state = await agents.RunState.from_json(ns["agent"], json.loads(ST.read_text()))
        r = await agents.Runner.run(ns["agent"], state); print("still waiting for:", [i.arguments for i in r.interruptions])
    try: asyncio.run(resume() if mode == "resume" else ns["main"]())
    except EOFError as e: print("\nexample stopped: EOFError (no one at the keyboard)")
    if len(model.calls):
        told = [(i.get("call_id"), i.get("output")) for i in model.calls[-1].input if isinstance(i, dict) and i.get("type") == "function_call_output"] if not isinstance(model.calls[-1].input, str) else []
        print("MODEL TOLD:", told)
def case(label, which, n, typed, resume=False, env={}):
    C.write_text(""); shutil.rmtree(H / ".cache", ignore_errors=True); out = ""
    for mode in ["run"] + (["resume"] if resume else []):
        p = subprocess.run([sys.executable, __file__, which, str(n), mode], input=typed, text=True, capture_output=True, env={**os.environ, **env})
        out += p.stdout + p.stderr[-600:]
    keep = [l for l in out.splitlines() if any(k in l for k in ("MODEL TOLD", "Approved", "Rejected", "stopped", "waiting", "Error", "auto-confirm"))]
    print(f"[{which}: {label}] typed={typed!r} counter={len(C.read_text().splitlines())} {C.read_text().split(chr(10))[:-1]}"); [print("    ", l) for l in keep]; sys.stdout.flush()
if len(sys.argv) > 1: child(sys.argv[1], int(sys.argv[2]), sys.argv[3])
else:
    for w in ("weather", "publish"):
        case("a yes", w, 1, "y\n"); case("b reject", w, 1, "n\n")
        case("c no", w, 1, "no\n"); case("c no, don't", w, 1, "no, don't\n")
        case("d just presses Enter", w, 1, "\n")
        case("d nobody there, input closed" + (", then a new process resumes the saved state" if w == "weather" else ""), w, 1, "", resume=w == "weather")
        case("e yes then no", w, 2, "y\nn\n"); case("e no then yes", w, 2, "n\ny\n")
    case("d EXAMPLES_INTERACTIVE_MODE=auto (documented test switch)", "weather", 1, "", env={"EXAMPLES_INTERACTIVE_MODE": "auto"})

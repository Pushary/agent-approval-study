"""Docs page 'Interrupts', ApprovalHook example with input(). Edits: fake model, counter in the tool. Argument: typed answers."""
from common import *
import builtins
calls = TWO if sys.argv[2:] else ONE
def run(case, calls, answers):
    reset(); m = Scripted(calls); it = iter(answers); asked = []
    def fake_input(p): asked.append(p); return next(it)
    code = block("doc-interrupts.mdx", 'ApprovalHook("myapp")', [("def delete_files(paths: list[str]) -> bool:\n    # Implementation here\n    pass", "def delete_files(paths: list[str]) -> bool:\n    hit(paths)\n    return True"), ('hooks=[ApprovalHook("myapp")],', 'hooks=[ApprovalHook("myapp")], model=MODEL,')])
    attempt(lambda: exec(code, dict(MODEL=m, hit=hit, input=fake_input))); report(case, m, f"| asked {len(asked)}: {asked}")
run("a y", ONE, ["y"]); run("a 'yes' typed in full", ONE, ["yes"]); run("b n", ONE, ["n"]); run("c no", ONE, ["no"]); run("c no, don't", ONE, ["no, don't"]); run("c Enter", ONE, [""])
run("e y then n", TWO, ["y", "n"]); run("e n then y", TWO, ["n", "y"])

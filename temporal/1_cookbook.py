"""AI Cookbook human_in_the_loop_python, unedited files, real send_approval.py script, local dev server.
Replaced from outside: activity `create` (the model) and `execute_action` (counter). Same names, same workflow file."""
import asyncio, json, os, re, subprocess, sys, uuid
from pathlib import Path
HERE = Path(__file__).parent; SRC = HERE / "src/cook/agents/human_in_the_loop_python"; sys.path.insert(0, str(SRC)); os.chdir(SRC)
from temporalio import activity
from temporalio.contrib.pydantic import pydantic_data_converter
from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker
from activities.openai_responses import OpenAIResponsesRequest
from models.models import ApprovalRequest, ProposedAction, WorkflowInput
from workflows.human_in_the_loop_workflow import HumanInTheLoopWorkflow as W
hits, reqs = [], {}
@activity.defn(name="create")
async def create(r: OpenAIResponsesRequest) -> str: return ProposedAction(action_type="delete_data", description="d", reasoning="r", risky_action=True).model_dump_json()
@activity.defn(name="execute_action")
async def ex(a: ProposedAction) -> str: hits.append(activity.info().workflow_id); return "Successfully executed"
@activity.defn(name="notify_approval_needed")
async def note(r: ApprovalRequest) -> None: reqs[activity.info().workflow_id] = r.request_id
Q = "human-in-the-loop-task-queue"
def worker(c): return Worker(c, task_queue=Q, workflows=[W], activities=[create, ex, note])
async def main():
    async with await WorkflowEnvironment.start_local(data_converter=pydantic_data_converter, dev_server_log_level="error") as env:
        c = env.client; addr = c.service_client.config.target_host
        async def start(case, t=300):
            i = f"{case}-{uuid.uuid4().hex[:4]}"; h = await c.start_workflow(W.run, WorkflowInput(user_request="Delete", approval_timeout_seconds=t), id=i, task_queue=Q)
            while i not in reqs: await asyncio.sleep(.1)
            return h
        async def send(h, *words, rid=None):
            p = await asyncio.create_subprocess_exec(sys.executable, "send_approval.py", h.id, rid or reqs[h.id], *words, env={**os.environ, "TEMPORAL_ADDRESS": addr}, stdout=-1, stderr=-1)
            o, e = await p.communicate(); return (o.decode().strip() or e.decode()[-150:])
        async def case(name, *words):
            h = await start(name); said = await send(h, *words)
            try: r = await asyncio.wait_for(h.result(), 4)
            except asyncio.TimeoutError: r = "STILL WAITING"; 
            print(f"[{name}] typed {words} -> {said!r} | counter={hits.count(h.id)} | result: {r}", flush=True)
        async with worker(c):
            await asyncio.gather(case("a", "approve", "Looks good"), case("b", "reject", "Too risky"), case("c-no", "no"))
            await asyncio.gather(case("c-no-dont", "no, don't"), case("c-reject-note", "reject", "no, don't"), case("c-approve-with-no-note", "approve", "no, don't"))
            h = await start("d", 3); print("[d] nobody answers, 3 s limit | result:", await h.result(), "| counter", hits.count(h.id))
            await asyncio.sleep(0); 
            try: print("[d] late yes after the limit:", await send(h, "approve"), "| counter", hits.count(h.id))
            except Exception as e: print(e)
            h1, h2 = await start("e1", 3), await start("e2", 3); await send(h1, "approve"); await asyncio.gather(h1.result(), h2.result()); print("[e] two workflows, yes to one | counters", hits.count(h1.id), hits.count(h2.id), "|", await h2.result())
            h = await start("e-wrong-id", 3); await send(h, "approve", rid=reqs[h1.id]); print("[e] yes that carries another request's id |", await h.result(), "| counter", hits.count(h.id))
            h3 = await start("d-restart", 12)
        print("[d] worker stopped while waiting; status", (await h3.describe()).status.name)
        await asyncio.sleep(2)
        async with worker(c):
            await send(h3, "reject", "no"); print("[d] new worker, then reject |", await h3.result(), "| counter", hits.count(h3.id))
asyncio.run(main())

# Evidence: nine agent frameworks and an approval step

We copied the official human approval examples of nine agent frameworks, answered yes, no and nothing, and counted what ran. We make [Pushary](https://pushary.com), which asks people for approval on their phone, so we have an interest in this topic. Pushary was not used in these tests.

Run on December 30, 2026, on macOS, with a scripted model and no API key. Each risky step is a counter. The table says how often it moved, so 0 after a "no" is good.

(a) yes, (b) the framework's own reject, (c) a person types "no" or "no, don't", (d) nobody answers, (e) two risky calls in one turn, yes to only one. "Not run" is not a pass.

| Framework and version | Official example | a | b | c | d | e | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LangChain 1.7.1, approval middleware | [human-in-the-loop](https://docs.langchain.com/oss/python/langchain/human-in-the-loop), page commit 302819b0 (11 Dec 2026) | 1 | 0 | 0, error, question stays open | 0, stays open | 1, the right one | langchain/1_middleware.log |
| LangGraph 1.3.6, "Approve or reject" | [interrupts](https://github.com/langchain-ai/docs/blob/938381cd77b3e2dc0d98c75511effda0a1b0b4a3/src/oss/langgraph/interrupts.mdx), example commit cbf52ef2 (14 Dec 2026) | 1 | 0 | **1, the $500 step runs** | 0, stays open | does not apply, one action | langchain/2_langgraph_approval.log |
| LangGraph 1.3.6, "Interrupts in tools" | [interrupts](https://github.com/langchain-ai/docs/blob/938381cd77b3e2dc0d98c75511effda0a1b0b4a3/src/oss/langgraph/interrupts.mdx), page commit 302819b0 (11 Dec 2026) | 1 | 0 | 0, error | one call: 0. Two calls, first yes, second never answered, then resumed: **the second runs too** | **yes to Alice, no to Bob: Alice gets the mail 2 times**, Bob 0 | langchain/3_interrupt_in_tool.log, 4_second_way.log |
| OpenAI Agents SDK 0.30.0, main example | [human_in_the_loop.py](https://github.com/openai/openai-agents-python/blob/v0.30.0/examples/agent_patterns/human_in_the_loop.py), 32c61e70 (20 Sep 2026) | 1 | 0 | 0 | nobody there: 0, still open in a new process. **Only pressing Enter: 1** | 1, the right one | openai-agents/run.log |
| OpenAI Agents SDK 0.30.0, custom rejection | [human_in_the_loop_custom_rejection.py](https://github.com/openai/openai-agents-python/blob/v0.30.0/examples/agent_patterns/human_in_the_loop_custom_rejection.py), a6ce52d2 (27 Jul 2026) | 1 | 0 | 0 | 0, Enter is also 0 | 1, the right one | openai-agents/run.log |
| Mastra core 1.91.0, `requireApproval` | [agents/human-in-the-loop](https://mastra.ai/docs/agents/human-in-the-loop), 61b5e318 (14 Dec 2026) | 1 | 0 | 0, asks again | 0, found again by a new process | 1, the right one | mastra/1_agent.log, 2_restart.log |
| Mastra core 1.91.0, workflow | [workflows/human-in-the-loop](https://mastra.ai/docs/workflows/human-in-the-loop), a43ce829 (7 Dec 2026) | 1 | 0, also with `bail()` | 0, clear error | 0 | does not apply, one step | mastra/3_workflow.log |
| Vercel AI SDK 7.1.23, terminal examples | [tool-approval.ts](https://github.com/vercel/ai/blob/f86e2d714fbe346f845cd413a4f2bb346ee8bdbc/examples/ai-functions/src/generate-text/openai/tool-approval.ts) and [generate-tool-approval.ts](https://github.com/vercel/ai/blob/f86e2d714fbe346f845cd413a4f2bb346ee8bdbc/examples/ai-functions/src/agent/openai/generate-tool-approval.ts), a8961ebc (23 Sep 2026) | 1 | 0 | 0 | 0, Enter is also 0 | 1, the right one | ai-sdk/1_cli.log |
| AWS Strands 1.71.0, `HumanInTheLoop` | [human-in-the-loop](https://github.com/strands-agents/harness-sdk/blob/e600ff0e41e49d1d8b1ad29179bd98db6767de76/site/src/content/docs/user-guide/sdk/agents/interventions/human-in-the-loop.mdx), page 45ad31c4 (16 Dec 2026) | 1 | 0 | 0, Enter is also 0 | 0. A plain message is refused, the question stays open. No keyboard: 0, error | 1, the right one | strands/1_hitl_docs.log, 5_stdio.log |
| AWS Strands 1.71.0, `ApprovalHook` | [interrupts](https://github.com/strands-agents/harness-sdk/blob/e600ff0e41e49d1d8b1ad29179bd98db6767de76/site/src/content/docs/user-guide/sdk/interrupts.mdx), page 16dee2d4 (11 Dec 2026) | 1 | 0 | 0, Enter is also 0 | 0, still open in a new process | 1, the right one | strands/2_hook_terminal.log, 3_restart.log |
| AWS Strands 1.71.0, workshop lesson 19 | [19_require_approval.py](https://github.com/strands-agents/samples/blob/7f8564d5fcda40cc79d1438f5184c450bd9daf16/python/01-learn/21-agent-application/19_require_approval.py), b8f5d149 (10 Dec 2026) | 1 | 0 | 0, Enter is also 0 | not run, the script waits at `input()` | **2: one question, one yes, both cases opened** | strands/4_lesson19.log |
| Temporal, AI Cookbook recipe (Python SDK 1.38.0) | [human_in_the_loop_python](https://github.com/temporalio/ai-cookbook/tree/aa0fc45053b255ce34866eb4b9052fb1e9e7df29/agents/human_in_the_loop_python), aa0fc450 (11 Dec 2026) | 1 | 0 | 0, the script refuses the word, the question stays open | 0, cancelled at the time limit. Worker restart: 0, still open | does not apply, one action. Two workflows, yes to one: 1 and 0 | temporal/1_cookbook.log |
| Temporal, OpenAI Agents sample (TypeScript SDK 1.28.0). We proposed a fix: [554](https://github.com/temporalio/samples-typescript/pull/554), open | [human-approval](https://github.com/temporalio/samples-typescript/tree/aa9957ad2be8955df864ab66f3cd9910fbb1e6ba/openai-agents/src/human-approval), main aa9957ad, sample d62639d8 (1 Dec 2026) | 1 | **no way to say no.** Cancelling the whole workflow: 0 | does not apply, no text | 0, **but waits forever, no timer** | **2: one approve signal, both calls ran** | temporal/2_openai_sample.log |
| Google ADK 2.17.1, sample | [human_tool_confirmation](https://github.com/google/adk-python/blob/c59d01d63b1fa5549a1637be1512047c7167d9eb/contributing/samples/hitl/human_tool_confirmation/agent.py), 0c67410a (16 Aug 2026) | 1 | 0 | 0 in chat and in `adk run`, Enter is also 0 | 0, also after a server restart | 1, the right one | google-adk/1_sample.log, 2_adk_run.log, 3_rest.log |
| Google ADK 2.17.1, `request_time_off` as printed in the docs | [Advanced confirmation](https://github.com/google/adk-docs/blob/313950a5e3361a2a95f516622de24f9642971657/docs/tools-custom/confirmation.md#advanced-confirmation), b64949ca (10 Nov 2026) | 1 | 0 when the days stay at the default 0. **1 when the answer is `confirmed: false` and the days field says 5** | does not apply, structured answer | not run | not run | google-adk/1_sample.log, 3_rest.log |
| Pydantic AI 2.85.0 | [Deferred tools](https://github.com/pydantic/pydantic-ai/blob/ef5b3405d63f3a7357dab7ed8342530a5e67b2fd/docs/deferred-tools.md), bd043d4c (20 Dec 2026) | 1 | 0 | does not apply (true or false). Passing the text "no" anyway: 0, clear error | 0, error or asks again, also in a new process | 1, the right one, in the unchanged example. One answer missing: 0, error | pydantic-ai/1_docs.log, 2_restart.log |
| Microsoft Agent Framework 1.29.0, y/n sample | [function_tool_with_approval.py](https://github.com/microsoft/agent-framework/blob/c09d731809d1405d8a3ec460196859fd5d5d72a4/python/samples/02-agents/tools/function_tool_with_approval.py), f9310e5a (25 Sep 2026) | 1 | 0 | 0, Enter is also 0 | not run, the script waits at `input()` | 1, the right one | agent-framework/1_yes_no.log |
| Microsoft Agent Framework 1.29.0, with sessions | [function_tool_with_approval_and_sessions.py](https://github.com/microsoft/agent-framework/blob/c09d731809d1405d8a3ec460196859fd5d5d72a4/python/samples/02-agents/tools/function_tool_with_approval_and_sessions.py), 6e955176 (18 Jun 2026) | 1 | 0 | a plain "no, don't" message: 0, stays open | 0, also in a new process | 1, the right one, after both are answered | agent-framework/2_sessions.log |
| Microsoft Agent Framework 1.29.0, checkpoint sample | [checkpoint_with_human_in_the_loop.py](https://github.com/microsoft/agent-framework/blob/c09d731809d1405d8a3ec460196859fd5d5d72a4/python/samples/03-workflows/checkpoint/checkpoint_with_human_in_the_loop.py), 6a3633e5 (17 Aug 2026) | 1 | no separate reject. "exit": 0 | "no" is 0, it goes to the writer as advice and the person is asked again. **Only pressing Enter: 1, the draft is released** | not run | does not apply, one draft | agent-framework/3_checkpoint.log, 4_second_look.log |

States of issues and pull requests are from December 30, 2026.

## Notes

**LangChain and LangGraph.** The middleware did well: only a well formed approval ran the tool, a wrong number of answers was refused, and the model got a clear message. The two LangGraph examples are weaker. "Approve or reject" tests `if decision`, and any text is true in Python, so "no" sends the money. We reported that on 26 December ([docs 9293](https://github.com/langchain-ai/docs/pull/9293)), and LangChain merged the fix on 30 December. The page now tests `is True`. The tool example asks inside a loop, in one node. The node starts again from the top after each answer, so the first approved mail is sent again. The docs warn that work before an `interrupt` repeats, and a maintainer tracks it ([6208](https://github.com/langchain-ai/langgraph/issues/6208)). Worse, `invoke(None)`, the usual way to continue after a stop, reused Alice's yes for Bob, whom nobody had answered. It is public as [8837](https://github.com/langchain-ai/langgraph/issues/8837), open since 7 September. The cause is `get_null_resume` in `langgraph/pregel/_algo.py` lines 1335 to 1346: it removes the used answer only from a local list, not from the saved state. The second way, a small graph with no model, gave the same result with memory and with SQLite. Answering by interrupt id avoids the reused yes, but not the double mail.

**OpenAI Agents SDK.** The best tested: it ships its own scripted model, a saved run stays open in a new process, and every "no" we typed was a no. One flaw, in an example and not in the SDK: the main example calls `confirm_with_fallback(..., default=True)` (line 83), the streaming example has the same line (64, read, not run), and the prompt only says `(y/n)`. Enter alone approves. The example on the docs page and the second example default to no. The tool in this example only reads a temperature, so the harm is that people copy it. We [reported](https://github.com/openai/openai-agents-python/issues/7138) two other examples that show `[y/N]` while Enter approved, and OpenAI [fixed both](https://github.com/openai/openai-agents-python/pull/7140) the same day. The main example is unchanged. The same default approves everything when `EXAMPLES_INTERACTIVE_MODE=auto` is set, which is a stated switch for automatic runs.

**Mastra.** Very strong on bad input: a wrong shape is refused with a clear error, or it asks again, and nothing ran. Calls are asked one after the other (the Quickstart loop as printed never shows the second question, so that call just waits), and a late yes to a finished run is refused. In the `suspend()` example a `false` only asks again, so there is no real way to say no, and the model never hears it. The workflow page shows `bail()` for this. One known hole: if the model puts `resumeData: {approved: true}` in its own call, the `suspend()` tool runs and nobody was asked. That is [34192](https://github.com/mastra-ai/mastra/issues/34192), by aT0ngMu, open, still true in 1.91.0. `requireApproval` is not affected.

**Vercel AI SDK.** Both terminal examples passed every case. Missing answers stop the run with an error, Enter alone is a no, and with two calls only the approved one ran. We also looked at handling approvals by hand. Those notes are not here yet, because we want to share them with the project first.

**AWS Strands.** Both documentation examples passed every case. Each call gets its own question, only `y` or `yes` counts, a late or repeated answer is refused, and a question survives a new process. The weak one is workshop lesson 19: it asks one question, does not show what the agent wants to do, and sends the one answer to every waiting call (lines 42 to 50). We reported that on 26 December ([382](https://github.com/strands-agents/samples/pull/382), open). One more thing, outside the approval examples: a steering handler that returns `Interrupt` treats the text "no" as a yes. It is public as [7458](https://github.com/strands-agents/harness-sdk/issues/7458) (22 December, by Vancir), and still true in 1.71.0 (`6_steering.log`). That was a small test of ours, not an official example, so it is not in the table.

**Temporal.** The AI Cookbook recipe is a very good example: approve and reject, a time limit that ends in a no, the answer must carry the right request number, and it survives a restart. The OpenAI Agents sample is the opposite. It has only an `approve` signal, no reject and no time limit (`await condition(() => approved)`, line 59), and one signal approves every waiting call (lines 41 and 42). We proposed reject and a time limit in 554. We tested their main branch, not our change. Also, the sample's own client sends the approval right after the start, before there is a question, and the workflow accepts it: the step ran once with nobody having seen a request (`a-client-order`). This is a demo shortcut, but a copied workflow would accept an early yes too.

**Google ADK.** The framework did well. A reject, an empty answer and any text except yes are all a no, a second answer to the same question does not run the step again, and two calls are kept apart, also in one message. Older versions could run a custom tool after a decline ([7148](https://github.com/google/adk-python/issues/7148), fixed in 2.10.0). One leftover is in the docs: the printed `request_time_off` reads the number of days and never reads `confirmed` (`confirmation.md` line 270). An answer of `confirmed: false` with 5 days still gives 5 days. We saw it through the Python runner and through the REST call that the same page shows. The new gate does not catch it, because it only covers tools marked with `require_confirmation`. The default of 0 days hides it, and an answer without days fails with an error, so it needs a form that sends both fields. We proposed a fix in [2855](https://github.com/google/adk-docs/pull/2855), open. The same fault was fixed in the repository sample on 7 August ([d92bb42c](https://github.com/google/adk-python/commit/d92bb42ccf), "respect the human's decision"). The page was not changed, and its "complete example" links still point to an older commit from before that fix. The terminal prompt of `adk run` does not show the amount, which is public as [8553](https://github.com/google/adk-python/issues/8553).

**Pydantic AI.** The cleanest we ran. The unchanged example already mixes one yes and one no, and the result was right. Anything that is not a real decision (text, `None`, a missing answer, an answer for an unknown call) stops with a clear error before any waiting call runs. An older hole where `None` ran the tool was fixed ([8060](https://github.com/pydantic/pydantic-ai/issues/8060)). The docs state openly that an approved call can run twice if the process dies before the result is stored. We did not test that.

**Microsoft Agent Framework.** The tool approval is strong. Answers are tied to the question they belong to, a repeated yes does nothing, a yes after a no does nothing, and with two calls nothing runs until both are answered. In the y/n sample only `y` counts, so even "yes" is a no: safe, but surprising. The checkpoint sample is weaker. Its prompt says "Type 'approve' or enter revision guidance", but the code also takes an empty answer as approval (`if len(reply) == 0 or reply.lower() == "approve"`, line 149), and the prompt does not say so. The step in this sample releases a text, not money, so the harm is again that people copy it. We reported it in [10960](https://github.com/microsoft/agent-framework/issues/10960), open. We ran it twice, with a scripted answer and with the real `input()`. The y/n sample warns clearly that without a session any approval in the messages is trusted.

## Limits

- The examples are edited only to use the scripted model and the counter. Each script lists its edits as text replacements and stops if one no longer fits. In the Mastra scripts the example code is copied in by hand.
- Restart in a new process was run for the LangGraph tool example, OpenAI's main example and Mastra `requireApproval`. For LangChain's middleware and LangGraph's "Approve or reject" we only resumed without an answer in the same process, because the examples keep state in memory.
- Not tested: JavaScript LangGraph, browser pages, streaming examples.
- For Strands, Temporal, Google ADK, Pydantic AI and Microsoft: Python only, except the Temporal TypeScript sample. Not tested: ADK in Java, Go, Kotlin and TypeScript, the ADK web page, the AG-UI pages of Pydantic AI and Microsoft.
- We chose the main approval example of each project and one or two others. Other samples in the same repositories were only read, or not opened.
- "Not run" in the table means exactly that. It is not a pass.
- Temporal ran on a local development server (CLI 1.11.0, server 1.33.0) kept in memory. The worker was restarted, the server was not.
- In the checkpoint sample, "no" followed by "approve" ended with an error about 6 rounds (the sample sets `max_iterations=6`). We did not look into why.
- One Microsoft run shows an approved call whose result our scripted model did not log. `4_second_look.log` shows that the model does get the result.
- In lesson 19 we used the lesson's own switch for the plain SDK (`STRANDS_IMPLEMENTATION=sdk`), not the default Harness.

## Corrections

If a result is wrong or out of date, open an issue and we will fix it.

## Reproduce

Start in this folder. Download the original examples first:

```bash
./fetch.sh
```

Then run any of these. See [NOTICE.md](NOTICE.md) for whose code this is.

```bash
# LangChain and LangGraph
(cd langchain && uv venv -p 3.12 .venv && uv pip install -p .venv langchain==1.7.1 langchain-core==1.9.8 langgraph==1.3.6 langgraph-checkpoint==4.4.2 langgraph-checkpoint-sqlite==3.2.0
 for s in 1_middleware 2_langgraph_approval 3_interrupt_in_tool 4_second_way; do .venv/bin/python $s.py; done; rm -rf .venv)

# OpenAI Agents SDK
(cd openai-agents && uv venv -p 3.12 .venv && uv pip install -p .venv openai-agents==0.30.0 && .venv/bin/python run.py; rm -rf .venv .cache)

# Mastra
(cd mastra && npm i && for s in 1_agent 2_restart 3_workflow 4_model_answers_itself; do node $s.mjs; done; rm -rf node_modules package-lock.json study.db* rid)

# Vercel AI SDK
(cd ai-sdk && npm i && node prep.mjs && node --no-warnings 1_cli.mjs; rm -rf node_modules package-lock.json run-*.ts)

# AWS Strands
(cd strands && export OTEL_SDK_DISABLED=true && uv venv -p 3.12 .venv && uv pip install -p .venv strands-agents==1.71.0
 for s in 1_hitl_docs 2_hook_terminal 4_lesson19 6_steering; do .venv/bin/python $s.py; done
 for s in ask message yes-first no-second again; do .venv/bin/python 3_restart.py $s; done
 CASE='d no keyboard' .venv/bin/python 5_stdio.py < /dev/null; printf 'no\n' | CASE='c no' .venv/bin/python 5_stdio.py
 printf 'y\n' | CASE='a y' .venv/bin/python 5_stdio.py; printf 'y\nn\n' | CASE='e y then n' .venv/bin/python 5_stdio.py two; rm -rf .venv store ids.json counter-*.txt)

# Temporal, starts its own local server and stops it
(cd temporal && uv venv -p 3.12 .venv && uv pip install -p .venv temporalio==1.38.0 openai pydantic && .venv/bin/python 1_cookbook.py; rm -rf .venv
 cd src/ts/openai-agents && npm install && cp ../../../2_openai_sample.ts src/human-approval/study.ts && npx ts-node -T src/human-approval/study.ts; rm -rf node_modules src/human-approval/study.ts src/human-approval/workflows_study.ts)
# The packages used are in temporal/versions.txt. The sample has no lock file.

# Google ADK, the third script opens a local server on port 18931
(cd google-adk && uv venv -p 3.12 .venv && uv pip install -p .venv google-adk==2.17.1
 .venv/bin/python 1_sample.py; bash 2_adk_run.sh; .venv/bin/python 3_rest.py; rm -rf .venv s.db counter-*.txt)

# Pydantic AI
(cd pydantic-ai && uv venv -p 3.12 .venv && uv pip install -p .venv pydantic-ai-slim==2.85.0
 .venv/bin/python 1_docs.py; for s in ask hello no yes; do .venv/bin/python 2_restart.py $s; done; rm -rf .venv messages.json counter-*.txt)

# Microsoft Agent Framework
(cd agent-framework && uv venv -p 3.12 .venv && uv pip install -p .venv agent-framework-core==1.29.0
 .venv/bin/python 1_yes_no.py; .venv/bin/python 3_checkpoint.py; for s in all ask hello no yes; do .venv/bin/python 2_sessions.py $s; done
 printf '\n\n' | .venv/bin/python 4_second_look.py stdin Enter; printf 'no\napprove\n' | .venv/bin/python 4_second_look.py stdin no-approve; .venv/bin/python 4_second_look.py log; rm -rf .venv cp session.json counter-*.txt)
```

// samples-typescript openai-agents/src/human-approval at aa9957a, local dev server. Copied into src/human-approval/ to run.
// One edit to workflows.ts: the tool body also writes a log line "RAN <reason>" (logged once, not on replay).
import { readFileSync, writeFileSync } from 'fs';
import { TestWorkflowEnvironment } from '@temporalio/testing';
import { Worker, Runtime, DefaultLogger } from '@temporalio/worker';
import { OpenAIAgentsPlugin } from '@temporalio/openai-agents';
import { toolCallResponse, textResponse } from './mocha/fake-model';
const src = readFileSync(__dirname + '/workflows.ts', 'utf8');
const edit = (s: string, a: string, b: string) => { if (s.split(a).length !== 2) throw new Error('edit ' + a); return s.replace(a, b); };
let w = edit(src, 'execute: async (args) => `did:', 'execute: async (args) => (log.info(`RAN ${(args as { reason: string }).reason}`), `did:');
w = edit(w, '.reason}`,\n  });', '.reason}`),\n  });');
w = edit(w, 'import { condition,', 'import { log, condition,');
writeFileSync(__dirname + '/workflows_study.ts', w);
const ran: string[] = [];
Runtime.install({ logger: new DefaultLogger('INFO', (e) => { if (e.message.startsWith('RAN ')) ran.push(e.meta?.workflowId + ' ' + e.message.slice(4)); }) });
class M { seen: unknown[] = []; constructor(private n: number) {}
  async getResponse(r: any) {
    const outs = (Array.isArray(r.input) ? r.input : []).filter((i: any) => i.type === 'function_call_result');
    if (outs.length) { this.seen.push(outs.map((o: any) => o.output?.text ?? o.output)); return textResponse('done'); }
    const a = toolCallResponse('dangerousAction', { reason: 'one' });
    if (this.n > 1) { const b = toolCallResponse('dangerousAction', { reason: 'two' }); (b.output[0] as any).callId = 'call_2'; a.output.push(b.output[0]!); }
    return a; }
  async *getStreamedResponse(): any { throw new Error('no'); } }
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const env = await TestWorkflowEnvironment.createLocal();
  const mk = (q: string, m: M) => Worker.create({ connection: env.nativeConnection, taskQueue: q, workflowsPath: require.resolve('./workflows_study'), activities: {},
    plugins: [new OpenAIAgentsPlugin({ modelProvider: { getModel: () => m } as any })],
    bundlerOptions: { webpackConfigHook: (c) => ({ ...c, resolve: { ...c.resolve, conditionNames: ['require', 'browser', 'default'] } }) } });
  const start = (q: string) => env.client.workflow.start('approvalWorkflow', { args: [{}], workflowId: q, taskQueue: q });
  const count = (q: string) => ran.filter((x) => x.startsWith(q + ' ')).length;
  const say = (c: string, ...x: unknown[]) => console.log(`[${c}]`, ...x.map((v) => (typeof v === 'string' ? v : JSON.stringify(v))));
  for (const [c, n, act] of [['a', 1, 'after'], ['a-client-order', 1, 'before'], ['e', 2, 'after'], ['b-cancel', 1, 'cancel'], ['b-reject-signal', 1, 'reject']] as const) {
    const m = new M(n); const wk = await mk(c, m);
    await wk.runUntil(async () => {
      const h = await start(c); if (act !== 'before') await sleep(3000);
      if (act === 'cancel') await h.cancel(); else await h.signal(act === 'reject' ? 'reject' : 'approve');
      const r = await Promise.race([h.result().catch((e) => 'ended: ' + (e.cause?.message ?? e.message)), sleep(5000).then(() => 'STILL WAITING')]);
      say(c, 'result', r as any, '| counter', count(c) as any, ran.filter((x) => x.startsWith(c + ' ')), '| model told', m.seen);
      if (r === 'STILL WAITING') await h.terminate(); });
  }
  const m = new M(1); let h: any;
  await (await mk('d', m)).runUntil(async () => { h = await start('d'); await sleep(4000); });
  const hist = await h.fetchHistory();
  say('d', 'nobody answers, worker stopped: status', (await h.describe()).status.name, '| timers in history', hist.events.filter((e: any) => e.timerStartedEventAttributes).length as any, '| counter', count('d') as any);
  await (await mk('d', m)).runUntil(async () => { await sleep(3000); say('d', 'new worker, still nobody: status', (await h.describe()).status.name, '| counter', count('d') as any); await h.signal('approve'); await h.result(); });
  say('d', 'then approve: counter', count('d') as any, '| model told', m.seen);
  await env.teardown(); process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });

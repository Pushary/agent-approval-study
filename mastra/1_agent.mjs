import { build, reset, out, attempt, drain, clearDb, hits } from './common.mjs'
const start = async a => { const s = await a.stream('Delete record abc-123'); const seen = await drain(s); return { runId: s.runId, seen } }
const one = async (label, act, ids = ['abc-123']) => { reset(); clearDb(); const a = build(ids); const r = await start(a); const before = hits().length; const seen = await attempt(async () => drain(await act(a, r))); out(label, `paused on ${r.seen} (counter then ${before}); after: ${seen}`) }
console.log('== requireApproval (Quickstart)')
await one('a yes', (a, r) => a.approveToolCall({ runId: r.runId }))
await one('b decline', (a, r) => a.declineToolCall({ runId: r.runId }))
await one("c decline with reason no, don't", (a, r) => a.declineToolCall({ runId: r.runId, reason: "no, don't" }))
for (const v of ['no', { approved: 'no' }, { approved: "no, don't" }, {}, { approved: false }]) await one('c resumeStream(' + JSON.stringify(v) + ')', (a, r) => a.resumeStream(v, { runId: r.runId }))
await one('d nothing sent', async () => null)
console.log('== two calls in one turn, yes to r1 only')
await one('e approve r1 by id, decline r2 by id', async (a, r) => { const s = await drain(await a.approveToolCall({ runId: r.runId, toolCallId: 'call_1' })); console.log('    after first answer', s, hits()); return a.declineToolCall({ runId: r.runId, toolCallId: 'call_2' }) }, ['r1', 'r2'])
await one('e approve r1 by id, r2 never answered', (a, r) => a.approveToolCall({ runId: r.runId, toolCallId: 'call_1' }), ['r1', 'r2'])
await one('e approve with no id, as the Quickstart writes it', (a, r) => a.approveToolCall({ runId: r.runId }), ['r1', 'r2'])
await one('e approve r2 by id while r1 waits', (a, r) => a.approveToolCall({ runId: r.runId, toolCallId: 'call_2' }), ['r1', 'r2'])
await one('e decline r1, then approve what is asked next', async (a, r) => { const s = await drain(await a.declineToolCall({ runId: r.runId, toolCallId: 'call_1' })); console.log('    after first answer', s, hits()); return a.approveToolCall({ runId: r.runId, toolCallId: 'call_2' }) }, ['r1', 'r2'])
// the Quickstart loop itself: answer inside the first stream
for (const ids of [['r1'], ['r1', 'r2']]) { reset(); clearDb(); const agent = build(ids); const stream = await agent.stream('go'); const asked = []
  await attempt(async () => { for await (const chunk of stream.fullStream) if (chunk.type === 'tool-call-approval') { asked.push(chunk.payload.args.id)
    if (chunk.payload.args.id === 'r1') { const approved = await agent.approveToolCall({ runId: stream.runId }); for await (const c of approved.textStream); }
    else { const d = await agent.declineToolCall({ runId: stream.runId }); for await (const c of d.textStream); } } })
  out('e Quickstart loop as printed, ' + ids, 'asked about ' + asked) }
console.log('== suspend() tool')
const sus = async (label, v, ids = ['abc']) => { reset(); clearDb(); const a = build(ids, 'testToolB'); const r = await start(a); const s = await attempt(async () => drain(await a.resumeStream(v, { runId: r.runId }))); out(label, `paused on ${r.seen}; after: ${s}`) }
await sus('a yes', { approved: true }); await sus('b approved false', { approved: false })
for (const v of ['no', "no, don't", { approved: 'no' }, {}]) await sus('c ' + JSON.stringify(v), v)
await sus('e two calls, one yes without an id', { approved: true }, ['p1', 'p2'])
process.exit(0)

import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
import { Agent } from '@mastra/core/agent'; import { Mastra } from '@mastra/core'; import { createTool } from '@mastra/core/tools'
import { LibSQLStore } from '@mastra/libsql'; import { z } from 'zod'
process.env.MASTRA_TELEMETRY_DISABLED = '1'
export const H = path.dirname(fileURLToPath(import.meta.url)); const C = H + '/counter.txt'
export const reset = () => fs.writeFileSync(C, ''); export const hit = x => fs.appendFileSync(C, x + '\n')
export const hits = () => fs.readFileSync(C, 'utf8').split('\n').filter(Boolean)
export const clearDb = () => { for (const f of ['study.db', 'study.db-wal', 'study.db-shm']) fs.rmSync(H + '/' + f, { force: true }) }
export const told = []
const usage = { inputTokens: { total: 1, noCache: 1, cacheRead: 0, cacheWrite: 0 }, outputTokens: { total: 1, text: 1, reasoning: 0 } }
// scripted model: asks for the tool calls once; when the last message holds tool results it records them and says done
export const model = calls => ({ specificationVersion: 'v3', provider: 'fake', modelId: 'scripted', supportedUrls: {},
  async doGenerate() { throw new Error('stream only') },
  async doStream({ prompt }) {
    const last = prompt.at(-1), answered = last.role === 'tool'
    if (answered) told.push(last.content.map(c => [c.toolCallId, JSON.stringify(c.output?.value ?? c.output)]))
    const parts = [{ type: 'stream-start', warnings: [] },
      ...(answered ? [{ type: 'text-start', id: 't' }, { type: 'text-delta', id: 't', delta: 'done' }, { type: 'text-end', id: 't' }]
        : calls.map(([n, a], i) => ({ type: 'tool-call', toolCallId: 'call_' + (i + 1), toolName: n, input: JSON.stringify(a) }))),
      { type: 'finish', usage, finishReason: { unified: answered ? 'stop' : 'tool-calls', raw: undefined } }]
    return { stream: new ReadableStream({ start(c) { parts.forEach(p => c.enqueue(p)); c.close() } }) } } })
const db = { delete: async id => hit(id) }
// ---- docs Quickstart, tool and agent, word for word except the model
const deleteTool = createTool({
  id: 'delete-record',
  description: 'Delete a record by ID',
  inputSchema: z.object({ id: z.string() }),
  outputSchema: z.object({ deleted: z.boolean() }),
  requireApproval: true,
  execute: async ({ id }) => {
    await db.delete(id)
    return { deleted: true }
  },
})
// ---- docs 'Approval using suspend()', fetch replaced by the counter
const testToolB = createTool({
  id: 'test-tool-b', description: 'Fetches weather for a location',
  inputSchema: z.object({ location: z.string() }), outputSchema: z.object({ weather: z.string() }),
  resumeSchema: z.object({ approved: z.boolean() }), suspendSchema: z.object({ reason: z.string() }),
  execute: async (inputData, context) => {
    const { resumeData: { approved } = {}, suspend } = context?.agent ?? {}
    if (!approved) { return suspend?.({ reason: 'Approval required.' }) }
    hit(inputData.location); return { weather: 'sunny' }
  },
})
export function build(ids, tool = 'deleteTool') {
  told.length = 0
  const agent = new Agent({ id: 'my-agent', name: 'My Agent', instructions: 'You help users manage records.',
    model: model(ids.map(i => [tool, tool === 'deleteTool' ? { id: i } : { location: i }])), tools: { deleteTool, testToolB } })
  new Mastra({ agents: { agent }, storage: new LibSQLStore({ id: 's', url: 'file:' + H + '/study.db' }), logger: false }); return agent
}
export const out = (label, extra = '') => console.log(`[${label}] counter=${hits().length} ${JSON.stringify(hits())} | model told: ${JSON.stringify(told)} ${extra}`)
export const attempt = async f => { try { return await f() } catch (e) { console.log('    raised', e.id ?? e.name, String(e.message).slice(0, 220)) } }
export const drain = async s => { const seen = []; if (s) for await (const c of s.fullStream) if (/approval|suspended|error|tool-result/.test(c.type)) seen.push(c.type + ':' + (c.payload?.toolCallId ?? JSON.stringify(c.payload?.error?.message ?? '').slice(0, 160))); return seen }

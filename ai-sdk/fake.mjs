import fs from 'node:fs'
const U = { inputTokens: { total: 1, noCache: 1, cacheRead: 0, cacheWrite: 0 }, outputTokens: { total: 1, text: 1, reasoning: 0 } }
export const hit = x => fs.appendFileSync('counter.txt', x + '\n')
// one turn with CITIES as tool calls after each user message that says "go"; otherwise 'done'
export const openai = () => { const cities = (process.env.CITIES ?? 'Berlin').split(',')
  const step = prompt => { const last = prompt.at(-1); if (last.role === 'tool' || !JSON.stringify(last).includes('go')) { const t = prompt.filter(m => m.role === 'tool').flatMap(m => m.content.filter(c => c.type === 'tool-result').map(c => [c.toolCallId, c.output])); fs.appendFileSync('told.txt', JSON.stringify(t) + '\n'); return { content: [{ type: 'text', text: 'done' }], finishReason: { unified: 'stop' } } }
    return { content: cities.map((c, i) => ({ type: 'tool-call', toolCallId: 'call_' + (i + 1), toolName: 'weather', input: JSON.stringify({ location: c }) })), finishReason: { unified: 'tool-calls' } } }
  return { specificationVersion: 'v4', provider: 'fake', modelId: 'scripted', supportedUrls: {}, doGenerate: async ({ prompt }) => ({ ...step(prompt), usage: U, warnings: [] }), doStream: async () => { throw Error('generate only') } } }

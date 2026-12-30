// makes runnable copies of the two official files; every edit is listed here
import fs from 'node:fs'
const edit = (from, to, edits) => { let s = fs.readFileSync(from, 'utf8'); for (const [a, b] of edits) { if (s.split(a).length !== 2) throw Error(from + ' edit: ' + a); s = s.replace(a, b) } fs.writeFileSync(to, s) }
const common = [["import { openai } from '@ai-sdk/openai';", "import { openai, hit } from './fake.mjs';"], ["import { run } from '../../lib/run';", "const run = (f: () => Promise<void>) => f().catch(e => { console.log('example stopped:', e.name, e.message.slice(0, 200)); process.exit(1) });"]]
const exec = ["  execute: async ({ location }) => ({", "  execute: async ({ location }) => (hit(location), {"]
edit('orig-tool-approval.ts', 'run-generate.ts', [...common, exec])
edit('orig-agent-tool-approval.ts', 'run-agent.ts', [...common, ["import { weatherTool } from '../../tools/weather-tool';", "import { tool } from 'ai'; import { z } from 'zod';\nconst weatherTool = tool({ description: 'Get the weather in a location', inputSchema: z.object({ location: z.string() }), execute: async ({ location }) => (hit(location), { location, temperature: 72 }) });"]])

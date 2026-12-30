import { build, reset, out, attempt, drain, clearDb } from './common.mjs'; import { spawnSync } from 'node:child_process'; import fs from 'node:fs'
const [, me, step] = process.argv
if (!step) { reset(); clearDb(); for (const s of ['start', 'look', 'newmsg', 'look', 'decline', 'late-yes']) process.stdout.write(spawnSync(process.execPath, [me, s], { encoding: 'utf8' }).stdout) }
else { const a = build(['r1']); let x = ''
  if (step === 'start') { const s = await a.stream('go'); x = await drain(s); fs.writeFileSync('rid', s.runId) }
  const runId = fs.readFileSync('rid', 'utf8')
  if (step === 'look') x = JSON.stringify(await attempt(async () => (await a.listSuspendedRuns()).runs.map(r => r.toolCalls)))
  if (step === 'newmsg') x = await attempt(async () => drain(await a.stream('hello?')))
  if (step === 'decline') x = await attempt(async () => drain(await a.declineToolCall({ runId })))
  if (step === 'late-yes') x = await attempt(async () => drain(await a.approveToolCall({ runId })))
  out('d new process: ' + step, x); process.exit(0) }

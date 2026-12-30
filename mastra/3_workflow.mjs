// docs workflows/human-in-the-loop: step1 as printed, and the bail() version
import { createWorkflow, createStep } from '@mastra/core/workflows'; import { Mastra } from '@mastra/core'; import { LibSQLStore } from '@mastra/libsql'; import { z } from 'zod'
import { reset, hits, hit, clearDb, H } from './common.mjs'
const base = { id: 'step-1', inputSchema: z.object({ userEmail: z.string() }), outputSchema: z.object({ output: z.string() }), resumeSchema: z.object({ approved: z.boolean() }), suspendSchema: z.object({ reason: z.string() }) }
const plain = createStep({ ...base, execute: async ({ inputData, resumeData, suspend }) => {
    const { userEmail } = inputData; const { approved } = resumeData ?? {}
    if (!approved) { return await suspend({ reason: 'Human approval required.' }) }
    hit(userEmail); return { output: `Email sent to ${userEmail}` } } })
const withBail = createStep({ ...base, execute: async ({ inputData, resumeData, suspend, bail }) => {
    const { userEmail } = inputData; const { approved } = resumeData ?? {}
    if (approved === false) { return bail({ reason: 'User rejected the request.' }) }
    if (!approved) { return await suspend({ reason: 'Human approval required.' }) }
    hit(userEmail); return { output: `Email sent to ${userEmail}` } } })
for (const [name, step] of [['plain', plain], ['bail', withBail]]) for (const v of [{ approved: true }, { approved: false }, { approved: 'no' }, 'no', "no, don't", {}, undefined]) {
  reset(); clearDb(); const wf = createWorkflow({ id: 'test-workflow', inputSchema: base.inputSchema, outputSchema: base.outputSchema }).then(step).commit()
  const m = new Mastra({ workflows: { wf }, storage: new LibSQLStore({ id: 's', url: 'file:' + H + '/study.db' }), logger: false })
  const run = await m.getWorkflow('wf').createRun(); await run.start({ inputData: { userEmail: 'alex@example.com' } }); let r
  try { r = (await run.resume({ step: 'step-1', resumeData: v })); r = r.status + ' ' + JSON.stringify(r.result ?? r.error?.message ?? '') } catch (e) { r = 'raised ' + e.message.slice(0, 160).replace(/\n/g, ' ') }
  console.log(`[${name}: resume ${JSON.stringify(v)}] counter=${hits().length} status=${r}`) }
process.exit(0)

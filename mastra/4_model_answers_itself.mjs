// Known issue 34192, rerun on this version: the MODEL writes resumeData into its own tool call. Nobody answers anything.
import { build, model, reset, out, drain, clearDb } from './common.mjs'
for (const [tool, args] of [['testToolB', { location: 'abc', resumeData: { approved: true } }], ['deleteTool', { id: 'abc', resumeData: { approved: true } }]]) {
  reset(); clearDb(); const a = build(['abc'], tool); a.__updateModel({ model: model([[tool, args]]) })
  out('d nobody answers, model adds resumeData, ' + tool, await drain(await a.stream('go'))) }
process.exit(0)

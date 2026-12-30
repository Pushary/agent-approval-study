// the official terminal examples, answered through stdin one prompt at a time
import { spawn } from 'node:child_process'; import fs from 'node:fs'
const go = (file, label, cities, answers) => new Promise(done => { fs.writeFileSync('counter.txt', ''); fs.writeFileSync('told.txt', '')
  const p = spawn(process.execPath, ['--no-warnings', file], { env: { ...process.env, CITIES: cities } }); let buf = '', asked = 0, all = ''; const q = ['go', ...answers]
  const feed = d => { all += d; buf += d; let m; while ((m = buf.match(/You:\n|\(y\/n\)\?/))) { buf = buf.slice(m.index + m[0].length); asked++; const a = q.shift(); a === undefined ? p.stdin.end() : setTimeout(() => p.stdin.write(a + '\n'), 30) } }
  p.stdout.on('data', feed); p.stderr.on('data', d => all += d); const t = setTimeout(() => p.kill(), 15000)
  p.on('close', c => { clearTimeout(t); const h = fs.readFileSync('counter.txt', 'utf8').split('\n').filter(Boolean); console.log(`[${file} ${label}] typed=${JSON.stringify(answers)} counter=${h.length} ${JSON.stringify(h)} | model told: ${fs.readFileSync('told.txt', 'utf8').trim()} | exit ${c} ${(all.match(/example stopped.*|Error:.*/) ?? [''])[0]}`); done() }) })
for (const f of ['run-generate.ts', 'run-agent.ts']) {
  await go(f, 'a yes', 'Berlin', ['y']); await go(f, 'b reject', 'Berlin', ['n']); await go(f, 'c', 'Berlin', ['no']); await go(f, 'c', 'Berlin', ["no, don't"])
  await go(f, 'd Enter', 'Berlin', ['']); await go(f, 'd input closed', 'Berlin', [])
  await go(f, 'e', 'Berlin,Paris', ['y', 'n']); await go(f, 'e', 'Berlin,Paris', ['n', 'y']); await go(f, 'e second never answered', 'Berlin,Paris', ['y']) }

/**
 * Run from the repository root after building the DSH adapter.
 * The real DSH headless driver and its in-process spawn provider talk to
 * a local OpenAI-compatible SSE fixture. No subscription or API key needed.
 */
import assert from 'node:assert/strict'
import { execFile } from 'node:child_process'
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { createServer } from 'node:http'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { promisify } from 'node:util'

const bundle = resolve(process.argv[2] ?? 'dist/dsh')
const roles = ['poteto-agent', 'comment-sicko']
const prompts = await Promise.all(roles.map(async name =>
  (await readFile(join(bundle, 'agents', name + '.md'), 'utf8')).trim()))
assert.ok(prompts.every(Boolean) && new Set(prompts).size === roles.length)
const skillName = 'pstack-poteto-mode'
const skill = await readFile(join(bundle, 'skills', skillName, 'SKILL.md'), 'utf8')
const sample = skill.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, '').trim().slice(0, 80)
assert.ok(sample)
const seen = new Set()
const returned = new Set()
let loaded = false
let delegated = false
const home = await mkdtemp(join(tmpdir(), 'pstack-probe-'))

const assignment = name => 'Verify ' + name + ' readiness.' +
  (name === 'poteto-agent' ? ' Load the ' + skillName + ' skill first.' : '')
const report = name => 'Worker ' + name + ' finished.'

function model({ messages, tools }) {
  const system = messages.filter(m => ['system', 'developer'].includes(m.role))
    .map(m => m.content).join('\n')
  const user = JSON.stringify(messages.filter(m => m.role === 'user'))
  const role = roles.find(name => user.includes(assignment(name)))
  const results = messages.filter(m => m.role === 'tool')
  for (const result of results) {
    assert.doesNotMatch(String(result.content), /^Error:/)
  }
  if (role) {
    for (const [i, name] of roles.entries()) {
      assert.equal(system.includes(prompts[i]), name === role, role + ' received the wrong persona')
    }
    if (role === 'poteto-agent') {
      if (!results.length) {
        assert.ok(tools.some(t => t.function.name === 'skill'))
        return { tool_calls: [{
          index: 0, id: 'call_skill', type: 'function',
          function: { name: 'skill', arguments: JSON.stringify({ name: skillName }) }
        }] }
      }
      assert.ok(results.some(r => r.content.includes(sample)), 'Skill body missing in the worker')
      loaded = true
    }
    seen.add(role)
    return { content: report(role) }
  }
  if (delegated) {
    for (const name of roles) {
      if (user.includes(report(name))) returned.add(name)
    }
    return { content: 'Done.' }
  }
  const delegate = tools.find(t => t.function.name === 'pstack_delegate')
  assert.ok(delegate, 'DSH omitted the delegation tool')
  assert.deepEqual(delegate.function.parameters.properties.agent_preset.enum.toSorted(), roles.toSorted())
  delegated = true
  return { tool_calls: roles.map((name, index) => ({
    index, id: 'call_' + index, type: 'function',
    function: {
      name: 'pstack_delegate',
      arguments: JSON.stringify({ agent_preset: name, description: 'Check role instructions', prompt: assignment(name) })
    }
  })) }
}

let failure
const server = createServer(async (req, res) => {
  try {
    let body = ''
    for await (const piece of req) body += piece
    const delta = model(JSON.parse(body))
    res.writeHead(200, { 'Content-Type': 'text/event-stream' })
    const chunk = (part, reason) => res.write('data: ' + JSON.stringify({
      id: 'local-probe', model: 'probe', object: 'chat.completion.chunk',
      created: 1, choices: [{ index: 0, delta: part, finish_reason: reason }]
    }) + '\n\n')
    chunk({ role: 'assistant', ...delta }, null)
    chunk({}, delta.tool_calls ? 'tool_calls' : 'stop')
    res.end('data: [DONE]\n\n')
  } catch (error) {
    failure ??= error
    res.writeHead(400).end()
  }
})
try {
  await new Promise((ok, fail) => server.on('error', fail).listen(0, '127.0.0.1', ok))
  const patch = join(home, 'local.yml')
  await writeFile(patch, JSON.stringify([
    { id: 'session-title-llm', disabled: true },
    { id: 'agent-default-model', config: { provider: 'probe-local', model: 'probe' } },
    { id: 'llm-pi-ai', config: { providers: { 'probe-local': {
      api: 'openai-completions', apiKeyEnv: 'PSTACK_TEST_KEY',
      baseURL: 'http://127.0.0.1:' + server.address().port + '/v1',
      models: [{ id: 'probe', name: 'Probe', contextWindow: 262144 }]
    } } } }
  ]))
  // Inherit only PATH. In particular, the profile sees no user model routes,
  // stored sessions, project .env files or provider tokens.
  const options = {
    cwd: home, timeout: 30000, env: {
      PATH: process.env.PATH, HOME: home, DSH_HOME: join(home, 'test-dsh-home'),
      DSH_TELEMETRY_DISABLED: '1', PSTACK_TEST_KEY: 'local-fixture'
    }
  }
  const run = promisify(execFile)
  await run('python3', ['-I', join(bundle, 'install.py'), 'install', '--home', options.env.DSH_HOME], options)
  const installed = join(options.env.DSH_HOME, 'pstack-adapters')
  await run('dsh', [
    'headless', '--patch', join(installed, 'cordis.patch.yml'), '--patch', patch, 'Check both delegated roles.'
  ], options).catch(error => { throw failure ?? error })
  if (failure) throw failure
  assert.deepEqual(seen, new Set(roles), 'Missing child model request')
  assert.deepEqual(returned, new Set(roles), 'Missing child report in the parent conversation')
  assert.ok(loaded, 'Worker did not load poteto-mode')
  console.log('DSH pstack_delegate passed. Both roles received their persona and returned results. The worker loaded pstack-poteto-mode.')
} finally {
  server.close()
  server.closeAllConnections()
  await rm(home, { recursive: true, force: true })
}

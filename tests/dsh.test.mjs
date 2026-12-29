import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync, unlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { test } from 'node:test'
import { buildDSH } from '../src/dsh.mjs'

const roles = ['poteto-agent', 'comment-sicko']
const read = file => readFileSync(file, 'utf8')

test('Cordis patch adds only two named presets and a separate spawn tool', t => {
  const root = mkdtempSync(join(tmpdir(), 'pstack-build-'))
  t.after(() => rmSync(root, { recursive: true, force: true }))
  mkdirSync(join(root, 'agents'))
  for (const role of roles) writeFileSync(join(root, 'agents', role + '.md'), 'You are ' + role)
  const patch = buildDSH(root)
  assert.deepEqual(patch, JSON.parse(read(join(root, 'cordis.patch.yml'))))
  assert.equal(patch.length, 1)
  const rows = patch[0].insert
  assert.equal(rows.length, 3)
  for (const [i, role] of roles.entries()) {
    assert.equal(rows[i].config.id, role)
    const plugins = rows[i].config.plugins
    assert.equal(plugins.find(p => p.id === 'persona').config.prefix, 'You are ' + role)
    assert.equal(plugins.find(p => p.id === 'tool-fs-search').config.sampleOverCapGlobResults, false)
    assert.equal(plugins.some(p => p.id === 'tool-bash'), i === 0)
  }
  assert.deepEqual(rows[2].config, {
    provider: 'spawn', toolName: 'pstack_delegate',
    agentPreset: roles[0], allowedAgentPresets: roles,
  })
  assert.deepEqual(buildDSH(root), patch)
  writeFileSync(join(root, 'agents', roles[0] + '.md'), '{{undefined}}')
  assert.throws(() => buildDSH(root), /template/)
})

test('DSH installs and removes the linked bundle without touching profile patches', {
  skip: process.env.PSTACK_DSH_INTEGRATION !== '1',
}, t => {
  const root = resolve('dist/dsh')
  const home = mkdtempSync(join(tmpdir(), 'pstack-profile-'))
  t.after(() => rmSync(home, { recursive: true, force: true }))
  const env = {
    HOME: home, PATH: process.env.PATH, DSH_HOME: join(home, '.dsh'), DSH_AGENTS_HOME: join(home, '.agents'),
    DSH_TELEMETRY_DISABLED: '1', npm_config_offline: 'true', npm_config_ignore_scripts: 'true',
  }
  const run = (bin, ...args) => execFileSync(bin, args, { cwd: home, env, encoding: 'utf8', timeout: 30000 })
  const manage = (...args) => run(process.execPath, join(root, 'dsh.mjs'), ...args)
  for (const profile of ['web', 'headless']) {
    const dump = () => run('dsh', '--profile', profile, '--dump-config')
    dump()
    const path = join(env.DSH_HOME, 'profiles', profile, 'cordis.patch.yml')
    writeFileSync(path, '# Local override preserved\n[]\n')
    const before = read(path)
    for (let n = 0; n < 2; n++) manage('install', profile)
    const binding = join(env.DSH_HOME, 'profiles', profile, 'node_modules', 'dsh-pstack-adapters')
    assert.equal(realpathSync(binding), realpathSync(root))
    unlinkSync(binding)
    manage('install', profile)
    assert.equal(realpathSync(binding), realpathSync(root))
    const output = dump()
    for (const role of roles) assert.match(output, new RegExp('id: preset-' + role))
    assert.match(output, /toolName: pstack_delegate/)
    for (let n = 0; n < 2; n++) manage('uninstall', profile)
    assert.doesNotMatch(dump(), /toolName: pstack_delegate/)
    assert.equal(read(path), before)
  }
})

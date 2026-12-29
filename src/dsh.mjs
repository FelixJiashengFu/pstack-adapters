import { strict as assert } from 'node:assert'
import { execFileSync } from 'node:child_process'
import { existsSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { homedir, tmpdir } from 'node:os'
import { delimiter, dirname, join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const bundleName = 'dsh-pstack-adapters'
const roles = ['poteto-agent', 'comment-sicko']
const toolName = 'pstack_delegate'
const read = path => readFileSync(path, 'utf8')
const json = value => JSON.stringify(value, null, 2) + '\n'

function plugin(id, config, pkg = id) {
  return { id, name: '@deepseek-ai/dsh-' + pkg, ...(config && { config }) }
}

export function buildDSH(root = here, version = '0.2.2') {
  const presets = roles.map((id, i) => {
    const prefix = read(join(root, 'agents', id + '.md')).trim()
    assert(prefix && !prefix.includes('{{'), 'Missing persona or unresolved DSH template in ' + id)
    const plugins = [
      plugin('persona', { prefix }),
      plugin('agent-instructions', { maxBytes: 65536 }),
      plugin('tool-fs'), plugin('tool-fs-search', { sampleOverCapGlobResults: false }),
      plugin('skill-filesystem'), plugin('tool-skill'),
    ]
    if (id === 'poteto-agent') plugins.push(plugin('tool-bash'))
    return plugin('preset-' + id, {
      id, name: 'pstack · ' + id, order: 80 + i,
      description: i ? 'Review comments and preserve scientific context.' : 'Implement and verify a scoped engineering task.',
      plugins,
    }, 'agent-preset')
  })
  const delegate = plugin('pstack-delegate', {
    provider: 'spawn', toolName, agentPreset: roles[0], allowedAgentPresets: roles,
  }, 'tool-subagent')
  const patch = [{ insert: [...presets, delegate] }]
  writeFileSync(join(root, 'cordis.patch.yml'), json(patch))
  const labels = {
    en: ['pstack agents', 'Delegate scoped implementation and comment review with pstack_delegate.'],
    zh: ['pstack 子代理', '用 pstack_delegate 分派工程任务和注释审查，保留科学计算所需的说明。'],
  }
  mkdirSync(join(root, 'locale'), { recursive: true })
  for (const [lang, [title, description]] of Object.entries(labels)) {
    writeFileSync(join(root, 'locale', lang + '.json'), json({meta: { title, description }}))
  }
  writeFileSync(join(root, 'icon.svg'), '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect x="1" y="1" width="46" height="46" rx="12" fill="#133b52"/><path d="M24 13v9H12v11m12-11h12v11" fill="none" stroke="#e3f5fe" stroke-width="4"/><g fill="#54e2b7"><circle cx="24" cy="12" r="5"/><circle cx="12" cy="34" r="5"/><circle cx="36" cy="34" r="5"/></g></svg>\n')
  writeFileSync(join(root, 'package.json'), json({
    name: bundleName, version, private: true, type: 'module', license: 'MIT',
    description: labels.en[1], engines: { dsh: '^0.4.0-rc.1' },
    exports: { './locale/*.json': './locale/*.json', './icon': './icon.svg' },
    dsh: { bundle: { patch: './cordis.patch.yml' } },
  }))
  return patch
}

function dshPath() {
  const bin = (process.env.PATH || '').split(delimiter).filter(Boolean)
    .map(dir => join(dir, 'dsh')).find(path => existsSync(path))
  assert(bin, 'No dsh executable on PATH')
  return realpathSync(bin)
}

export async function verifyDSH(root = here) {
  const home = mkdtempSync(join(tmpdir(), 'pstack-dsh-'))
  try {
    const cli = dshPath()
    const env = { HOME: home, PATH: process.env.PATH, DSH_HOME: join(home, '.dsh'), DSH_AGENTS_HOME: join(home, '.agents') }
    const run = (...args) => execFileSync(cli, args, { cwd: home, env, encoding: 'utf8', timeout: 30000 })
    const version = run('--version').trim()
    const req = createRequire(cli)
    const { FileSystemSkillProvider } = await import(pathToFileURL(req.resolve('@deepseek-ai/dsh-skill-filesystem')))
    const { Context } = await import(pathToFileURL(req.resolve('@deepseek-ai/cordis')))
    const ctx = new Context()
    const provider = new FileSystemSkillProvider(ctx, {
      signal: new AbortController().signal, invalidate() {},
    }, { includeDefaultRoots: false, customSkillDirs: [join(root, 'skills')], watch: false })
    try {
      const found = await provider.list({})
      assert(Array.isArray(found), 'Incomplete skill scan')
      assert.equal(new Set(found.map(entry => entry.name)).size, 60)
      for (const entry of found) {
        assert.match(entry.name, /^pstack-/)
        assert((await provider.get(entry, {}))?.content?.trim(), 'Missing skill ' + entry.name)
      }
    } finally { await provider.dispose() }
    const yaml = req('yaml')
    for (const profile of ['headless', 'web']) {
      const view = run('--profile', profile, '--patch', join(root, 'cordis.patch.yml'), '--dump-config')
      const rows = yaml.parse(view, { logLevel: 'error' })
      for (const role of roles) {
        const presets = rows.filter(row => row.config?.id === role && !row.disabled)
        assert.equal(presets.length, 1)
        const text = presets[0].config.plugins.find(p => p.id === 'persona').config.prefix
        assert.equal(text, read(join(root, 'agents', role + '.md')).trim())
      }
      const tools = rows.filter(row => row.config?.toolName === toolName && !row.disabled)
      assert.equal(tools.length, 1)
      assert.deepEqual(tools[0].config.allowedAgentPresets, roles)
      assert.equal(tools[0].config.provider, 'spawn')
    }
    console.log('DSH ' + version + ' · 60 skills loaded · web & headless patches composed · 2 roles · ' + toolName)
  } finally { rmSync(home, { recursive: true, force: true }) }
}

export function manageDSH(action, profile, root = here) {
  assert(['install', 'uninstall'].includes(action))
  assert(['web', 'headless', 'desktop'].includes(profile), 'Specify web, headless or desktop')
  let cli
  if (profile === 'desktop') {
    assert(process.platform === 'darwin', 'Use Plugins → Add plugin inside the desktop app on this platform.')
    const mac = '/Applications/DeepSeek Harness.app/Contents'
    cli = join(mac, 'Resources/runtime/cli/bin/dsh')
    assert(existsSync(cli), 'Install the desktop app in /Applications, or add this directory in Plugins.')
    const processes = execFileSync('/bin/ps', ['-A', '-o', 'comm='], {encoding:'utf8'})
    assert(!processes.includes(mac + '/MacOS/DeepSeek Harness'), 'Quit the desktop app first or use its Plugins page.')
  } else cli = dshPath()
  const profileRoot = join(process.env.DSH_HOME || join(homedir(), '.dsh'), 'profiles', profile)
  const manifest = join(profileRoot, 'package.json')
  const binding = join(profileRoot, 'node_modules', bundleName)
  const linked = lstatSync(binding, {throwIfNoEntry:false})
  if (linked) {
    assert(linked.isSymbolicLink() && realpathSync(binding) === realpathSync(root),
      'A different bundle occupies this profile. Manage it through DSH instead.')
  }
  const pkg = existsSync(manifest) ? JSON.parse(read(manifest)) : {}
  const source = pkg.dependencies?.[bundleName]
  if (source !== undefined) {
    assert(source.startsWith('link:') && realpathSync(resolve(profileRoot, source.slice(5))) === realpathSync(root),
      'A different installation exists. Manage it through DSH instead.')
    if (action === 'install') {
      assert(pkg.dsh?.profile?.bundles?.includes(bundleName), 'Installed but disabled. Review the profile before enabling.')
      if (linked) return
    }
  } else if (action === 'uninstall') return
  const args = action === 'install' ? ['add', realpathSync(root)] : ['remove', bundleName]
  execFileSync(cli, ['plugin', '--profile', profile, ...args], { stdio: 'inherit' })
  const current = JSON.parse(read(manifest))
  assert.equal(current.dsh.profile.bundles.includes(bundleName), action === 'install')
  if (action === 'install') assert.equal(realpathSync(binding), realpathSync(root))
}

if (process.argv[1] && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [, , action, arg] = process.argv
  if (action === 'build') buildDSH(here, arg)
  else if (action === 'verify') await verifyDSH()
  else if (action === 'install' || action === 'uninstall') manageDSH(action, arg)
  else throw new Error('Usage: node dsh.mjs build [version] | verify | install <web|headless|desktop> | uninstall <web|headless|desktop>')
}

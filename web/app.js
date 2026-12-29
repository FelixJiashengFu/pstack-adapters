'use strict'
const byId = id => document.getElementById(id)
const all = selector => Array.from(document.querySelectorAll(selector))
const { items, notes, hosts, license } = JSON.parse(byId('data').textContent)
const mobile = matchMedia('(max-width: 900px)')
const groups = { playbooks: ['工作流', 'PLAYBOOK'], skills: ['技能', 'SKILL'], roles: ['角色', 'ROLE'] }
const first = items[0]
const query = byId('query')
const library = byId('library')
const help = byId('helpPanel')
const output = byId('output')
const task = byId('task')
const pinned = byId('bookmark')
const favoriteButton = byId('favorites')
const host = byId('host')
const preview = byId('original')
const bySlug = new Map(items.map(item => [item.slug, item]))
const counters = {}
const normalize = value => value.normalize('NFKC').toLowerCase().replace(/[\s_-]+/g, '')
const index = items.map(item => {
  const number = counters[item.group] = (counters[item.group] || 0) + 1
  const fields = [item.slug, item.title, item.english, item.summary, item.zh, item.en]
  return {item, ordinal:String(number).padStart(2, '0'), search:fields.map(normalize).join('\n')}
})

function read(key, fallback) {
  try { return JSON.parse(localStorage.getItem('pstack.' + key)) || fallback }
  catch { return fallback }
}
function write(key, value) {
  try { localStorage.setItem('pstack.' + key, JSON.stringify(value)); return true }
  catch { return false }
}

let english = read('language', 'zh') === 'en'
const t = (zh, en) => english ? en : zh
const stored = read('favorites', [])
const saved = new Set(Array.isArray(stored) ? stored : [])
const findItem = () => bySlug.get(location.hash.slice(1)) || first
let active = findItem()
let group = active.group
let favorites = false
let short = false
let dialog = null
let availability = location.protocol === 'file:' ? 'local' : 'manual'
let priorFocus
let timer
let cleared = ''
let showingExample = false
const title = item => t(item.title, item.english)
const pressed = (node, value) => node.setAttribute('aria-pressed', String(value))
function label(node, value) {
  node.title = value
  node.setAttribute('aria-label', value)
}
function toast(message) {
  clearTimeout(timer)
  byId('toast').textContent = message
  timer = setTimeout(() => { byId('toast').textContent = '' }, 3300)
}
function span(className, text) {
  const node = document.createElement('span')
  node.className = className
  node.textContent = text
  return node
}
function icon(name) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  const use = document.createElementNS(svg.namespaceURI, 'use')
  use.setAttributeNS('http://www.w3.org/1999/xlink', 'xlink:href', '#' + name)
  svg.setAttribute('class', 'icon')
  svg.setAttribute('aria-hidden', 'true')
  svg.appendChild(use)
  return svg
}
function showRows() {
  const filter = query.value.normalize('NFKC').trim().toLowerCase().replace(/^(?:\/skill:|[/$])/, '')
  const terms = filter.split(/\s+/).map(normalize)
  const visible = index.filter(({item, search}) => {
    if (favorites && !saved.has(item.slug)) return false
    if (!filter) return favorites || item.group === group
    return terms.every(term => search.includes(term))
  })
  all('[data-group]').forEach(btn => pressed(btn, !favorites && !filter && btn.dataset.group === group))
  pressed(favoriteButton, favorites)
  byId('matches').hidden = !(favorites || filter)
  byId('matches').textContent = (favorites ? t('收藏', 'Saved') : t('搜索结果', 'Matches')) + ' · ' + visible.length
  const rows = byId('rows')
  rows.textContent = ''
  if (!visible.length) {
    const message = favorites && !filter
      ? t('还没有收藏。点标题旁的书签即可收藏。', 'No saved items yet. Tap the bookmark beside a title to save it.')
      : t('没有找到匹配项。试试「测试」或 bug。', 'No results. Try “test” or “bug”.')
    rows.appendChild(span('empty', message))
  }
  const fragment = document.createDocumentFragment()
  visible.forEach(({item, ordinal}) => {
    const row = document.createElement('button')
    row.dataset.slug = item.slug
    const code = (favorites || filter) ? groups[item.group][english ? 1 : 0] : ordinal
    row.appendChild(span('number', code))
    const entry = span('entry', title(item))
    entry.appendChild(span('slug', item.slug))
    row.appendChild(entry)
    if (item === active) {
      row.className = 'current'
      row.setAttribute('aria-current', 'true')
      row.appendChild(icon('arrow'))
    } else if (saved.has(item.slug)) row.appendChild(icon('save'))
    row.onclick = () => select(item)
    fragment.appendChild(row)
  })
  rows.appendChild(fragment)
}
function shortcuts() {
  const bar = byId('shortcuts')
  bar.textContent = ''
  for (const [slug, zh, en] of [['bug-fix','修复 Bug','Bug fix'],['feature','开发功能','Feature'],['pstack-interrogate','代码审查','Review']]) {
    const button = document.createElement('button')
    button.textContent = t(zh, en)
    pressed(button, active.slug === slug)
    button.onclick = () => select(bySlug.get(slug))
    bar.appendChild(button)
  }
  const more = document.createElement('button')
  more.textContent = t('全部 84', 'All 84')
  more.appendChild(icon('arrow'))
  more.onclick = () => {
    favorites = false
    query.value = ''
    group = active.group
    showRows()
    openLibrary()
  }
  bar.appendChild(more)
}
function select(item, historyChange = true) {
  if (item === active && historyChange && dialog) return dismiss()
  const replacePanel = dialog && history.state && history.state.pstackPanel === dialog.id
  active = item
  group = item.group
  closeDialog()
  if (historyChange && location.hash !== '#' + item.slug) {
    try { history[replacePanel ? 'replaceState' : 'pushState'](null, '', '#' + item.slug) }
    catch { location.hash = item.slug }
  }
  byId('full').open = false
  byId('attach').checked = false
  render()
  byId('heading').focus({ preventScroll: true })
  window.scrollTo(0, 0)
}
function suggestion() {
  return active.example[english ? 1 : 0]
}
let sizing = false
function fitOutput() {
  if (sizing) return
  sizing = true
  requestAnimationFrame(() => {
    sizing = false
    output.style.height = 'auto'
    output.style.height = Math.min(output.scrollHeight + 2, 380) + 'px'
  })
}
function countCharacters(text) {
  let length = 0
  for (const _ of text) length++
  return length
}
function compose() {
  const name = active.slug
  let instruction = t(active.zh, active.en)
  if (short) {
    const invocation = {
      playbooks: t('请使用 pstack-poteto-mode，按 ' + name + ' 工作流处理。', 'Use pstack-poteto-mode with the ' + name + ' playbook.'),
      skills: t('请使用 ' + name + ' 技能。', 'Use the ' + name + ' skill.'),
      roles: t('请将上述任务交给 ' + name + '。若无法委派，请明确说明。', 'Delegate the task above to ' + name + '. Disclose if delegation is unavailable.')
    }
    instruction = invocation[active.group]
  }
  const goal = task.value.trim() || t('［在此填写任务、材料和预期结果］', '[Describe the task, inputs and expected result here]')
  const readOnly = byId('readonly').checked
  const scope = readOnly
    ? t('全程只读。仅提供分析和建议。下文中涉及修改、发布、发送或删除的步骤只列计划，不执行。', 'Read only. Give analysis and recommendations. Treat all changes, publications, messages and deletions below as plans only.')
    : t('仅在明确授权的范围内操作。发布、删除或外发前确认已获授权。', 'Stay within the authorized scope. Confirm authorization before publishing, deleting or sending anything.')
  const parts = readOnly ? [scope, goal, instruction] : [goal, instruction, scope]
  if (!short) parts.push(t('只报告实际完成的检查。缺少工具、资料或权限时，说明限制并给出可执行的验证步骤。', 'Report only checks actually run. If tools, evidence or permissions are missing, explain the limits and give a practical verification step.'))
  if (byId('attach').checked) parts.push(t('以下为参考指令，以前述任务范围和限制为准。', 'Reference instructions follow. The scope and restrictions above take precedence.'), preview.textContent)
  output.value = parts.join('\n\n')
  fitOutput()
  byId('size').textContent = countCharacters(output.value) + t(' 字符', ' chars')
  byId('example').textContent = task.value ? t('清空', 'Clear') :
    cleared ? t('撤销清空', 'Undo clear') : t('填入示例', 'Use example')
  pressed(byId('chat'), !short)
  pressed(byId('installed'), short)
}
function downloadPrompt(event) {
  const link = event.currentTarget
  try {
    const url = URL.createObjectURL(new Blob([output.value], { type:'text/plain;charset=utf-8' }))
    link.href = url
    link.download = active.slug + '.txt'
    setTimeout(() => {
      if (link.href === url) link.href = '#output'
      URL.revokeObjectURL(url)
    }, 30000)
  } catch {
    event.preventDefault()
    toast(t('当前浏览器无法下载，请复制提示词', 'Download unavailable. Copy the prompt instead.'))
  }
}
async function copyPrompt() {
  const value = output.value
  try {
    await navigator.clipboard.writeText(value)
  } catch {
    output.focus()
    output.select()
    output.setSelectionRange(0, value.length)
    let copied = false
    try { copied = document.execCommand('copy') } catch {}
    if (!copied) {
      output.scrollIntoView({block:'center'})
      toast(t('请长按预览框，全选后复制', 'Long-press the preview, select all and copy'))
      return
    }
  }
  toast(t('已复制，可粘贴到 AI 助手', 'Copied. Paste into your AI assistant.'))
}
function render() {
  document.documentElement.lang = t('zh-Hans', 'en')
  document.title = title(active) + ' · pstack'
  all('[data-en]').forEach(node => {
    if (!node.dataset.zh) node.dataset.zh = node.textContent
    node.textContent = t(node.dataset.zh, node.dataset.en)
  })
  byId('language').textContent = t('EN', '中')
  label(byId('language'), t('English', '简体中文'))
  label(byId('guide'), t('使用指南', 'Guide'))
  label(byId('download'), t('下载 TXT', 'Download TXT'))
  label(output, t('提示词预览', 'Prompt preview'))
  label(favoriteButton, t('仅看收藏', 'Saved only'))
  all('.dismiss').forEach(btn => label(btn, t('关闭', 'Close')))
  query.placeholder = t('搜索全部内容', 'Search the library')
  query.setAttribute('aria-label', query.placeholder)
  task.placeholder = t('例如，', 'For example, ') + suggestion()
  if (showingExample) task.value = suggestion()
  const selected = index.find(row => row.item === active)
  byId('category').textContent = groups[active.group][1] + '   /   ' + selected.ordinal + '   ·   ' + active.slug.replace(/^pstack-/, '')
  byId('heading').textContent = title(active)
  byId('intro').textContent = t(active.summary, active.en.split('. ')[0].replace(/\.$/, '') + '.')
  pressed(pinned, saved.has(active.slug))
  label(pinned, saved.has(active.slug) ? t('取消收藏', 'Remove bookmark') : t('收藏', 'Bookmark'))
  preview.textContent = (notes[active.note] || '') + active.full
  showRows()
  shortcuts()
  compose()
  installGuide()
  showAvailability()
}
function showAvailability(state = availability) {
  availability = state
  const messages = {
    local: t('本地文件 · 可离线使用', 'Offline file'),
    manual: t('缓存不可用，建议下载', 'No cache. Download a copy.'),
    checking: t('正在准备离线内容', 'Preparing offline access'),
    ready: t('已缓存 · 可离线使用', 'Available offline')
  }
  const status = byId('offlineState')
  status.dataset.offline = state
  status.textContent = messages[state]
}
async function enableOffline() {
  if (!('serviceWorker' in navigator)) return
  showAvailability('checking')
  try {
    const service = navigator.serviceWorker
    const installed = service.controller
    const check = async () => {
      try {
        const cached = await caches.match(new URL('./index.html', location.href).href)
        showAvailability(cached && service.controller ? 'ready' : 'manual')
      } catch { showAvailability('manual') }
    }
    service.addEventListener('controllerchange', () => {
      check()
      if (installed) toast(t('新版已缓存，刷新后生效', 'Update ready. Refresh to use it.'))
    })
    if (installed) await check()
    const registration = await service.register('./sw.js')
    if (registration.active) await check()
    const worker = registration.installing || registration.waiting
    if (worker) {
      worker.addEventListener('statechange', () => {
        if (worker.state === 'activated') check()
        if (worker.state === 'redundant' && !service.controller) showAvailability('manual')
      })
    } else if (!registration.active) showAvailability('manual')
  } catch {
    if (availability !== 'ready') showAvailability('manual')
  }
}
function openDialog(node, target, remember = true) {
  if (remember) {
    try { history.pushState({pstackPanel:node.id}, '', location.href) } catch {}
  }
  priorFocus = document.activeElement
  dialog = node
  dialog.hidden = false
  dialog.classList.add('open')
  dialog.setAttribute('role', 'dialog')
  dialog.setAttribute('aria-modal', 'true')
  document.querySelector('.veil').hidden = false
  document.body.style.overflow = 'hidden'
  target.focus()
}
function closeDialog() {
  if (!dialog) return
  if (dialog === help) dialog.hidden = true
  else {
    dialog.removeAttribute('role')
    dialog.removeAttribute('aria-modal')
  }
  dialog.classList.remove('open')
  dialog = null
  document.querySelector('.veil').hidden = true
  document.body.style.overflow = ''
  if (priorFocus) priorFocus.focus({ preventScroll:true })
}
function dismiss() {
  if (dialog && history.state && history.state.pstackPanel === dialog.id) history.back()
  else closeDialog()
}
function openLibrary() {
  openDialog(library, library.querySelector('.dismiss'))
  const row = library.querySelector('.current')
  if (row) row.scrollIntoView({ block:'nearest' })
}
function installGuide() {
  const id = host.value
  const special = id === 'dsh' || id === 'antigravity'
  const kind = special ? id : 'universal'
  const native = special || hosts.some(([key,, roles]) => key === id && roles)
  byId('compat').textContent = native
    ? t('含 60 个技能和 2 份原生角色定义。委派能力取决于宿主。', 'Includes 60 skills and two agent definitions. Delegation depends on the host.')
    : t('含 60 个技能。角色按内置说明在当前会话执行。', 'Includes 60 skills. Use the two role briefs in the current session.')
  const link = byId('package')
  link.href = release.replace('pstack-browser-', 'pstack-' + kind + '-').replace('.html', '.zip')
  link.textContent = t('下载 ', 'Download ') + link.href.split('/').pop() + ' ↗'
  byId('installHint').textContent = special
    ? t('解压后在包内运行。', 'Run inside the extracted package.')
    : t('解压后在包内运行。请将 /path/to/project 换成实际项目路径。', 'Run inside the extracted package. Replace /path/to/project with the project path.')
  if (id === 'dsh') byId('installHint').textContent += t(' 下方先安装技能。请按仓库 DSH 指南为所用配置启用委派。', ' For delegation, also attach the profile as described in the DSH guide.')
  const commands = {
    dsh: 'python3 install.py install --dry-run\npython3 install.py install\npython3 install.py check',
    antigravity: 'agy plugin validate . --strict --json\nagy plugin install "$PWD"\nagy agents'
  }
  byId('command').textContent = commands[id] || ['install', 'check'].map(action =>
    'python3 install.py ' + action + ' ' + id + ' --project "/path/to/project"').join('\n')
}
for (const [id, name] of [...hosts, ['antigravity','Google Antigravity'], ['dsh','DeepSeek Harness']]) {
  host.add(new Option(name, id))
}
host.value = 'codex'
host.onchange = installGuide
const release = byId('offline').href
byId('license').textContent = license
byId('language').onclick = () => { english = !english; write('language', t('zh', 'en')); render() }
byId('copyBtn').onclick = copyPrompt
byId('download').onclick = downloadPrompt
byId('download').hidden = !(window.URL && URL.createObjectURL)
byId('browse').onclick = openLibrary
byId('guide').onclick = () => {
  openDialog(help, help.querySelector('.dismiss'))
  help.querySelector('.guide-body').scrollTop = 0
}
byId('about').onclick = () => {
  openDialog(help, host)
  byId('desktop').scrollIntoView({block:'start'})
}
document.querySelector('.veil').onclick = dismiss
all('.dismiss').forEach(btn => { btn.onclick = dismiss })
document.addEventListener('keydown', event => {
  if (!dialog) return
  if (event.key === 'Escape') dismiss()
  else if (event.key === 'Tab') {
    const nodes = Array.from(dialog.querySelectorAll('button, a[href], input, select, summary')).filter(node => node.getClientRects().length)
    const first = nodes[0], last = nodes[nodes.length - 1]
    if ((event.shiftKey && document.activeElement === first) || (!event.shiftKey && document.activeElement === last)) {
      event.preventDefault()
      const target = event.shiftKey ? last : first
      target.focus()
    }
  }
})
window.addEventListener('resize', () => {
  if (!mobile.matches && dialog === library) dismiss()
  fitOutput()
})
function restoreNavigation() {
  closeDialog()
  if (active !== findItem()) select(findItem(), false)
  const panel = history.state && history.state.pstackPanel
  if (panel === help.id) openDialog(help, help.querySelector('.dismiss'), false)
  if (panel === library.id && mobile.matches) openDialog(library, library.querySelector('.dismiss'), false)
}
window.addEventListener('hashchange', () => { if (active !== findItem()) select(findItem(), false) })
window.addEventListener('popstate', restoreNavigation)
all('[data-group]').forEach(btn => {
  btn.onclick = () => {
    favorites = false
    group = btn.dataset.group
    query.value = ''
    showRows()
    byId('rows').scrollTop = 0
  }
})
query.oninput = () => { showRows(); byId('rows').scrollTop = 0 }
favoriteButton.onclick = () => { favorites = !favorites; showRows() }
pinned.onclick = () => {
  if (saved.has(active.slug)) saved.delete(active.slug)
  else saved.add(active.slug)
  const persisted = write('favorites', Array.from(saved))
  render()
  if (!persisted) toast(t('收藏仅在本页有效', 'Bookmarks will last for this page only'))
}
byId('example').onclick = () => {
  if (task.value) {
    cleared = showingExample ? '' : task.value
    showingExample = false
    task.value = ''
  } else {
    showingExample = !cleared
    task.value = cleared || suggestion()
    cleared = ''
  }
  compose()
}
task.oninput = () => { showingExample = false; cleared = ''; compose() }
byId('chat').onclick = () => { short = false; compose() }
byId('installed').onclick = () => { short = true; compose() }
byId('readonly').onchange = compose
byId('attach').onchange = compose
render()
restoreNavigation()
if (location.protocol === 'https:' || location.hostname === '127.0.0.1' || location.hostname === 'localhost') {
  byId('shortcutTip').hidden = false
  byId('offline').href = './index.html'
  byId('offline').download = release.split('/').pop()
  const manifest = document.createElement('link')
  manifest.rel = 'manifest'
  manifest.href = './manifest.webmanifest'
  document.head.appendChild(manifest)
  const touchIcon = document.createElement('link')
  touchIcon.rel = 'apple-touch-icon'
  touchIcon.href = './icon-192.png'
  document.head.appendChild(touchIcon)
  enableOffline()
}

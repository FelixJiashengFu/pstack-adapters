const { test, before, after } = require('node:test')
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { createServer } = require('node:http')
const { join, resolve } = require('node:path')
const { pathToFileURL } = require('node:url')
const playwright = require('playwright')
const axe = require('axe-core')

const root = resolve(__dirname, '../dist')
const version = JSON.parse(readFileSync(join(root, 'universal/upstream.json'))).version
const standalone = pathToFileURL(join(root, 'pstack-browser-' + version + '.html')).href
const types = { 'index.html': 'text/html; charset=utf-8', 'icon.svg': 'image/svg+xml',
  'icon-192.png':'image/png', 'icon-512.png':'image/png',
  'sw.js': 'text/javascript', 'manifest.webmanifest': 'application/manifest+json' }
const server = createServer((req, res) => {
  const name = req.url.replace(/^\/pstack-adapters\//, '') || 'index.html'
  if (!Object.hasOwn(types, name)) return res.writeHead(404).end()
  res.setHeader('Content-Type', types[name])
  res.end(readFileSync(join(root, 'web', name)))
})
let browser, base
const engine = process.env.ENGINE || 'chromium'
before(async () => {
  browser = await playwright[engine].launch({channel: process.env.CHROME_CHANNEL})
  await new Promise(done => server.listen(0, '127.0.0.1', done))
  base = 'http://127.0.0.1:' + server.address().port + '/pstack-adapters/'
})
after(async () => {
  if (browser) await browser.close()
  server.close()
})

async function open(t, width, height, url = base, init) {
  const page = await browser.newPage({viewport: {width, height}, isMobile: width < 901, hasTouch: width < 901})
  const errors = []
  page.setDefaultTimeout(8000)
  page.on('pageerror', error => errors.push(error.message))
  t.after(async () => {
    await page.close()
    assert.deepEqual(errors, [])
  })
  if (init) await page.addInitScript(init)
  await page.goto(url)
  await page.waitForSelector('#heading:not(:empty)')
  return page
}

async function checkA11y(page) {
  await page.addScriptTag({content:axe.source})
  const result = await page.evaluate(async () => {
    const report = await window.axe.run({runOnly: {type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})
    return report.violations.map(v => [v.id, v.nodes.slice(0, 3).map(n => [n.target, n.failureSummary])])
  })
  assert.deepEqual(result, [])
}

test('84 entries, bilingual prompts, long titles and narrow screens', async t => {
  const page = await open(t, 320, 640)
  const inventory = await page.evaluate(() => {
    const result = {counts:[], failures:[]}
    for (const button of document.querySelectorAll('[data-group]')) {
      button.click()
      const ids = Array.from(document.querySelectorAll('[data-slug]'), e => e.dataset.slug)
      result.counts.push(ids.length)
      for (const id of ids) {
        document.querySelector('[data-slug="' + id + '"]').click()
        for (let i = 0; i < 2; i++) {
          document.getElementById('language').click()
          const output = document.getElementById('output').value
          const full = document.getElementById('original').textContent
          const info = document.querySelector('.cover-info')
          const cover = document.querySelector('.cover')
          if (document.documentElement.scrollWidth > innerWidth || info.scrollWidth > info.clientWidth + 1 ||
              cover.scrollWidth > cover.clientWidth + 1 || !full.trim() ||
              output.length < 60 || output.includes('undefined')) result.failures.push([id, i])
        }
      }
    }
    return result
  })
  assert.deepEqual(inventory.counts, [22,60,2])
  assert.deepEqual(inventory.failures, [])
})

test('phone search, selection, bookmarks, privacy, mode changes, TXT, deep links', async t => {
  const page = await open(t, 390, 844)
  await checkA11y(page)
  await page.tap('#browse')
  await checkA11y(page)
  await page.fill('#query', 'no-such-endpoint')
  assert.ok(await page.locator('.empty').isVisible())
  await page.fill('#query', '注释')
  await page.tap('[data-slug=pstack-no-comments]')
  assert.equal(await page.textContent('#heading'), '审查代码注释')
  assert.match(page.url(), /#pstack-no-comments$/)
  await page.tap('#bookmark')
  await page.tap('#example')
  assert.ok((await page.inputValue('#task')).length)
  const userText = '个人测试内容 <script>不可执行</script> & 温度 °F'
  await page.fill('#task', userText)
  await page.tap('#example')
  assert.equal(await page.inputValue('#task'), '')
  await page.tap('#example')
  assert.equal(await page.inputValue('#task'), userText)
  await page.check('#readonly')
  await page.tap('#installed')
  const text = await page.inputValue('#output')
  assert.ok(text.includes(userText) && text.includes('全程只读') && text.includes('pstack-no-comments'))
  await page.tap('#full summary')
  await page.check('#attach')
  assert.ok((await page.inputValue('#output')).includes('Comment review'))
  await page.tap('#language')
  assert.ok((await page.inputValue('#output')).includes('Read only'))
  assert.equal(await page.inputValue('#task'), userText)
  await page.tap('#chat')
  const download = page.waitForEvent('download')
  await page.tap('#download')
  const file = await download
  assert.equal(file.suggestedFilename(), 'pstack-no-comments.txt')
  assert.equal(readFileSync(await file.path(), 'utf8'), await page.inputValue('#output'))
  assert.ok(!page.url().includes('script'))
  assert.ok(!await page.evaluate(() => JSON.stringify(localStorage).includes('个人测试内容')))
  await page.reload()
  assert.equal(await page.inputValue('#task'), '')
  assert.equal(await page.getAttribute('#bookmark','aria-pressed'), 'true')
  await page.tap('#browse')
  await page.tap('#favorites')
  assert.equal(await page.locator('[data-slug]').count(), 1)
  await page.keyboard.press('Escape')
  await page.tap('#guide')
  await page.selectOption('#host','trae-cn')
  assert.match(await page.textContent('#command'), /install trae-cn --project/)
  await page.selectOption('#host','dsh')
  assert.match(await page.getAttribute('#package','href'), /pstack-dsh-.*\.zip$/)
  const offline = page.waitForEvent('download')
  await page.tap('#offline')
  const html = await offline
  assert.equal(html.suggestedFilename(), 'pstack-browser-' + version + '.html')
  assert.deepEqual(readFileSync(await html.path()), readFileSync(join(root, 'web/index.html')))
  await checkA11y(page)
  await page.keyboard.press('Escape')
  assert.ok(await page.locator('#helpPanel').isHidden())
})

test('examples follow language and selection until the user edits them', async t => {
  const page = await open(t, 390, 844)
  await page.tap('#example')
  assert.match(await page.inputValue('#task'), /32°F/)
  await page.tap('#shortcuts button:nth-child(2)')
  assert.match(await page.inputValue('#task'), /互换/)
  await page.tap('#language')
  assert.match(await page.inputValue('#task'), /swap Celsius/)
  await page.fill('#task', '我的任务')
  await page.tap('#language')
  await page.tap('#shortcuts button:nth-child(1)')
  assert.equal(await page.inputValue('#task'), '我的任务')
})

test('offline HTML still works without storage, clipboard or internet', async t => {
  const page = await open(t, 360, 800, standalone + '#feature', () => {
    Object.defineProperty(window, 'localStorage', {get() { throw new Error('disabled') }})
    Object.defineProperty(navigator, 'clipboard', {value:undefined})
    document.execCommand = () => false
  })
  await page.context().setOffline(true)
  await page.tap('#bookmark')
  await page.fill('#task', '离线验证')
  await page.tap('#copyBtn')
  assert.match(await page.textContent('#toast'), /长按/)
  assert.equal(await page.textContent('#heading'), '开发新功能')
  assert.ok((await page.inputValue('#output')).includes('离线验证'))
  assert.ok(await page.locator('#output').evaluate(e => e.selectionEnd === e.value.length && e.selectionStart === 0))
})

test('cached page reopens offline and copy gets exactly the preview', async t => {
  const page = await open(t, 412, 915, base, () => {
    Object.defineProperty(navigator, 'clipboard', {value:{writeText: async value => { window.copied = value }}})
  })
  await page.tap('#example')
  await page.tap('#copyBtn')
  assert.equal(await page.evaluate(() => window.copied), await page.inputValue('#output'))
  await page.waitForFunction(() => navigator.serviceWorker && navigator.serviceWorker.controller)
  await page.context().setOffline(true)
  await page.reload()
  await page.tap('#browse')
  await page.tap('[data-group=roles]')
  await page.tap('[data-slug=poteto-agent]')
  assert.equal(await page.textContent('#heading'), '工程执行者')
  await page.reload()
  assert.equal(await page.textContent('#heading'), '工程执行者')
  await page.goto(base + 'index.html?from=shortcut#feature')
  assert.equal(await page.textContent('#heading'), '开发新功能')
})

test('copy in a clean CI browser with the platform clipboard', {
  skip: engine !== 'chromium' || !process.env.CI
}, async t => {
  const page = await open(t, 360, 800)
  await page.context().grantPermissions(['clipboard-read', 'clipboard-write'])
  await page.fill('#task', '确认 0°C = 32°F')
  await page.tap('#copyBtn')
  await page.waitForFunction(() => document.getElementById('toast').textContent.includes('已复制'))
  assert.equal(await page.evaluate(() => navigator.clipboard.readText()), await page.inputValue('#output'))
})

test('responsive layouts and keyboard browsing', async t => {
  const page = await open(t, 1440, 900)
  await checkA11y(page)
  await page.focus('[data-group=skills]')
  await page.keyboard.press('Enter')
  assert.equal(await page.locator('[data-slug]').count(), 60)
  for (const [width,height] of [[1440,900],[1024,768],[768,1024],[844,390],[390,844],[320,640]]) {
    await page.setViewportSize({width,height})
    assert.equal(await page.locator('#browse').isVisible(), width <= 900)
    assert.equal(await page.locator('#library').isVisible(), width > 900)
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  }
})

test('phone back dismisses layers before changing the current item', async t => {
  const page = await open(t, 390, 844)
  await page.fill('#task', '保留输入和选项')
  await page.check('#readonly')
  await page.tap('#shortcuts button:nth-child(2)')
  await page.tap('#browse')
  await page.fill('#query', '代码')
  await page.goBack()
  await page.waitForSelector('#library', {state:'hidden'})
  assert.equal(await page.textContent('#heading'), '开发新功能')
  await page.tap('#guide')
  await page.goBack()
  await page.waitForSelector('#helpPanel', {state:'hidden'})
  assert.equal(await page.textContent('#heading'), '开发新功能')
  await page.tap('#browse')
  await page.fill('#query', '注释')
  await page.tap('[data-slug=pstack-no-comments]')
  await page.goBack()
  assert.equal(await page.textContent('#heading'), '开发新功能')
  assert.ok(await page.isChecked('#readonly'))
  assert.equal(await page.inputValue('#task'), '保留输入和选项')
  await page.goBack()
  assert.equal(await page.textContent('#heading'), '修复 Bug')
})

test('search tolerates copied commands and mixed-width text', async t => {
  const page = await open(t, 1440, 920)
  for (const [search, slug] of [['修复ＢＵＧ','bug-fix'],['/pstack-no-comments','pstack-no-comments'],
    ['$pstack_poteto_mode','pstack-poteto-mode'],['/skill:pstack-architect','pstack-architect'],
    ['注释 只读','pstack-no-comments']]) {
    await page.fill('#query', search)
    const matches = await page.locator('[data-slug]').evaluateAll(rows => rows.map(row => row.dataset.slug))
    assert.ok(matches.includes(slug), search)
  }
})

test('typing does not allocate download URLs or store text', async t => {
  const page = await open(t, 390, 844, base, () => {
    const create = URL.createObjectURL.bind(URL)
    window.createdFiles = 0
    URL.createObjectURL = blob => { window.createdFiles++; return create(blob) }
  })
  await page.focus('#task')
  await page.keyboard.type('check input')
  await page.fill('#task', '长任务 🌲\n'.repeat(300))
  const text = await page.inputValue('#output')
  assert.equal(await page.evaluate(() => window.createdFiles), 0)
  assert.equal(await page.textContent('#size'), Array.from(text).length + ' 字符')
  const pending = page.waitForEvent('download')
  await page.tap('#download')
  assert.equal(readFileSync(await (await pending).path(), 'utf8'), text)
  assert.equal(await page.evaluate(() => window.createdFiles), 1)
})

test('hosted guide caches one document and reports offline readiness', async t => {
  const page = await open(t, 390, 844, base + '#investigation')
  await page.waitForFunction(() => navigator.serviceWorker.controller)
  const urls = await page.evaluate(async () => {
    const cache = await caches.open((await caches.keys())[0])
    return (await cache.keys()).map(req => req.url)
  })
  assert.equal(urls.filter(url => url.endsWith('/') || url.endsWith('index.html')).length, 1)
  await page.waitForSelector('[data-offline="ready"]', {state:'attached'})
  await page.context().setOffline(true)
  await page.reload()
  assert.equal(await page.textContent('#heading'), '只读调查')
  await page.tap('#guide')
  assert.ok(await page.locator('#offlineState').isVisible())
  assert.match(await page.textContent('#offlineState'), /可离线/)
})

import assert from 'node:assert/strict'
import { mkdir, readFile } from 'node:fs/promises'
import { createServer } from 'node:http'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright-core'

const root = fileURLToPath(new URL('../', import.meta.url))
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2' }
const server = createServer(async (request, response) => {
  const relative = new URL(request.url, 'http://localhost').pathname.slice(1)
  const file = path.join(root, relative)
  const type = mime[path.extname(file)]
  if (!file.startsWith(root) || !type) {
    response.writeHead(404).end()
    return
  }
  try {
    const bytes = await readFile(file)
    response.writeHead(200, { 'Content-Type': type }).end(bytes)
  } catch {
    response.writeHead(404).end()
  }
})
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
const browser = await chromium.launch({
  executablePath: process.env.ELNOX_CHROMIUM || '/usr/bin/chromium',
  args: ['--no-sandbox'],
})
const context = await browser.newContext({ deviceScaleFactor: 1.5 })
const page = await context.newPage()
page.setDefaultTimeout(6500)
const screenUrl = (file, qs) => `http://127.0.0.1:${server.address().port}/previews/${file}?${qs}`
const failures = []
page.on('pageerror', error => failures.push(error.message))
page.on('requestfailed', request => failures.push(`${request.url()} ${request.failure()?.errorText}`))

async function capture(file, query, name, width, height, fullPage = false) {
  await page.setViewportSize({ width, height })
  await page.goto(screenUrl(file, query))
  await page.evaluate(() => document.fonts.ready)
  await page.locator('img').evaluateAll(images => Promise.all(images.map(img => img.decode())))
  const output = path.join(root, name)
  await mkdir(path.dirname(output), { recursive: true })
  await page.screenshot({ path: output, fullPage, omitBackground: query === 'view=small', scale: name.startsWith('assets/') ? 'css' : 'device' })
}

async function exercise() {
  await page.setViewportSize({ width: 880, height: 700 })
  await page.goto(screenUrl('desktop.html', 'screen=chat&state=error'))
  await page.keyboard.press('Tab')
  assert.equal(await page.evaluate(() => document.activeElement.textContent), 'Skip to content')
  await page.keyboard.press('Enter')
  assert.equal(await page.evaluate(() => document.activeElement.id), 'main')
  const sidebar = page.getByRole('button', { name: 'Toggle sidebar' })
  assert.equal(await sidebar.getAttribute('aria-expanded'), 'false')
  await sidebar.click()
  assert.equal(await sidebar.getAttribute('aria-expanded'), 'true')
  const draft = page.getByRole('textbox', { name: 'Message Fenko' })
  const saved = await draft.inputValue()
  await page.getByRole('button', { name: 'Retry connection' }).click()
  assert.equal(await draft.inputValue(), saved)
  assert.equal(await page.getByText('Connected', { exact: true }).count(), 1)
  await page.getByRole('button', { name: 'Send message' }).click()
  await page.getByRole('button', { name: 'Stop response' }).click()
  await page.getByText('Checked workspace notes', { exact: true }).click()
  assert.equal(await page.locator('details').getAttribute('open'), '')
  assert.equal(await page.locator('use').first().evaluate(async element => {
    const source = element.getAttribute('href').split('#')[0]
    const svg = new DOMParser().parseFromString(await (await fetch(source)).text(), 'image/svg+xml')
    return svg.querySelectorAll('parsererror').length
  }), 0)
  await page.goto(screenUrl('desktop.html', 'screen=setup'))
  await page.getByRole('button', { name: 'Show example key' }).click()
  const key = page.getByLabel('API key', { exact: true })
  assert.equal(await key.getAttribute('type'), 'text')
  await key.fill('invalid-example')
  await page.getByRole('button', { name: 'Verify and continue' }).click()
  assert.equal(await key.getAttribute('aria-invalid'), 'true')
  await key.fill('preview-key')
  await page.getByRole('button', { name: 'Verify and continue' }).click()
  assert.equal(await page.getByText('Sample provider verification complete.').count(), 1)
  await page.emulateMedia({ reducedMotion: 'reduce' })
  for (const width of [720, 880, 1280, 1440]) {
    await page.setViewportSize({ width, height: 800 })
    for (const screen of ['chat', 'settings', 'setup', 'agents']) {
      await page.goto(screenUrl('desktop.html', `screen=${screen}`))
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true, `${screen} at ${width}`)
      assert.equal(await page.evaluate(() => getComputedStyle(document.body).getPropertyValue('--elnox-motion-hover').trim()), '0ms')
    }
  }
  await page.emulateMedia({ reducedMotion: 'no-preference' })
  console.log('Keyboard entry, rail toggle, reconnect/draft retention, streaming/stop, provider states and 16 viewport checks passed.')
}

try {
  await exercise()
  for (const theme of ['dark', 'light']) {
    for (const screen of ['chat', 'settings', 'setup', 'agents']) {
      await capture('desktop.html', `screen=${screen}&theme=${theme}`, `previews/${theme}/${screen}.png`, 1440, 900)
    }
  }
  for (const state of ['empty', 'streaming', 'error']) {
    await capture('desktop.html', `screen=chat&theme=dark&state=${state}`, `previews/states/chat-${state}.png`, 1120, 820)
  }
  await capture('desktop.html', 'screen=setup&theme=light&state=error', 'previews/states/provider-error.png', 1120, 820)
  await capture('desktop.html', 'screen=chat&theme=dark', 'previews/states/compact-window.png', 880, 700)
  for (const view of ['logos', 'palettes', 'contact']) {
    await capture('index.html', `view=${view}&capture`, `previews/${view}.png`, 1440, 820, true)
  }
  const artwork = [
    ['readme', 'assets/github/readme-banner.png', 1440, 400],
    ['social', 'assets/github/social-preview.png', 1280, 640],
    ['og', 'assets/web/open-graph.png', 1200, 630],
    ['docs', 'assets/documentation/header.png', 1280, 280],
    ['small', 'assets/documentation/elnox-small.png', 220, 72],
  ]
  for (const [view, name, width, height] of artwork) {
    await capture('index.html', `view=${view}`, name, width, height)
  }
  if (failures.length) throw new Error(failures.join('\n'))
} finally {
  await browser.close()
  server.close()
}

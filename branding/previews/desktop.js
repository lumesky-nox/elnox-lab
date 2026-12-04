const query = new URLSearchParams(location.search)
const screens = ['chat', 'settings', 'setup', 'agents']
const screen = screens.includes(query.get('screen')) ? query.get('screen') : 'chat'
const theme = query.get('theme') === 'light' ? 'light' : 'dark'
const stateParam = query.get('state')
let chatState = ['empty', 'error', 'streaming'].includes(stateParam) ? stateParam : 'ready'
const section = ['models', 'general'].includes(query.get('section')) ? query.get('section') : 'appearance'
document.body.dataset.elnoxTheme = theme
document.title = `elnox · ${screen} design preview`

const icon = (name, size = '') => `<svg class="icon ${size}" aria-hidden="true"><use href="../design-system/icons/lucide.svg#${name}"></use></svg>`
const url = (destination, mode = theme, extra = '') => `?screen=${destination}&theme=${mode}${extra}`
const btn = (label, visual, id, style = '') => `<button class="icon-btn ${style}" id="${id}" type="button" aria-label="${label}" title="${label}">${icon(visual, 'sm')}</button>`
const titles = ['Release checklist', 'Indexing notes', 'Workspace shortcuts', 'Planning notes']
const brand = `<div class="brand">
  <img class="brand-icon" alt="" src="../source/candidates/01-meridian.svg">
  <img class="brand-word word-dark" alt="elnox" src="../source/wordmark/elnox-dark.svg">
  <img class="brand-word word-light" alt="elnox" src="../source/wordmark/elnox-light.svg">
</div>`

const navLink = (destination, label, symbol) => `<a class="nav-link" aria-label="${label}" title="${label}" href="${url(destination)}"${screen === destination ? ' aria-current="page"' : ''}>${icon(symbol)}<span>${label}</span></a>`
const sidebar = `<aside class="sidebar" aria-label="Workspace">
  ${brand}
  <div class="side-main">
    <a href="${url('chat', theme, '&state=empty')}" class="btn new">${icon('plus', 'sm')} New conversation</a>
    <nav aria-label="Conversation history">
      <div class="side-heading"><span>Conversations</span></div>
      ${titles.map((title, index) => `<a class="history" href="${url('chat', theme, index === 0 ? '' : `&sample=${index}`)}"${screen === 'chat' && chatState !== 'empty' && index === Number(query.get('sample') || 0) ? ' aria-current="page"' : ''}>${icon('message-square', 'sm')}<span>${title}</span></a>`).join('')}
    </nav>
  </div>
  <nav class="side-footer" aria-label="Workspace destinations">
    ${navLink('agents', 'Agents', 'git-branch')}
    ${navLink('settings', 'Settings', 'settings-2')}
    <span class="meta"><a href="index.html">Design preview</a></span>
  </nav>
</aside>`

function chrome(title, right = '') {
  return `<header class="toolbar"><div class="context">${btn('Toggle sidebar', 'panel-left', 'sidebar-toggle')}<strong>${title}</strong></div><div class="actions">${right}
    <a class="icon-btn" title="Switch preview theme" aria-label="Switch preview theme" href="${url(screen, theme === 'dark' ? 'light' : 'dark', screen === 'chat' && chatState !== 'ready' ? `&state=${chatState}` : '')}">${icon(theme === 'dark' ? 'sun' : 'moon', 'sm')}</a>
  </div></header>`
}

function chat() {
  const idx = Math.max(0, Math.min(Number(query.get('sample')) || 0, 3))
  const title = titles[idx]
  const empty = chatState === 'empty'
  const failed = chatState === 'error'
  const running = chatState === 'streaming'
  const state = failed ? 'Disconnected' : running ? 'Generating' : 'Connected'
  const example = idx ? '<p>Here are the notes from this example conversation. The transcript and composer share a reading width.</p>' : `
    <p>I’d use three checks before handing off a desktop build.</p>
    <details class="tool"><summary>${icon('terminal', 'sm')}<span>Checked workspace notes</span><span class="end">Completed ${icon('chevron-right', 'sm chevron')}</span></summary><p>Reviewed release scope and the platform checks in this sample fixture.</p></details>
    <ol class="checks">
      <li>Build the packages for each target platform.</li>
      <li>Check first launch and verify a saved conversation reopens.</li>
      <li>Verify checksums before sharing the installers.</li>
    </ol>
    <div class="code"><div class="code-heading"><span class="mono meta">bash</span>${btn('Copy code', 'copy', 'copy', 'compact')}</div><pre><code id="snippet"><span class="code-key">sha256sum</span> --check SHA256SUMS</code></pre></div>
    <p>Run the checksum check from the directory that contains the release files.</p>`
  const transcript = empty ? `<section class="empty"><div class="avatar fenko" aria-label="Temporary Fenko identifier">F</div><h1>Start a conversation</h1><p>Send a message to Fenko to get started.</p></section>`
    : `<section class="transcript" aria-label="Conversation transcript">
      <header class="thread-title"><h1>${title}</h1><span class="meta">Conversation with Fenko</span></header>
      <article class="message"><div class="avatar" aria-hidden="true">Y</div><div class="message-body"><div class="author">You <time class="meta">10:24</time></div><p>${idx ? 'Can you summarize the notes?' : 'Draft a short release checklist for the next desktop build.'}</p></div></article>
      <article class="message"><div class="avatar fenko" title="Temporary Fenko identifier" aria-hidden="true">F</div><div class="message-body"><div class="author">Fenko <time class="meta">10:24</time></div>${running ? '<p>I’d start by checking the packages for each target platform.</p><p class="meta" role="status">Fenko is responding…</p>' : example}</div></article>
    </section>`
  return `${chrome('Fenko', `<span class="connection" role="status"><span class="dot ${failed ? 'error' : running ? 'waiting' : ''}"></span>${state}</span>`)}
    <div class="thread" tabindex="0" aria-label="Conversation">${transcript}</div>
    <div class="composer-wrap">
      ${failed ? `<div class="notice" role="alert">${icon('triangle-alert', 'sm')}<span>Connection lost. Your draft is still here.</span><button class="btn secondary" id="retry" type="button">Retry connection</button></div>` : ''}
      <form class="composer" id="composer"><label class="sr-only" for="draft">Message Fenko</label><textarea id="draft" placeholder="Message Fenko" rows="1">${failed ? 'Can you include the checksum file?' : chatState === 'ready' && !idx ? 'Can you add a smoke test for each platform?' : ''}</textarea>
        <div class="compose-actions"><span class="meta">${running ? 'Response in progress' : 'Fenko'}</span><button id="send" class="btn primary" type="submit"${failed ? ' disabled' : ''} aria-label="${running ? 'Stop response' : 'Send message'}" title="${running ? 'Stop response' : 'Send message'}">${icon(running ? 'square' : 'arrow-up')}</button></div>
      </form>
      <div class="tipline"><small>Enter to send · Shift + Enter for a new line</small><small id="action-status" role="status"></small></div>
    </div>`
}

function settings() {
  const settingNames = { appearance: 'Appearance', general: 'General', models: 'Models' }
  const themeOptions = ['System', 'Dark', 'Light'].map(mode => `<button type="button" class="btn" data-theme-choice="${mode}" aria-pressed="${(query.get('choice') || theme) === mode.toLowerCase()}">${mode}</button>`).join('')
  const themes = `<section class="group"><h2>Theme</h2>
      <div class="row"><div><h3 id="theme-label">Color theme</h3><p>Choose a theme or follow your system appearance.</p></div><div class="segment" role="group" aria-labelledby="theme-label">${themeOptions}</div></div>
      <div class="row"><div><h3 id="motion-label">Reduce motion</h3><p>Use fewer transitions across the workspace.</p></div><input class="switch" type="checkbox" role="switch" aria-labelledby="motion-label" id="reduce-motion"></div>
    </section>
    <section class="group"><h2>Conversation</h2>
      <div class="row"><div><label for="text-size"><strong>Chat text size</strong></label><p>Applies to messages and Markdown.</p></div><select class="input" id="text-size"><option>Default</option><option>Small</option><option>Large</option></select></div>
      <div class="row"><div><h3 id="window-label">Minimize to tray</h3><p>Keep the workspace running when you minimize the window.</p></div><input class="switch" type="checkbox" role="switch" aria-labelledby="window-label"></div>
    </section>`
  const models = `<section class="group"><h2>Model provider</h2><div class="row"><div><h3>Provider setup</h3><p>Review the proposed setup flow.</p></div><a href="${url('setup')}" class="btn secondary">Open setup</a></div></section>`
  const general = `<section class="group"><h2>Workspace</h2><div class="row"><div><h3>Conversation history</h3><p>Return to your saved conversations.</p></div><a href="${url('chat')}" class="btn secondary">Open chat</a></div></section>`
  return `${chrome('Settings')}<div class="page-scroll"><div class="page">
    <header class="page-head"><h1>Settings</h1><p>Manage preferences for this workspace.</p></header>
    <div class="settings"><nav class="settings-nav" aria-label="Settings sections">
      ${Object.entries(settingNames).map(([key, text]) => `<a class="nav-link" href="${url('settings', theme, `&section=${key}`)}"${key === section ? ' aria-current="page"' : ''}>${text}</a>`).join('')}
    </nav><div>${{ appearance: themes, models, general }[section]}</div></div></div></div>`
}

function agents() {
  const rows = [
    ['Fenko', 'Primary desktop assistant', 'message-square', 'Home'],
    ['scout', 'Research', 'compass', 'Specialist'],
    ['echo', 'Coding', 'braces', 'Specialist'],
    ['null', 'Reasoning and planning', 'git-branch', 'Specialist'],
  ]
  return `${chrome('Agents')}<div class="page-scroll"><div class="page"><header class="page-head"><h1>Agents</h1><p>See how the workspace roster is organized.</p></header>
    ${rows.map(([name, role, symbol, flag]) => `<div class="row agent-row"><div class="avatar">${icon(symbol)}</div><div><h3>${name}</h3><p>${role}</p></div><span class="flag">${flag}</span></div>`).join('')}
    <p class="agent-note">Use Fenko as your default conversation.</p></div></div>`
}

function setup() {
  const failed = query.get('state') === 'error'
  return `<div class="setup">
    <aside class="sidebar" aria-label="Setup progress">${brand}<nav class="setup-nav" aria-label="Setup steps">
      <ol class="step"><li><span class="step-icon">${icon('check', 'sm')}</span> Welcome</li><li aria-current="step"><span class="step-icon">2</span> Provider</li><li><span class="step-icon">3</span> Review</li></ol>
    </nav></aside>
    <main class="main" id="main" tabindex="-1">
      <header class="toolbar"><strong>Setup</strong><a class="btn" href="index.html">Exit preview</a></header>
      <section class="setup-body"><span class="meta">Step 2 of 3</span><h1>Connect a provider</h1><p>Choose where Fenko sends model requests.</p>
      <form class="setup-form" id="setup-form" novalidate>
        <div class="field"><label for="provider">Provider</label><select class="input" id="provider"><option>OpenAI</option><option>Anthropic</option></select></div>
        <div class="field"><label for="key">API key</label><div class="field-stack"><input type="password" class="input" id="key" value="preview-key" autocomplete="off" aria-describedby="key-help key-error"${failed ? ' aria-invalid="true"' : ''}>${btn('Show example key', 'eye', 'show-key')}</div><small id="key-help">Sample data. Use a test value in this preview.</small><small class="error" id="key-error" role="status">${failed ? 'Could not verify the key. Check the provider and key, then try again.' : ''}</small></div>
        <div class="field"><h3>Provider access</h3><p class="hint">Your selected provider receives the content you send for a model response.</p></div>
        <div class="setup-actions"><a class="btn" href="index.html">${icon('arrow-left', 'sm')} Back</a><button class="btn primary">Verify and continue ${icon('arrow-right', 'sm')}</button></div>
        <small id="setup-status" role="status"></small>
      </form></section>
    </main></div>`
}

const workspace = { chat, settings, agents }
document.querySelector('#app').innerHTML = screen === 'setup' ? setup() : `<div class="app">${sidebar}<main id="main" tabindex="-1" class="main">${workspace[screen]()}</main></div>`

const sidebarToggle = document.querySelector('#sidebar-toggle')
sidebarToggle?.setAttribute('aria-expanded', String(!matchMedia('(max-width: 900px)').matches))
sidebarToggle?.addEventListener('click', event => {
  const app = document.querySelector('.app')
  if (matchMedia('(max-width: 900px)').matches) app.classList.toggle('expanded')
  else app.classList.toggle('rail')
  const visible = !app.classList.contains('rail') && (!matchMedia('(max-width: 900px)').matches || app.classList.contains('expanded'))
  event.currentTarget.setAttribute('aria-expanded', String(visible))
})

document.querySelector('#copy')?.addEventListener('click', async () => {
  const status = document.querySelector('#action-status')
  try {
    await navigator.clipboard.writeText(document.querySelector('#snippet').textContent)
    status.textContent = 'Code copied'
  } catch {
    status.textContent = 'Select the code to copy it.'
  }
})
const draft = document.querySelector('#draft')
const send = document.querySelector('#send')
const updateSend = () => { send.disabled = chatState === 'error' || (chatState !== 'streaming' && !draft.value.trim()) }
if (draft) {
  updateSend()
  draft.addEventListener('input', updateSend)
}
document.querySelector('#retry')?.addEventListener('click', () => {
  chatState = 'ready'
  history.replaceState(null, '', url('chat'))
  document.querySelector('.connection').innerHTML = '<span class="dot"></span>Connected'
  document.querySelector('.notice').remove()
  updateSend()
  draft.focus()
})
document.querySelector('#composer')?.addEventListener('submit', event => {
  event.preventDefault()
  if (chatState === 'streaming') location.href = url('chat')
  else if (document.querySelector('#draft').value.trim()) location.href = url('chat', theme, '&state=streaming')
})
document.querySelector('#draft')?.addEventListener('keydown', event => {
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing && !document.querySelector('#send').disabled) {
    event.preventDefault()
    event.currentTarget.form.requestSubmit()
  }
})
document.querySelectorAll('[data-theme-choice]').forEach(option => option.addEventListener('click', () => {
  const choice = option.dataset.themeChoice.toLowerCase()
  const mode = choice === 'system' ? (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark') : choice
  location.href = url('settings', mode, `&choice=${choice}`)
}))
document.querySelector('#reduce-motion')?.addEventListener('change', event => {
  if (event.currentTarget.checked) document.body.style.setProperty('--elnox-motion-hover', '0ms')
  else document.body.style.removeProperty('--elnox-motion-hover')
})
document.querySelector('#show-key')?.addEventListener('click', event => {
  const input = document.querySelector('#key')
  const show = input.type === 'password'
  input.type = show ? 'text' : 'password'
  event.currentTarget.setAttribute('aria-label', show ? 'Hide example key' : 'Show example key')
  event.currentTarget.setAttribute('title', show ? 'Hide example key' : 'Show example key')
  event.currentTarget.innerHTML = icon(show ? 'eye-off' : 'eye', 'sm')
})
document.querySelector('#setup-form')?.addEventListener('submit', event => {
  event.preventDefault()
  const input = document.querySelector('#key')
  const valid = input.value.trim().length > 0 && input.value === 'preview-key'
  input.setAttribute('aria-invalid', String(!valid))
  document.querySelector('#key-error').textContent = valid ? '' : 'Enter the example value preview-key to continue.'
  document.querySelector('#setup-status').textContent = valid ? 'Sample provider verification complete.' : ''
  if (!valid) input.focus()
})

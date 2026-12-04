const candidates = [
  ['01-meridian', 'Meridian', 'Rounded bowl, open aperture and a level crossbar.', 'Recommended'],
  ['02-circuit', 'Circuit', 'A rounded rectangular path with an open lower return.', 'Monoline'],
  ['03-rake', 'Rake', 'A rising crossbar and a continuous rounded stroke.', 'Diagonal'],
  ['04-press', 'Press', 'A broad bowl with high contrast and an offset counter.', 'Typographic'],
  ['05-facet', 'Facet', 'Chamfered corners and an angular lower return.', 'Geometric'],
]
const variants = [
  ['Mineral', 'Soft green-gray surfaces and a restrained green accent.', ['#171A18', '#222722', '#B8DEC3', '#EEF2ED'], ['#F8F9F6', '#EFF2ED', '#24563D', '#171D18']],
  ['Slate', 'Cool blue-gray surfaces and a slate accent.', ['#171B21', '#252D37', '#B4CBEE', '#EFF3F8'], ['#F7F9FC', '#EAF0F6', '#335680', '#172130']],
  ['Parchment', 'Warm gray surfaces and a muted brown accent.', ['#1C1A18', '#2C2823', '#DEC29E', '#F5F0E7'], ['#FBF8F3', '#F2ECE4', '#684D2E', '#231C16']],
]
const view = new URLSearchParams(location.search).get('view') || 'index'
const display = (slug, width = 28) => `<img width="${width}" height="${width}" alt="" src="../source/candidates/${slug}.svg">`
const word = (theme = 'light') => `<img class="review-word" src="../source/wordmark/elnox-${theme}.svg" alt="elnox">`
const lockup = mode => `<div class="review-lockup">${display('01-meridian', 40)}${word(mode)}</div>`
const samples = slug => `<div class="sample-pair" aria-label="Icon at 16, 24 and 32 pixels on light and dark backgrounds">${['paper','ink'].map(mode => `<div class="sample-strip ${mode}">${[16,24,32].map(size => `<img width="${size}" height="${size}" alt="${size} pixels" title="${size} pixels" src="icon-samples/${slug}-${size}.png">`).join('')}</div>`).join('')}</div>`

function logos() {
  return `<section class="logo-section">
    <div class="board-head"><div><h1>App icon candidates</h1><p>Five lowercase-e letterforms at presentation and desktop sizes.</p></div><span class="board-status">Owner review</span></div>
    <div class="logo-grid">
    ${candidates.map(([slug,name,description,tag]) => `<article class="logo-cell"><div class="logo-stage"><a href="../source/candidates/${slug}-1024.png" aria-label="View ${name} at 1024 pixels">${display(slug, 112)}</a></div>
      <div class="logo-caption"><h2>${name}</h2><span>${tag}</span></div><p>${description}</p>${samples(slug)}</article>`).join('')}
    <article class="logo-cell baseline"><div class="logo-stage"><span>Original image pending</span></div><div class="logo-caption"><h2>Original reference</h2></div><p>White lowercase e on a black rounded square, as described in the brief.</p><div class="sample-pair"><span class="missing-samples">Source PNG required for size comparison</span></div></article>
    </div><p class="board-note">Meridian keeps the bar, counter and opening distinct in the 16 px samples. Each tile links to its 1024 px render.</p></section>`
}

function palettes() {
  return `<section class="palette-section"><div class="board-head"><div><h1>Color direction</h1><p>Three palettes paired across dark and light surfaces.</p></div><span class="board-status">Mineral recommended</span></div>
    <div class="palette-grid">${variants.map(([name, description, dark, light]) => `<article class="palette-cell"><div class="palette-copy"><h2>${name}</h2><p>${description}</p></div>
      ${[dark,light].map(([app,surface,accent,text], index) => `<section class="palette-example" aria-label="${index ? 'Light' : 'Dark'} ${name}" style="--sample-app:${app};--sample-surface:${surface};--sample-accent:${accent};--sample-text:${text}">
        <div class="palette-window"><div class="palette-rail"></div><div class="palette-pane"><div class="palette-line"></div><div class="palette-line short"></div><div class="palette-action"></div></div></div>
        <div class="swatches">${[app,surface,accent,text].map(color => `<div><span style="background:${color}"></span><code>${color}</code></div>`).join('')}</div>
      </section>`).join('')}
    </article>`).join('')}</div></section>`
}

const surfaces = [['chat','Conversation'],['settings','Settings'],['setup','Provider setup'],['agents','Agent roster']]
function navigation() {
  return `<header class="review-hero"><div>${lockup('light')}<h1>Desktop identity<br>and interface</h1><p>Review the logo candidates, color directions, and desktop mockups.</p></div><div class="hero-logo">${display('01-meridian', 180)}</div></header>
  <section class="review-section"><div class="board-head"><div><h2>Brand assets</h2><p>Logo, typography and web proposals.</p></div></div>
    <div class="review-links">${[['logos','Compare logo candidates'],['palettes','Review color palettes'],['contact','Review asset contact sheet'],['social','Preview GitHub social art']].map(([id,label]) => `<a href="?view=${id}">${label}<span aria-hidden="true">↗</span></a>`).join('')}</div></section>
  <section class="review-section"><div class="board-head"><div><h2>Desktop mockups</h2><p>Use the preview controls to explore layout and states.</p></div></div>
    <div class="screen-links">${surfaces.map(([id,label]) => `<div><h3>${label}</h3><a href="desktop.html?screen=${id}&amp;theme=dark">Dark</a><a href="desktop.html?screen=${id}&amp;theme=light">Light</a></div>`).join('')}</div>
    <div class="state-links"><a href="desktop.html?screen=chat&amp;state=empty">Empty conversation</a><a href="desktop.html?screen=chat&amp;state=streaming">Streaming</a><a href="desktop.html?screen=chat&amp;state=error">Disconnected</a><a href="desktop.html?screen=setup&amp;state=error">Provider error</a></div></section>`
}

function artwork(mode) {
  const dark = mode === 'social'
  const compact = mode === 'docs' || mode === 'small'
  return `<div class="artwork art-${mode}"><div class="art-lockup">${display('01-meridian', compact ? 48 : 104)}${word(dark ? 'dark' : 'light')}</div>${mode === 'small' ? '' : `<p>${mode === 'docs' ? 'Documentation' : 'A desktop workspace for your AI assistant.'}</p>`}</div>`
}

function contact() {
  return `<section class="contact-section"><div class="board-head"><div><h1>Asset contact sheet</h1><p>Meridian icon, proposed wordmark and web formats.</p></div><span class="board-status">Owner review</span></div>
    <div class="contact-layout"><article class="sizes"><h2>Application icon</h2><div class="size-row">${[128,64,32,24,16].map(size => `<div><img width="${size}" height="${size}" alt="" src="../icons/candidate/png/${size}.png"><code>${size}</code></div>`).join('')}</div>
      <div class="platform-labels"><span>Windows ICO</span><span>macOS ICNS</span><span>Linux PNG</span><span>Web PNG and ICO</span></div></article>
      <article class="lockups"><h2>Horizontal lockups</h2><div class="lockup-box paper">${lockup('light')}</div><div class="lockup-box ink">${lockup('dark')}</div></article>
      <article class="marketing"><h2>GitHub and web</h2><div class="marketing-grid"><div><div class="mini-art">${artwork('social')}</div><p>GitHub social preview · 1280 × 640</p></div><div><div class="mini-art">${artwork('og')}</div><p>Open Graph · 1200 × 630</p></div><div><div class="mini-art short-art">${artwork('readme')}</div><p>README banner · 1440 × 400</p></div><div><div class="mini-art short-art">${artwork('docs')}</div><p>Documentation header · 1280 × 280</p></div></div></article>
    </div></section>`
}

const views = { index: navigation, logos, palettes, contact }
const artViews = ['social', 'og', 'readme', 'docs', 'small']
document.querySelector('#review').innerHTML = artViews.includes(view) ? artwork(view) : (views[view] || navigation)()
if (view !== 'index' && !artViews.includes(view) && !new URLSearchParams(location.search).has('capture')) {
  const back = document.createElement('a')
  back.className = 'back-link'
  back.href = 'index.html'
  back.textContent = 'Back to review'
  document.querySelector('#review').prepend(back)
}

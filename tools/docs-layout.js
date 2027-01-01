// Layout check for the running docs site. Paste into the browser console on any page of `npm run dev`.
// Opens every page at several widths in both themes and lists what looks broken. Result: window.layout
(async () => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
  const frame = (w) => {
    const f = document.createElement('iframe')
    f.style.cssText = `position:fixed;left:0;top:0;width:${w}px;height:900px;opacity:.01;pointer-events:none`
    document.body.append(f)
    return f
  }
  const open = (f, u) => new Promise((r) => { f.onload = r; f.src = u })
  const rgb = (c) => (c.match(/[\d.]+/g) ?? [0, 0, 0]).map(Number).map((v, i) => c.startsWith('color(') && i < 3 ? v * 255 : v)
  const lum = (c) => rgb(c).slice(0, 3).map((v) => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)
    .reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0)
  const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05) }
  const background = (e, win) => {
    for (; e; e = e.parentElement) { const c = win.getComputedStyle(e).backgroundColor, v = rgb(c); if (v.length === 3 || v[3] > 0.9) return c }
    return 'rgb(255,255,255)'
  }
  const inspect = (f, w) => {
    const d = f.contentDocument, win = f.contentWindow, found = []
    if (!d.querySelector('h1') || /^404/.test(d.title)) found.push('no page')
    if (d.documentElement.scrollWidth > w + 1) found.push(`page wider than screen: ${d.documentElement.scrollWidth}`)
    const text = d.querySelector('.vp-doc')?.cloneNode(true)
    text?.querySelectorAll('code,pre,style,svg').forEach((x) => x.remove())
    const raw = (text?.textContent ?? '').match(/.{0,20}(\*\*|:::|\]\(|\{#).{0,20}/)
    if (raw) found.push(`raw markdown: ${raw[0]}`)
    for (const e of d.querySelectorAll('.vp-doc p, .vp-doc li, .vp-doc td, .vp-doc th, .vp-doc h2, .vp-doc h3, .vp-doc code, .vp-doc a')) {
      if (!e.textContent.trim()) continue
      const k = contrast(win.getComputedStyle(e).color, background(e, win))
      if (k < 4.5) found.push(`contrast ${k.toFixed(1)}: ${e.tagName} ${e.textContent.trim().slice(0, 30)}`)
    }
    for (const g of d.querySelectorAll('.vp-doc [data-state]')) {
      const svg = g.querySelector('svg[id]')
      if (!svg) { found.push(`diagram ${g.dataset.state}`); continue }
      const s = svg.getBoundingClientRect(), box = g.getBoundingClientRect()
      if (w >= 768 && (s.right > box.right + 1 || s.left < box.left - 1)) found.push(`diagram cut: ${Math.round(s.width)}`)
      if (s.height > 1100) found.push(`diagram tall: ${Math.round(s.height)}`)
      for (const o of svg.querySelectorAll('foreignObject')) {
        const c = o.firstElementChild
        if (!c?.textContent.trim()) continue
        if (c.scrollWidth > o.width.baseVal.value + 3 || c.scrollHeight > o.height.baseVal.value + 3) found.push(`label cut: ${c.textContent.trim().slice(0, 30)}`)
      }
      for (const n of svg.querySelectorAll('g.node')) {
        const shape = n.querySelector('rect,polygon,path,circle'), label = n.querySelector('foreignObject > *, text')
        if (!shape || !label || !label.textContent.trim()) continue
        const a = shape.getBoundingClientRect(), b = label.getBoundingClientRect()
        if (b.left < a.left - 2 || b.right > a.right + 2 || b.top < a.top - 2 || b.bottom > a.bottom + 2) found.push(`label outside box: ${label.textContent.trim().slice(0, 30)}`)
        const leaf = label.querySelector('p,span,tspan') ?? label, css = win.getComputedStyle(leaf)
        const k = contrast(label.tagName === 'text' ? css.fill : css.color, win.getComputedStyle(shape).fill)
        if (k < 4.5) found.push(`diagram contrast ${k.toFixed(1)}: ${label.textContent.trim().slice(0, 30)}`)
      }
    }
    return [...new Set(found)]
  }

  const key = 'vitepress-theme-appearance', theme = localStorage.getItem(key)
  const out = (window.layout = { done: false, pages: 0, checks: 0, diagrams: 0, problems: [] })
  const links = new Set(['/', '/ru/']), first = frame(1440)
  for (const s of ['/guide/', '/dev/', '/project/', '/ru/guide/', '/ru/dev/', '/ru/project/']) {
    await open(first, s); await sleep(700)
    first.contentDocument.querySelectorAll('.VPSidebar a').forEach((a) => links.add(a.pathname))
  }
  first.remove()
  out.pages = links.size
  for (const [w, mode] of window.layoutRuns ?? [[390, 'dark'], [390, 'light'], [1024, 'dark'], [1440, 'light']]) {
    localStorage.setItem(key, mode)
    const queue = [...links]
    await Promise.all(Array.from({ length: 6 }, async () => {
      const f = frame(w)
      while (queue.length) {
        const u = queue.shift()
        await open(f, u)
        for (let i = 0; i < 60; i++) {
          await sleep(100)
          const g = [...f.contentDocument.querySelectorAll('.vp-doc [data-state]')]
          if (f.contentDocument.querySelector('h1') && g.every((x) => x.dataset.state === 'error' || x.querySelector('svg[id]'))) break
        }
        await sleep(100)
        out.diagrams += f.contentDocument.querySelectorAll('.vp-doc [data-state]').length
        out.checks++
        for (const p of inspect(f, w)) out.problems.push([w, mode, u, p])
      }
      f.remove()
    }))
  }
  theme === null ? localStorage.removeItem(key) : localStorage.setItem(key, theme)
  out.done = true
})()

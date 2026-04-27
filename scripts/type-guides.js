/**
 * type-guides.js
 * Pega en la consola del browser. Dibuja guías de baseline, x-height y cap-height
 * sobre todos los elementos de texto. Corre de nuevo para desactivar.
 *
 * Funciona en cualquier sitio. No modifica el DOM salvo un <canvas> overlay.
 */
(function () {

  // ── Toggle off ──────────────────────────────────────────────────────────────
  const OVERLAY_ID = '__type-guides-overlay__'
  const existing = document.getElementById(OVERLAY_ID)
  if (existing) {
    existing.remove()
    window.removeEventListener('scroll', window.__typeGuidesRedraw)
    window.removeEventListener('resize', window.__typeGuidesRedraw)
    console.log('%c Type guides OFF', 'color:#999')
    return
  }

  // ── Colors ──────────────────────────────────────────────────────────────────
  const C = {
    baseline:  'rgba(59,  130, 246, 0.8)',  // azul   — baseline
    xcenter:   'rgba(16,  185, 129, 0.8)',  // verde  — centro x-height
    capcenter: 'rgba(234,  88,  12, 0.8)',  // naranja — centro cap-height
  }

  // ── Canvas overlay ──────────────────────────────────────────────────────────
  const canvas = document.createElement('canvas')
  canvas.id = OVERLAY_ID
  Object.assign(canvas.style, {
    position:      'fixed',
    top:           '0',
    left:          '0',
    width:         '100vw',
    height:        '100vh',
    pointerEvents: 'none',
    zIndex:        '2147483647',
  })
  document.documentElement.appendChild(canvas)
  const ctx = canvas.getContext('2d')

  // ── Font metrics cache (key = "weight size family") ─────────────────────────
  const metricsCache = {}

  function getFontMetrics(fontSpec) {
    if (metricsCache[fontSpec]) return metricsCache[fontSpec]

    const mc = document.createElement('canvas').getContext('2d')
    mc.font = fontSpec

    const mAg = mc.measureText('Ag')
    const mH  = mc.measureText('H')
    const mx  = mc.measureText('x')

    const result = {
      // distances from baseline (positive = above)
      ascent:    mAg.fontBoundingBoxAscent,   // top of em box
      descent:   mAg.fontBoundingBoxDescent,  // bottom of em box (positive value)
      capHeight: mH.actualBoundingBoxAscent,  // top of capital H
      xHeight:   mx.actualBoundingBoxAscent,  // top of lowercase x
    }

    metricsCache[fontSpec] = result
    return result
  }

  // ── Draw ────────────────────────────────────────────────────────────────────
  const SELECTORS = 'h1,h2,h3,h4,h5,h6,p,span,a,li,label,td,th,button,input,textarea'

  function draw() {
    canvas.width  = window.innerWidth
    canvas.height = window.innerHeight
    ctx.clearRect(0, 0, canvas.width, canvas.height)

    document.querySelectorAll(SELECTORS).forEach(el => {
      if (!el.textContent.trim()) return

      const cs = getComputedStyle(el)
      if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') return

      const rect = el.getBoundingClientRect()
      if (rect.width < 1 || rect.height < 1)             return
      if (rect.bottom < 0 || rect.top > window.innerHeight) return

      const fontSize   = parseFloat(cs.fontSize)
      const fontSpec   = `${cs.fontStyle} ${cs.fontWeight} ${fontSize}px ${cs.fontFamily}`
      const lineHeightRaw = cs.lineHeight
      const lineHeight = lineHeightRaw === 'normal'
        ? fontSize * 1.2
        : parseFloat(lineHeightRaw)

      const m = getFontMetrics(fontSpec)
      const emBoxHeight = m.ascent + m.descent

      // Half-leading: space between top of line box and top of em box
      const halfLeading = (lineHeight - emBoxHeight) / 2

      // Number of lines this element spans
      const lineCount = Math.max(1, Math.round(rect.height / lineHeight))

      ctx.lineWidth = 1

      for (let i = 0; i < lineCount; i++) {
        const lineTop   = rect.top  + i * lineHeight
        const lineBottom = lineTop + lineHeight

        // Baseline y (from viewport top)
        const baselineY  = lineTop + halfLeading + m.ascent
        const xcenterY   = baselineY - m.xHeight   / 2
        const capcenterY = baselineY - m.capHeight / 2

        const drawLine = (y, color) => {
          // Clip to element rect
          if (y < rect.top - 1 || y > rect.bottom + 1) return
          ctx.strokeStyle = color
          ctx.beginPath()
          ctx.moveTo(rect.left,  Math.round(y) + 0.5)
          ctx.lineTo(rect.right, Math.round(y) + 0.5)
          ctx.stroke()
        }

        drawLine(baselineY,  C.baseline)
        drawLine(xcenterY,   C.xcenter)
        drawLine(capcenterY, C.capcenter)
      }
    })
  }

  window.__typeGuidesRedraw = draw
  window.addEventListener('scroll', draw, { passive: true })
  window.addEventListener('resize', draw)

  draw()

  console.log(
    '%c Type guides ON%c  —  %cazul%c baseline  %cverde%c ½ x-height  %cnaranja%c ½ cap-height  —  corre de nuevo para desactivar',
    'color:#fff;background:#1a1a1a;padding:2px 6px;border-radius:3px',
    'color:#999',
    `color:rgb(59,130,246);font-weight:600`, 'color:#999',
    `color:rgb(16,185,129);font-weight:600`, 'color:#999',
    `color:rgb(234,88,12);font-weight:600`,  'color:#999',
  )

})()

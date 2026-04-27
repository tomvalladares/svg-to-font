// export-svgs.js
const opentype = require('opentype.js')
const fs = require('fs')

const font = opentype.loadSync('icomoon-orquestra.ttf') // cambia el nombre
const UPM = font.unitsPerEm
const ascender = font.ascender

fs.mkdirSync('output/svgs', { recursive: true })

let count = 0

for (let i = 0; i < font.glyphs.length; i++) {
  const glyph = font.glyphs.get(i)
  if (!glyph.unicode || glyph.unicode < 0xe000) continue

  const path = glyph.getPath(0, ascender, UPM)
  const pathData = path.toSVG(2)

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${UPM} ${UPM}">
  ${pathData}
</svg>`

  const hex = glyph.unicode.toString(16)
  const filename = `output/svgs/${hex}.svg`
  fs.writeFileSync(filename, svg)
  console.log(`${hex}.svg`)
  count++
}

console.log(`\nListo — ${count} SVGs en output/svgs/`)
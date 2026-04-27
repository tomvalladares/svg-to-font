// fantasticon.config.js
const codepoints = {}
const map = require('./unicode-map.json')

for (const [name, hex] of Object.entries(map)) {
  codepoints[name] = parseInt(hex, 16)
}

// BTG Sans metrics (UPM 1000):
//   ascent: 800  descent: 200
//   capHeight: 700  xHeight: 500
// Icon font mirrors these so glyphs sit in the same vertical space as BTG Sans text.
module.exports = {
  inputDir: './output/svgs',
  outputDir: './dist',
  name: 'icomoon-orquestraV4',
  fontTypes: ['ttf', 'woff', 'woff2'],
  assetTypes: ['css', 'html'],
  normalize: true,
  fontHeight: 1000, // UPM — fantasticon uses fontHeight + descent; ascent = fontHeight - descent
  descent: 200,     // mirrors BTG Sans descent (800 ascent + 200 descent = 1000 UPM)
  codepoints,
  templates: {
    html: './templates/preview.hbs'
  }
}
// Generates the "before" font — fantasticon defaults, no metric alignment
const codepoints = {}
const map = require('./unicode-map.json')
for (const [name, hex] of Object.entries(map)) {
  codepoints[name] = parseInt(hex, 16)
}

module.exports = {
  inputDir: './output/svgs',
  outputDir: './dist',
  name: 'icomoon-orquestraV4-before',
  fontTypes: ['woff2'],
  assetTypes: [],
  normalize: true,
  codepoints,
}

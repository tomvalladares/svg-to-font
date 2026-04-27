// rename-svgs.js
const fs = require('fs')
const map = require('./unicode-map.json')

let count = 0
for (const [name, hex] of Object.entries(map)) {
  const src = `output/svgs/${hex}.svg`
  const dest = `output/svgs/${name}.svg`
  if (fs.existsSync(src)) {
    fs.renameSync(src, dest)
    console.log(`${hex}.svg → ${name}.svg`)
    count++
  } else {
    console.log(`  skip — no existe: ${hex}.svg (${name})`)
  }
}

console.log(`\nRenombrados ${count} SVGs`)
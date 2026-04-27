#!/usr/bin/env node
'use strict'
/**
 * 2-build.js
 * Orchestrates the icon font build:
 *   1. Maintains unicode-map.json (creates or updates)
 *   2. Calls fantasticon API to generate TTF, woff, woff2, CSS, HTML
 *
 * Called by:
 *   npm run build      → node scripts/2-build.js && python3 scripts/patch-metrics.py && python3 scripts/optimize.py
 *   npm run build:bare → node scripts/2-build.js && python3 scripts/optimize.py
 */

const fs   = require('fs')
const path = require('path')
const { generateFonts, FontAssetType, OtherAssetType } = require('fantasticon')

// ── Config ────────────────────────────────────────────────────────────────────

const CONFIG_PATH     = path.resolve('font-config.json')
const UNICODE_MAP_PATH = path.resolve('unicode-map.json')
const PRIVATE_USE_START = 0xE000

let fontConfig = null
if (fs.existsSync(CONFIG_PATH)) {
  fontConfig = JSON.parse(fs.readFileSync(CONFIG_PATH, 'utf8'))
}

const iconFontName = fontConfig?.icon_font_name ?? 'icons'
const inputDir     = fontConfig?.input_svgs_dir  ?? './input/svgs'
const outputDir    = fontConfig?.output_dir      ?? './dist'
const fontHeight   = fontConfig?.fantasticon?.fontHeight ?? undefined
const descent      = fontConfig?.fantasticon?.descent    ?? undefined
const metrics      = fontConfig?.metrics                 ?? null

// ── Unicode map ────────────────────────────────────────────────────────────────

function svgNames(dir) {
  if (!fs.existsSync(dir)) {
    console.error(`Error: SVG directory not found: ${dir}`)
    process.exit(1)
  }
  return fs.readdirSync(dir)
    .filter(f => f.endsWith('.svg'))
    .map(f => path.basename(f, '.svg'))
    .sort()
}

function maxUsedCodepoint(map) {
  const values = Object.values(map)
    .map(v => (v ? parseInt(v, 16) : 0))
    .filter(n => !isNaN(n))
  return values.length ? Math.max(...values) : PRIVATE_USE_START - 1
}

function nextFree(map) {
  const used = new Set(
    Object.values(map).filter(Boolean).map(v => parseInt(v, 16))
  )
  let cp = PRIVATE_USE_START
  while (used.has(cp)) cp++
  return cp
}

function buildUnicodeMap() {
  const names = svgNames(inputDir)

  if (!fs.existsSync(UNICODE_MAP_PATH)) {
    // Fresh map — assign sequentially
    const map = {}
    let cp = PRIVATE_USE_START
    for (const name of names) {
      map[name] = cp.toString(16)
      cp++
    }
    fs.writeFileSync(UNICODE_MAP_PATH, JSON.stringify(map, null, 4) + '\n')
    console.log(`Created unicode-map.json with ${names.length} entries (0x${PRIVATE_USE_START.toString(16).toUpperCase()}…)`)
    return map
  }

  // Update existing map
  const map = JSON.parse(fs.readFileSync(UNICODE_MAP_PATH, 'utf8'))
  let added = 0, filled = 0

  // Fill in empty entries
  for (const [name, val] of Object.entries(map)) {
    if (!val) {
      const cp = nextFree(map)
      map[name] = cp.toString(16)
      filled++
    }
  }

  // Add new SVGs not yet in map
  for (const name of names) {
    if (!(name in map)) {
      const cp = nextFree(map)
      map[name] = cp.toString(16)
      added++
    }
  }

  fs.writeFileSync(UNICODE_MAP_PATH, JSON.stringify(map, null, 4) + '\n')

  const summary = []
  if (filled) summary.push(`${filled} entries auto-filled`)
  if (added)  summary.push(`${added} new icons added`)
  if (summary.length) {
    console.log(`Updated unicode-map.json: ${summary.join(', ')}`)
  } else {
    console.log(`unicode-map.json up to date (${Object.keys(map).length} entries)`)
  }

  return map
}

// ── Build ─────────────────────────────────────────────────────────────────────

async function build() {
  // Ensure output dir exists
  fs.mkdirSync(outputDir, { recursive: true })

  const rawMap = buildUnicodeMap()

  // Convert hex strings → integers for fantasticon codepoints
  const codepoints = {}
  for (const [name, hex] of Object.entries(rawMap)) {
    codepoints[name] = parseInt(hex, 16)
  }

  const config = {
    inputDir,
    outputDir,
    name: iconFontName,
    fontTypes: [FontAssetType.TTF, FontAssetType.WOFF, FontAssetType.WOFF2],
    assetTypes: [OtherAssetType.CSS, OtherAssetType.HTML],
    normalize: true,
    codepoints,
    templates: {
      html: path.resolve('templates/preview.hbs'),
      // Metrics are embedded here because fantasticon passes the full options
      // object as the HBS template context, and 'templates' has no validation.
      metrics:        metrics ?? null,
      sourceFontPath: fontConfig?.source_font ?? null,
    },
  }

  if (fontHeight !== undefined) config.fontHeight = fontHeight
  if (descent    !== undefined) config.descent    = descent

  console.log(`\nBuilding "${iconFontName}" → ${outputDir}`)
  if (fontConfig) {
    console.log(`  fontHeight: ${fontHeight}  descent: ${descent}`)
  } else {
    console.log('  (no font-config.json — using fantasticon defaults)')
  }

  await generateFonts(config)

  console.log('\nDone. Files written:')
  for (const ext of ['ttf', 'woff', 'woff2', 'css', 'html']) {
    const p = path.join(outputDir, `${iconFontName}.${ext}`)
    if (fs.existsSync(p)) {
      const kb = (fs.statSync(p).size / 1024).toFixed(1)
      console.log(`  ${p.padEnd(50)} ${kb} kB`)
    }
  }
}

build().catch(err => {
  console.error(err)
  process.exit(1)
})

#!/usr/bin/env python3
"""
patch-metrics.py
Patches the icon font TTF so its vertical metrics match BTG Sans exactly.
Run after fantasticon generates the TTF; re-export woff/woff2 from the patched TTF.

BTG Sans reference metrics (UPM 1000):
  OS/2 Typo  Ascender: 940   Descender: -260  LineGap: 0
  OS/2 Win   Ascent:  1000   Descent:    390
  hhea       Ascender: 940   Descender: -260  LineGap: 0
  capHeight: 700   xHeight: 500

Usage:
  python3 scripts/patch-metrics.py dist/icomoon-orquestraV4.ttf
"""

import sys
import os
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import compress

# ── Target metrics (mirror BTG Sans) ────────────────────────────────────────
TARGET = {
    # head
    "unitsPerEm": 1000,
    # OS/2
    "sTypoAscender":  940,
    "sTypoDescender": -260,
    "sTypoLineGap":   0,
    "usWinAscent":    1000,
    "usWinDescent":   390,   # stored as positive in OS/2
    "sxHeight":       500,
    "sCapHeight":     700,
    # hhea
    "hhea_ascent":    940,
    "hhea_descent":   -260,
    "hhea_lineGap":   0,
}

def patch(ttf_path):
    print(f"Loading {ttf_path} ...")
    font = TTFont(ttf_path)

    head = font["head"]
    os2  = font["OS/2"]
    hhea = font["hhea"]

    # ── head ────────────────────────────────────────────────────────────────
    old_upm = head.unitsPerEm
    head.unitsPerEm = TARGET["unitsPerEm"]

    # ── OS/2 ────────────────────────────────────────────────────────────────
    os2.sTypoAscender  = TARGET["sTypoAscender"]
    os2.sTypoDescender = TARGET["sTypoDescender"]
    os2.sTypoLineGap   = TARGET["sTypoLineGap"]
    os2.usWinAscent    = TARGET["usWinAscent"]
    os2.usWinDescent   = TARGET["usWinDescent"]
    os2.sxHeight       = TARGET["sxHeight"]
    os2.sCapHeight     = TARGET["sCapHeight"]

    # fsSelection bit 7 (USE_TYPO_METRICS) — tells the browser to use
    # Typo metrics for line-height instead of Win metrics.
    os2.fsSelection |= (1 << 7)

    # ── hhea ────────────────────────────────────────────────────────────────
    hhea.ascent   = TARGET["hhea_ascent"]
    hhea.descent  = TARGET["hhea_descent"]
    hhea.lineGap  = TARGET["hhea_lineGap"]

    # ── Save patched TTF ─────────────────────────────────────────────────────
    font.save(ttf_path)
    print(f"  ✔ Patched TTF saved: {ttf_path}")

    # ── Export woff2 from patched TTF ────────────────────────────────────────
    woff2_path = ttf_path.replace(".ttf", ".woff2")
    compress(ttf_path, woff2_path)
    print(f"  ✔ woff2 exported:    {woff2_path}")

    # ── Export woff from patched TTF ─────────────────────────────────────────
    woff_path = ttf_path.replace(".ttf", ".woff")
    font_woff = TTFont(ttf_path)
    font_woff.flavor = "woff"
    font_woff.save(woff_path)
    print(f"  ✔ woff  exported:    {woff_path}")

    # ── Summary ──────────────────────────────────────────────────────────────
    print()
    print("  Metrics applied:")
    print(f"    UPM:               {old_upm} → {TARGET['unitsPerEm']}")
    print(f"    OS/2 Typo:         {TARGET['sTypoAscender']} / {TARGET['sTypoDescender']} / gap {TARGET['sTypoLineGap']}")
    print(f"    OS/2 Win:          {TARGET['usWinAscent']} / {TARGET['usWinDescent']}")
    print(f"    hhea:              {TARGET['hhea_ascent']} / {TARGET['hhea_descent']} / gap {TARGET['hhea_lineGap']}")
    print(f"    capHeight:         {TARGET['sCapHeight']}   xHeight: {TARGET['sxHeight']}")
    print(f"    USE_TYPO_METRICS:  set (fsSelection bit 7)")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/patch-metrics.py <path-to.ttf>")
        sys.exit(1)
    patch(sys.argv[1])

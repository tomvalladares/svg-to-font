#!/usr/bin/env python3
"""
patch-metrics.py
Reads font-config.json and patches the generated TTF so its vertical metrics
match the source font exactly. Re-exports woff and woff2 from the patched TTF.

Run after 2-build.js. Called automatically by `npm run build`.
If font-config.json does not exist, prints a notice and exits cleanly.

Usage (direct):
  python3 scripts/patch-metrics.py
"""

import json
import os
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import compress

CONFIG_PATH = "font-config.json"


def load_config():
    if not os.path.exists(CONFIG_PATH):
        print(f"[patch-metrics] No {CONFIG_PATH} found — skipping metric patch.")
        sys.exit(0)
    with open(CONFIG_PATH) as f:
        return json.load(f)


def patch(config):
    name       = config["icon_font_name"]
    output_dir = config["output_dir"]
    m          = config["metrics"]

    ttf_path = os.path.join(output_dir, f"{name}.ttf")
    if not os.path.exists(ttf_path):
        print(f"[patch-metrics] TTF not found: {ttf_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Patching {ttf_path} …")
    font = TTFont(ttf_path)

    os2  = font["OS/2"]
    hhea = font["hhea"]

    # OS/2 Typo
    os2.sTypoAscender  = m["typoAscender"]
    os2.sTypoDescender = m["typoDescender"]
    os2.sTypoLineGap   = m["typoLineGap"]
    # OS/2 Win
    os2.usWinAscent  = m["winAscent"]
    os2.usWinDescent = m["winDescent"]   # stored as positive in spec
    # OS/2 cap/x
    os2.sCapHeight = m["capHeight"]
    os2.sxHeight   = m["xHeight"]
    # USE_TYPO_METRICS — tells browsers to use Typo metrics for line-height
    os2.fsSelection |= (1 << 7)

    # hhea
    hhea.ascent  = m["hheaAscender"]
    hhea.descent = m["hheaDescender"]
    hhea.lineGap = m["hheaLineGap"]

    # Save patched TTF
    font.save(ttf_path)
    ttf_kb = os.path.getsize(ttf_path) / 1024
    print(f"  ✔ TTF saved:   {ttf_path}  ({ttf_kb:.1f} kB)")

    # Re-export woff2
    woff2_path = os.path.join(output_dir, f"{name}.woff2")
    compress(ttf_path, woff2_path)
    woff2_kb = os.path.getsize(woff2_path) / 1024
    print(f"  ✔ woff2:       {woff2_path}  ({woff2_kb:.1f} kB)")

    # Re-export woff
    woff_path = os.path.join(output_dir, f"{name}.woff")
    font_woff = TTFont(ttf_path)
    font_woff.flavor = "woff"
    font_woff.save(woff_path)
    woff_kb = os.path.getsize(woff_path) / 1024
    print(f"  ✔ woff:        {woff_path}  ({woff_kb:.1f} kB)")

    print()
    print("  Metrics applied:")
    print(f"    OS/2 Typo:        {m['typoAscender']} / {m['typoDescender']} / gap {m['typoLineGap']}")
    print(f"    OS/2 Win:         {m['winAscent']} / {m['winDescent']}")
    print(f"    capHeight:        {m['capHeight']}   xHeight: {m['xHeight']}")
    print(f"    hhea:             {m['hheaAscender']} / {m['hheaDescender']} / gap {m['hheaLineGap']}")
    print(f"    USE_TYPO_METRICS: set (fsSelection bit 7)")


if __name__ == "__main__":
    config = load_config()
    patch(config)

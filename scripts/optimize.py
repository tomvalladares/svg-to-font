#!/usr/bin/env python3
"""
optimize.py
Optimizes the final icon font files using fontTools.subset.

Runs after patch-metrics.py (or directly after 2-build.js for build:bare).
Works with or without font-config.json.

Optimizations applied:
  - Drop GSUB table (unused in icon fonts)
  - Strip hinting (saves ~30%)
  - Recalculate average width

Usage (direct):
  python3 scripts/optimize.py
"""

import json
import os
import sys
import io
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import compress as woff2_compress
from fontTools import subset as ft_subset

CONFIG_PATH = "font-config.json"


def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH) as f:
            return json.load(f)
    return None


def file_kb(path):
    return os.path.getsize(path) / 1024


def optimize():
    config     = load_config()
    name       = config["icon_font_name"] if config else "icons"
    output_dir = config["output_dir"]     if config else "./dist"

    ttf_path = os.path.join(output_dir, f"{name}.ttf")
    if not os.path.exists(ttf_path):
        print(f"[optimize] TTF not found: {ttf_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Optimizing {ttf_path} …")
    before_ttf = file_kb(ttf_path)

    # ── fontTools.subset ──────────────────────────────────────────────────────
    opts = ft_subset.Options()
    opts.drop_tables        += ["GSUB"]
    opts.no_hinting          = True
    opts.recalc_average_width = True
    opts.ignore_missing_glyphs = True

    font = TTFont(ttf_path)
    subsetter = ft_subset.Subsetter(options=opts)
    subsetter.populate(glyphs=font.getGlyphOrder())  # keep all glyphs
    subsetter.subset(font)

    font.save(ttf_path)
    after_ttf = file_kb(ttf_path)
    saving = before_ttf - after_ttf
    pct    = (saving / before_ttf * 100) if before_ttf else 0
    print(f"  ✔ TTF:   {ttf_path}")
    print(f"          {before_ttf:.1f} kB → {after_ttf:.1f} kB  (−{saving:.1f} kB, {pct:.0f}%)")

    # ── Re-export woff2 ───────────────────────────────────────────────────────
    woff2_path = os.path.join(output_dir, f"{name}.woff2")
    before_w2  = file_kb(woff2_path) if os.path.exists(woff2_path) else 0
    woff2_compress(ttf_path, woff2_path)
    after_w2  = file_kb(woff2_path)
    saving_w2 = before_w2 - after_w2
    pct_w2    = (saving_w2 / before_w2 * 100) if before_w2 else 0
    print(f"  ✔ woff2: {woff2_path}")
    if before_w2:
        print(f"          {before_w2:.1f} kB → {after_w2:.1f} kB  (−{saving_w2:.1f} kB, {pct_w2:.0f}%)")
    else:
        print(f"          {after_w2:.1f} kB")

    # ── Re-export woff ────────────────────────────────────────────────────────
    woff_path = os.path.join(output_dir, f"{name}.woff")
    before_w  = file_kb(woff_path) if os.path.exists(woff_path) else 0
    font_woff = TTFont(ttf_path)
    font_woff.flavor = "woff"
    font_woff.save(woff_path)
    after_w  = file_kb(woff_path)
    saving_w = before_w - after_w
    pct_w    = (saving_w / before_w * 100) if before_w else 0
    print(f"  ✔ woff:  {woff_path}")
    if before_w:
        print(f"          {before_w:.1f} kB → {after_w:.1f} kB  (−{saving_w:.1f} kB, {pct_w:.0f}%)")
    else:
        print(f"          {after_w:.1f} kB")

    print("\nOptimization complete.")


if __name__ == "__main__":
    optimize()

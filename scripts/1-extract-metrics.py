#!/usr/bin/env python3
"""
1-extract-metrics.py
Reads vertical metrics from any TTF/OTF/WOFF2 and writes font-config.json.

Usage:
  python3 scripts/1-extract-metrics.py fonts/mi-fuente.woff2
  python3 scripts/1-extract-metrics.py fonts/mi-fuente.woff2 --name my-icons --svgs ./input/svgs --output-dir ./dist
"""

import argparse
import json
import os
import sys
from pathlib import Path
from fontTools.ttLib import TTFont


def load_font(path: str) -> TTFont:
    return TTFont(path, recalcTimestamp=False)


def extract_metrics(font: TTFont) -> dict:
    head = font["head"]
    os2  = font["OS/2"]
    hhea = font["hhea"]

    return {
        "unitsPerEm":    head.unitsPerEm,
        "typoAscender":  os2.sTypoAscender,
        "typoDescender": os2.sTypoDescender,
        "typoLineGap":   os2.sTypoLineGap,
        "winAscent":     os2.usWinAscent,
        "winDescent":    os2.usWinDescent,
        "capHeight":     os2.sCapHeight,
        "xHeight":       os2.sxHeight,
        "hheaAscender":  hhea.ascent,
        "hheaDescender": hhea.descent,
        "hheaLineGap":   hhea.lineGap,
    }


def build_config(font_path: str, name: str, svgs_dir: str, output_dir: str, metrics: dict) -> dict:
    upm    = metrics["unitsPerEm"]
    ascend = metrics["typoAscender"]
    return {
        "icon_font_name": name,
        "input_svgs_dir": svgs_dir,
        "output_dir":     output_dir,
        "source_font":    font_path,
        "metrics":        metrics,
        "fantasticon": {
            "fontHeight": upm,
            # Centers the icon glyph at the cap-height midpoint so it visually
            # aligns with capital letters in the reference font.
            # descent = (UPM - capHeight) / 2  →  icon center = capHeight / 2
            "descent":    (upm - metrics["capHeight"]) // 2,
        },
    }


def merge_configs(existing: dict, new: dict) -> dict:
    """
    Deep-merge new into existing, preserving manually edited scalar values in
    existing except for the 'metrics' and 'fantasticon' blocks which are always
    refreshed from the font (the user can still edit them after running setup).
    """
    merged = {**existing, **new}
    merged["metrics"]     = new["metrics"]
    merged["fantasticon"] = new["fantasticon"]
    return merged


def main():
    parser = argparse.ArgumentParser(description="Extract font metrics and write font-config.json")
    parser.add_argument("font", help="Path to source font (TTF, OTF, WOFF2)")
    parser.add_argument("--name",       default=None, help="Icon font name (default: font filename stem)")
    parser.add_argument("--svgs",       default="./input/svgs", help="SVG input directory (default: ./input/svgs)")
    parser.add_argument("--output-dir", default="./dist",       help="Build output directory (default: ./dist)")
    args = parser.parse_args()

    font_path = args.font
    if not os.path.exists(font_path):
        print(f"Error: font file not found: {font_path}", file=sys.stderr)
        sys.exit(1)

    stem = Path(font_path).stem
    name = args.name or stem

    print(f"Loading {font_path} …")
    font    = load_font(font_path)
    metrics = extract_metrics(font)

    new_config = build_config(font_path, name, args.svgs, args.output_dir, metrics)

    config_path = "font-config.json"
    if os.path.exists(config_path):
        with open(config_path) as f:
            existing = json.load(f)
        config = merge_configs(existing, new_config)
        print(f"Merged with existing {config_path}")
    else:
        config = new_config

    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)
        f.write("\n")

    print(f"\nWrote {config_path}")
    print(f"  icon_font_name : {config['icon_font_name']}")
    print(f"  input_svgs_dir : {config['input_svgs_dir']}")
    print(f"  output_dir     : {config['output_dir']}")
    print(f"  source_font    : {config['source_font']}")
    print()
    print("  Metrics extracted:")
    m = metrics
    print(f"    unitsPerEm    : {m['unitsPerEm']}")
    print(f"    OS/2 Typo     : ascender {m['typoAscender']}  descender {m['typoDescender']}  lineGap {m['typoLineGap']}")
    print(f"    OS/2 Win      : ascent {m['winAscent']}  descent {m['winDescent']}")
    print(f"    capHeight     : {m['capHeight']}   xHeight: {m['xHeight']}")
    print(f"    hhea          : ascender {m['hheaAscender']}  descender {m['hheaDescender']}  lineGap {m['hheaLineGap']}")
    print()
    fc = config["fantasticon"]
    print(f"  fantasticon.fontHeight : {fc['fontHeight']}")
    print(f"  fantasticon.descent    : {fc['descent']}")


if __name__ == "__main__":
    main()

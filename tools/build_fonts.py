"""Builds the three small web fonts the site serves from assets/fonts.

Sources are the variable TTFs from https://github.com/google/fonts (SIL Open Font License 1.1):
  ofl/manrope/Manrope[wght].ttf
  ofl/bodonimoda/BodoniModa[opsz,wght].ttf
  ofl/bodonimoda/BodoniModa-Italic[opsz,wght].ttf
Each font is cut down to the weights and characters the site uses, then saved as WOFF2.
Usage: python3 build_fonts.py <folder with the three TTFs> <output folder>
"""
import sys, os, io
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

SRC, OUT = sys.argv[1], sys.argv[2]
UNICODES = ("U+0020-007E,U+00A0-00FF,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,"
            "U+2022,U+2026,U+20B9,U+2122,U+2192")
JOBS = [
    ("Manrope-wght.ttf", {"wght": (400, 700)}, "manrope.woff2",
     ["kern", "liga", "calt", "locl", "tnum", "pnum", "case"]),
    ("BodoniModa-opsz-wght.ttf", {"wght": (500, 700)}, "bodoni-moda.woff2",
     ["kern", "liga", "ccmp", "locl", "lnum", "pnum", "case"]),
    ("BodoniModa-Italic-opsz-wght.ttf", {"wght": 500}, "bodoni-moda-italic.woff2",
     ["kern", "liga", "ccmp", "locl", "lnum", "pnum", "case"]),
]
for src, limits, out, feats in JOBS:
    font = TTFont(os.path.join(SRC, src))
    font = instancer.instantiateVariableFont(font, limits)
    buf = io.BytesIO(); font.save(buf); buf.seek(0)   # reload so the subsetter sees clean tables
    font = TTFont(buf)
    opts = subset.Options()
    opts.layout_features = feats
    opts.flavor = "woff2"
    opts.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]   # keep copyright and licence names
    opts.notdef_outline = True
    opts.hinting = False
    opts.desubroutinize = True
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=subset.parse_unicodes(UNICODES))
    sub.subset(font)
    path = os.path.join(OUT, out)
    font.flavor = "woff2"
    font.save(path)
    axes = [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes] if "fvar" in font else []
    print(f"{out:28s} {os.path.getsize(path):6d} bytes  axes={axes}  glyphs={len(font.getGlyphOrder())}")

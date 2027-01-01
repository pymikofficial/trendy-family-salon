"""Builds the small web fonts the site serves from assets/fonts.

Sources are the TTFs from https://github.com/google/fonts (SIL Open Font License 1.1):
  ofl/manrope/Manrope[wght].ttf
  ofl/bodonimoda/BodoniModa[opsz,wght].ttf
  ofl/bodonimoda/BodoniModa-Italic[opsz,wght].ttf
  ofl/tirobangla/TiroBangla-Regular.ttf and TiroBangla-Italic.ttf
  ofl/tirodevanagarihindi/TiroDevanagariHindi-Regular.ttf and TiroDevanagariHindi-Italic.ttf
Each font is cut down to the weights and characters the site uses, then saved as WOFF2.
The Bengali and Hindi cuts keep the whole alphabet and every joined letter, so new words
never need new fonts.

Usage: python3 build_fonts.py <folder with the TTFs> <output folder> [only names containing this]
"""
import sys, os, io
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

SRC, OUT = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3] if len(sys.argv) > 3 else ""
LATIN = ("U+0020-007E,U+00A0-00FF,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,"
         "U+2022,U+2026,U+20B9,U+2122,U+2192")
MARKS = "U+0020,U+0021,U+0028,U+0029,U+002C-002E,U+003F,U+00A0,U+2018,U+2019,U+201C,U+201D,U+0964,U+0965,U+200C,U+200D,U+25CC,"
BENGALI = MARKS + ("U+0981-0983,U+0985-098C,U+098F,U+0990,U+0993-09A8,U+09AA-09B0,U+09B2,U+09B6-09B9,U+09BC-09C4,"
                   "U+09C7,U+09C8,U+09CB-09CE,U+09D7,U+09DC,U+09DD,U+09DF-09E3,U+09E6-09EF")
HINDI = MARKS + "U+0900-0903,U+0905-0939,U+093C-094D,U+0950,U+0958-0963,U+0966-0970,U+0972"
# Everything Bengali and Devanagari need to join and place their letters
JOINING = ["nukt", "akhn", "rphf", "rkrf", "pref", "blwf", "half", "pstf", "vatu", "cjct", "init", "pres", "abvs", "blws",
           "psts", "haln", "rclt", "calt", "ccmp", "liga", "locl", "kern", "dist", "abvm", "blwm", "mark", "mkmk"]
SANS = ["kern", "liga", "calt", "locl", "tnum", "pnum", "case"]
SERIF = ["kern", "liga", "ccmp", "locl", "lnum", "pnum", "case"]
JOBS = [
    ("Manrope-wght.ttf", {"wght": (400, 700)}, "manrope.woff2", LATIN, SANS),
    ("BodoniModa-opsz-wght.ttf", {"wght": (500, 700)}, "bodoni-moda.woff2", LATIN, SERIF),
    ("BodoniModa-Italic-opsz-wght.ttf", {"wght": 500}, "bodoni-moda-italic.woff2", LATIN, SERIF),
    ("TiroBangla-Regular.ttf", None, "tiro-bangla.woff2", BENGALI, JOINING),
    ("TiroBangla-Italic.ttf", None, "tiro-bangla-italic.woff2", BENGALI, JOINING),
    ("TiroDevanagariHindi-Regular.ttf", None, "tiro-hindi.woff2", HINDI, JOINING),
    ("TiroDevanagariHindi-Italic.ttf", None, "tiro-hindi-italic.woff2", HINDI, JOINING),
]
for src, limits, out, letters, feats in JOBS:
    if ONLY not in out:
        continue
    font = TTFont(os.path.join(SRC, src))
    if limits:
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
    sub.populate(unicodes=subset.parse_unicodes(letters))
    sub.subset(font)
    path = os.path.join(OUT, out)
    font.flavor = "woff2"
    font.save(path)
    axes = [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes] if "fvar" in font else []
    print(f"{out:28s} {os.path.getsize(path):6d} bytes  axes={axes}  glyphs={len(font.getGlyphOrder())}")

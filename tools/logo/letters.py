"""The two lines of the logo as shapes, TRENDY FAMILY SALON and HAIR, BEAUTY, FAMILY CARE, set on the measures of the original.
The typefaces are Playfair Display and Montserrat, both free (SIL Open Font License)."""
import os
import numpy as np
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")


def face(name):
    f = TTFont(os.path.join(HERE, name + ".woff2"))
    return f.getGlyphSet(), f.getBestCmap()


SERIF, SANS = face("playfair-display-latin-500-normal"), face("montserrat-latin-500-normal")


def glyph(font, letter, steps=14):
    """One letter as a shape, and its width."""
    shapes, names = font
    pen, rings, run = DecomposingRecordingPen(shapes), [], []
    shapes[names[ord(letter)]].draw(pen)
    for what, at in pen.value:
        if what == "moveTo":
            run = [at[0]]
        elif what == "lineTo":
            run.append(at[0])
        elif what == "qCurveTo":
            start = run[-1]
            for i in range(len(at) - 1):
                c = at[i]
                end = at[i + 1] if i == len(at) - 2 else ((c[0] + at[i + 1][0]) / 2, (c[1] + at[i + 1][1]) / 2)
                run += [tuple((1 - t) ** 2 * start[k] + 2 * (1 - t) * t * c[k] + t * t * end[k] for k in (0, 1)) for t in np.linspace(0, 1, steps + 1)[1:]]
                start = end
        elif len(run) > 2:
            rings.append(run)
            run = []
    area = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))
    solid = unary_union([Polygon(r).buffer(0) for r in rings if area(r) < 0])
    return solid.difference(unary_union([Polygon(r).buffer(0) for r in rings if area(r) > 0])).buffer(0), shapes[names[ord(letter)]].width


def straight_r():
    """The R of the logo stands on a straight leg, so the bowl of this typeface's R gets the leg of its K."""
    r, k = glyph(SERIF, "R")[0], glyph(SERIF, "K")[0]
    top = r.difference(box(322, -20, 800, 338))
    leg = k.intersection(Polygon([(268, 352), (415, 352), (720, -20), (415, -20), (415, 40), (300, 200)]))
    return unary_union([top, leg]).buffer(4, 24).buffer(-4, 24), 640


def line(words, font, scale, x0, x1, base, space, dot=0, fat=0):
    """A line from x0 to x1, the air between the letters worked out from the width."""
    run = []
    for i, c in enumerate(words):
        if c == " ":
            run.append((None, dot if dot and "\u2022" in (words[i - 1], words[i + 1]) else space))
        elif c == "\u2022":
            run.append((Point(70, 350).buffer(68, 32), 140))
        else:
            run.append(straight_r() if font is SERIF and c == "R" else glyph(font, c))
    first, last = run[0], run[-1]
    left = first[0].bounds[0]
    natural = sum(w for _, w in run) - left - (last[1] - last[0].bounds[2])
    air = ((x1 - x0) / scale - natural) / (len(run) - 1)
    x, out = -left, []
    for shape, width in run:
        if shape is not None:
            out.append(affinity.affine_transform(shape.buffer(fat, join_style="mitre") if fat else shape, [scale, 0, 0, -scale, x0 + x * scale, base]))
        x += width + air
    return unary_union(out)


NAME = line("TRENDY FAMILY SALON", SERIF, 92.4 / 708, 83, 1697, 1568, 214, fat=4.5)
SMALL = line("HAIR \u2022 BEAUTY \u2022 FAMILY CARE", SANS, 40 / 700, 322, 1466, 1695, 320, dot=532)
# for print at card size, the last line a little larger so that it stays readable
SMALL_PRINT = affinity.translate(affinity.scale(SMALL, 1.27, 1.27, origin=(894, 1655)), 0, 16).buffer(.7, join_style="mitre")

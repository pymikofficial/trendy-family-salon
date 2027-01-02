"""Colours the shapes of the logo. light is for white grounds, dark is for black ones."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shapely import affinity
from logo import letters, shapes as S
from logo.curves import path

BLADE_A = [(0, "#edc988"), (.10, "#d9a558"), (.22, "#f0cf8c"), (.31, "#d8ab5e"), (.385, "#a9742f"), (.43, "#d6a853"), (.475, "#f6d88f"), (.56, "#fae3a2"), (.625, "#eecb7a"),
           (.675, "#b98536"), (.72, "#a26b28"), (.77, "#c69342"), (.81, "#dcb05a"), (.86, "#b98839"), (.93, "#8f622a"), (1, "#6d4a20")]
BLADE_B = [(0, "#edc988"), (.10, "#d9a558"), (.22, "#f0cf8c"), (.31, "#d8ab5e"), (.40, "#b98437"), (.47, "#9a6627"), (.515, "#f3d68c"), (.555, "#fde8aa"), (.60, "#eecb7a"),
           (.65, "#bd8a38"), (.69, "#a66e2a"), (.735, "#c69342"), (.785, "#e6bd68"), (.83, "#cb9a48"), (.90, "#95682c"), (1, "#6d4a20")]
TONES = {
    "light": dict(edge="#5f3d10", rim="#fff0c6", facet="#82521a", screw="#8a5c1e", arc="#9a7638", arcin="#c9b78e", ground="#ffffff",
                  grown=[(0, "#85582a"), (.18, "#8f6432"), (.36, "#cbaa62"), (.5, "#e0c480"), (.64, "#c39a50"), (.84, "#8a5c2a"), (1, "#7f5326")],
                  child=[(0, "#8c6130"), (.28, "#a98345"), (.5, "#e2ca88"), (.72, "#b08a49"), (1, "#a17c40")],
                  words=[(0, "#86602e"), (.2, "#8c652f"), (.42, "#b8914a"), (.52, "#cbab5c"), (.62, "#bd9a50"), (.82, "#8e6730"), (1, "#85602c")]),
    "dark": dict(edge="#6b4413", rim="#fff3cf", facet="#8a5a20", screw="#8a5c1e", arc="#c8993f", arcin="#8f7138", ground="#0f0e0c",
                 grown=[(0, "#b27f38"), (.18, "#c08c40"), (.36, "#e3bf70"), (.5, "#f4dc98"), (.64, "#e3bf70"), (.84, "#c08c40"), (1, "#b27f38")],
                 child=[(0, "#bb8840"), (.28, "#d2a556"), (.5, "#f6e0a0"), (.72, "#d6aa5b"), (1, "#c4954a")],
                 words=[(0, "#c29045"), (.2, "#cf9f52"), (.42, "#eccb80"), (.52, "#f6e0a2"), (.62, "#eccb80"), (.82, "#cf9f52"), (1, "#c29045")])}
GROWN, CHILD = ("woman_head", "woman", "woman_arm", "man_head", "man", "man_arm"), ("child_head", "child", "hands")
BOX = {"full": (43, 47, 1694, 1690), "mark": (244, 62, 1300, 1324), "name": (83, 1471, 1614, 101), "print": (83, 87, 1614, 1654)}


def gradient(name, stops, x1, y1, x2, y2):
    return (f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>")


def rims(shape, dx=6, dy=3.4):
    """The edge of the metal that the light does not reach, and the edge that shines."""
    dark = shape.difference(affinity.translate(shape, dx, -dy)).buffer(-.35).buffer(.35)
    return dark, shape.difference(affinity.translate(shape, -dx * .62, dy * .62)).buffer(-.35).buffer(.35).difference(dark)


def svg(tone, kind="full", ground=False, fine=True, ids="", box=None, round_=0):
    """kind is full (drawing and words), mark (drawing only), name (the name only), print (full, for a card) or icon (bolder, for tiny sizes).
    ids goes before every name inside, so that two logos can stand on one page."""
    t, icon = TONES[tone], kind == "icon"
    p = (lambda s: path(s)) if fine else (lambda s: path(s, tol=.9, dec=0))
    w = lambda s: path(s, tol=.07, corner=12, dec=2) if fine else path(s, tol=.16, corner=12, dec=1)
    defs, body = "", ""
    if kind != "name":
        defs = (gradient("a", BLADE_A, 672, 100, 1090, 1160) + gradient("b", BLADE_B, 1118, 100, 696, 1160) + gradient("f", t["grown"], 486, 0, 1303, 0)
                + gradient("k", t["child"], 747, 0, 1035, 0))
        fat = (lambda s, k=7: s.buffer(k)) if icon else (lambda s, k=0: s)
        family = "".join(f'<path fill="url(#{g})" d="{"".join(p(fat(S.LINES[n])) for n in names)}"/>' for g, names in (("f", GROWN), ("k", CHILD[:2] if icon else CHILD)))
        if icon:
            body = family + f'<path fill="url(#b)" d="{p(fat(S.LOWER, 4))}"/><path fill="url(#a)" d="{p(fat(S.UPPER, 4))}"/>'
        else:
            defs += (gradient("c", [(0, t["arcin"]), (.25, t["arc"]), (.75, t["arc"]), (1, t["arcin"])], 0, 240, 0, 1230)
                     + '<radialGradient id="s" gradientUnits="userSpaceOnUse" cx="899" cy="627" r="20"><stop offset="0" stop-color="#fff6d8"/><stop offset=".55" stop-color="#f2d088"/>'
                     '<stop offset="1" stop-color="#b9863a"/></radialGradient>')
            (ud, ul), (ld, ll) = rims(S.UPPER), rims(S.LOWER)
            body = (f'<path fill="url(#c)" d="{p(S.ARCS)}"/><path fill="{t["arcin"]}" d="{p(S.ARCS_IN)}"/>{family}'
                    f'<path fill="url(#b)" d="{p(S.LOWER)}"/><path fill="{t["facet"]}" d="{p(S.NECK)}{p(S.BOLSTER)}"/><path fill="{t["rim"]}" fill-opacity=".62" d="{p(ll)}"/><path fill="{t["edge"]}" d="{p(ld)}"/>'
                    f'<path fill="url(#a)" d="{p(S.UPPER)}"/><path fill="{t["rim"]}" fill-opacity=".62" d="{p(ul)}"/><path fill="{t["edge"]}" d="{p(ud)}"/><path fill="{t["edge"]}" d="{p(S.NOTCH)}"/>'
                    f'<circle cx="895" cy="633" r="16.5" fill="url(#s)" stroke="{t["screw"]}" stroke-width="3.6"/>')
    if kind in ("full", "name", "print"):
        defs += gradient("w", t["words"], 83, 0, 1697, 0)
        lines = {"full": (letters.NAME, letters.SMALL), "name": (letters.NAME,), "print": (letters.NAME.buffer(1.1, join_style="mitre"), letters.SMALL_PRINT)}[kind]
        body += "".join(f'<path fill="url(#w)" d="{w(s)}"/>' for s in lines)
    x, y, wide, high = box or BOX[kind]
    back = f'<rect x="{x}" y="{y}" width="{wide}" height="{high}"{f""" rx="{round_}" """.rstrip() if round_ else ""} fill="{t["ground"]}"/>' if ground else ""
    out = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {wide} {high}"><defs>{defs}</defs>{back}{body}</svg>'
    return out.replace("url(#", f"url(#{ids}").replace('id="', f'id="{ids}') if ids else out

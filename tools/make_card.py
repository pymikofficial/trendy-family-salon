"""Draws the visiting cards of the salon, one steel card for Munawar and the same design on thick paper
for everyone he meets. Run it on a computer, not on Netlify.

    python3 tools/make_card.py

It writes:
  print/trendy-metal-card.pdf         for the card maker, 86 x 54 mm with 3 mm of extra colour on every
                                      side for cutting. Page 1 is the front, page 2 the back, page 3 shows
                                      where no ink goes, because the scissors are the bare steel of the card
  print/trendy-paper-card.pdf         the same card for a print shop, on thick paper (300 GSM or more),
                                      with the scissors printed in silver grey
  print/trendy-metal-card-front.png   the two sides as pictures, at the cut size
  print/trendy-metal-card-back.png
  site/assets/img/contact.jpg         the small picture a phone keeps with the saved contact
  src/card-front.svg                  the name and the scissors for the top of the page the QR opens

The card is 86 x 54 mm, the size of an ATM card, so it fits a wallet. The QR opens <site>/card.
That address is on every card already made, so never remove the card page from build.py and never
rename the Netlify project. The netlify.app address keeps working after a .com is added.

Needs Google Chrome, playwright, Pillow, segno (draws the QR code), shapely and svgpathtools (cut the
scissors out of the ink), uharfbuzz (turns the name into shapes) and, to read the code back as a check,
opencv-python-headless. Run python3 build.py afterwards, because the contact file holds the picture.
"""
import io, math, os, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
import build
import segno
import uharfbuzz as hb
from PIL import Image
from playwright.sync_api import sync_playwright
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from svgpathtools import parse_path

OUT, NAME = os.path.join(ROOT, "print"), "trendy-metal-card"
CARD_URL = build.ORIGIN + "/card"
W, H, BLEED = 86, 54, 3                                  # millimetres
INK, GOLD, IVORY = "#0f0e0c", "#e2b43c", "#f6f0e3"
OWNER, PHONE = "Munawar", build.show(build.FACTS["whatsapp"])
WHAT = "Hair, beauty and family care"                    # the line on the salon's own T-shirts
SCAN = ("Scan for", "prices, photos", "and booking")
WHERE = "Prince Anwar Shah Road, opposite Lake Gardens flyover, near South City Mall. Open every day."
BY = "Designed by cosmik.work"                           # small, on the back of every client's card
OPEN, TURN, SIZE, PIVOT = 30, 13, .2425, (70.1, 29.1)    # how wide the scissors open, their tilt, size and place


# ---------- the scissors, as clean shapes. Pivot at 0,0, blades up, rings down ----------
def half(side, rest=False):
    """One blade with its ring. side is 1 or -1, rest adds the small finger rest below the ring."""
    p = lambda x, y: f"{side * x:.3f} {y:.3f}"
    oval = lambda x, y, a, b: f"M{p(x - a, y)} A{a} {b} 0 1 1 {p(x + a, y)} A{a} {b} 0 1 1 {p(x - a, y)} Z"
    blade = (f"M{p(-4.4, 6.5)} C{p(-6.2, 1)} {p(-6.7, -7)} {p(-6.3, -17)} C{p(-5.4, -48)} {p(-2.7, -79)} {p(.6, -106)} "
             f"C{p(.9, -107.4)} {p(1.5, -107.2)} {p(1.6, -105.8)} C{p(2.2, -96)} {p(2.7, -58)} {p(3.3, -15)} "
             f"C{p(3.6, -6)} {p(5, .5)} {p(7.6, 8)} C{p(11.2, 18.5)} {p(14.2, 28)} {p(17.2, 42.5)} L{p(10, 45.5)} "
             f"C{p(8.4, 32)} {p(3.6, 19.5)} {p(-4.4, 6.5)} Z")
    cx, cy, rx, ry = 16.4, 57.6, 16.4, 18.0
    parts = [polygon(blade), polygon(oval(cx, cy, rx, ry)).difference(polygon(oval(cx, cy, 11.4, 12.8)))]
    if rest:
        on = lambda deg: (cx + (rx - .8) * math.cos(math.radians(deg)), cy + (ry - .8) * math.sin(math.radians(deg)))
        a, b = on(40), on(84)
        parts.append(polygon(f"M{p(*a)} C{p(a[0] + .4, a[1] + 5)} {p(33.4, 80.6)} {p(39.6, 84)} C{p(41, 84.8)} {p(40.5, 86.7)} {p(38.9, 86.6)} "
                             f"C{p(30.2, 86.2)} {p(23.2, 82.4)} {p(*b)} Z"))
    return unary_union(parts)


def polygon(path):
    points = []
    for piece in parse_path(path):
        steps = max(2, int(piece.length() / .25))
        points += [(piece.point(i / steps).real, piece.point(i / steps).imag) for i in range(steps)]
    return Polygon(points).buffer(0)


def scissors():
    """The two halves in card millimetres, with a fine line of ink where one crosses over the other."""
    under, over = affinity.rotate(half(-1), OPEN / 2, (0, 0)), affinity.rotate(half(1, True), -OPEN / 2, (0, 0))
    screw = Point(0, 0).buffer(4.1, 64).difference(Point(0, 0).buffer(2.9, 64)).union(LineString([(-2, 1.1), (2, -1.1)]).buffer(.58))
    under, over = under.difference(over.buffer(1.25, 32)).difference(screw), over.difference(screw)
    place = lambda s: affinity.translate(affinity.scale(affinity.rotate(s, TURN, (0, 0)), SIZE, SIZE, origin=(0, 0)), *PIVOT)
    return place(under), place(over)


def d(shape):
    """A shapely shape as an SVG path, holes included."""
    rings = []
    for g in getattr(shape, "geoms", [shape]):
        rings += [g.exterior, *g.interiors]
    return "".join("M" + "L".join(f"{x:.3f} {y:.3f}" for x, y in r.coords[:-1]) + "Z" for r in rings)


UNDER, OVER = scissors()
STEEL = unary_union([UNDER, OVER])
SHEET = box(-BLEED, -BLEED, W + BLEED, H + BLEED)
SHINE = ('<defs><linearGradient id="s1" x1="0" x2="1"><stop offset="0" stop-color="#8f949b"/><stop offset=".42" stop-color="#e9ecef"/>'
         '<stop offset=".58" stop-color="#f7f8f9"/><stop offset="1" stop-color="#a3a8ae"/></linearGradient>'
         '<linearGradient id="s2" x1="0" x2="1" y2=".25"><stop offset="0" stop-color="#b4b9bf"/><stop offset=".34" stop-color="#fbfcfc"/>'
         '<stop offset=".7" stop-color="#c3c7cc"/><stop offset="1" stop-color="#8b9097"/></linearGradient></defs>')

STYLE = f"""
@font-face{{font-family:BM;font-weight:500 700;src:url(assets/fonts/bodoni-moda.woff2)}}
@font-face{{font-family:BM;font-style:italic;font-weight:500;src:url(assets/fonts/bodoni-moda-italic.woff2)}}
@font-face{{font-family:MR;font-weight:400 700;src:url(assets/fonts/manrope.woff2)}}
@page{{size:{W + 2 * BLEED}mm {H + 2 * BLEED}mm;margin:0}}
*{{box-sizing:border-box;margin:0}}
.sheet{{position:relative;width:{W + 2 * BLEED}mm;height:{H + 2 * BLEED}mm;overflow:hidden;break-after:page}}
.sheet:last-child{{break-after:auto}}
.art{{position:absolute;inset:0;width:100%;height:100%;display:block}}
.card{{position:absolute;left:{BLEED}mm;top:{BLEED}mm;width:{W}mm;height:{H}mm;color:{IVORY};font-family:MR}}
.card p{{position:absolute;white-space:nowrap}}
/* the thin strokes of this typeface are kept thicker than on a screen, so they survive printing on steel */
.name{{left:4.75mm;top:4.1mm;font:600 10mm/.98 BM;font-variation-settings:"opsz" 11;letter-spacing:-.015em}}
.name em{{font-weight:500;color:{GOLD}}}
.what{{left:5.2mm;top:26.9mm;font-size:2.95mm;font-weight:600;line-height:1.3}}
.who{{left:5.2mm;bottom:4.4mm;font-size:3.55mm;font-weight:700;line-height:1.36}}
.qr{{position:absolute;left:5mm;top:8mm;width:38mm;height:38mm;padding:4.1mm;background:{IVORY};border-radius:1.6mm}}
.qr svg{{display:block;width:100%;height:100%}}
.card .scan{{left:48.5mm;top:7.3mm;font:500 italic 5.35mm/1.2 BM;font-variation-settings:"opsz" 6;color:{GOLD}}}
.card .where{{left:48.6mm;right:5mm;bottom:12.1mm;font-size:2.5mm;font-weight:600;line-height:1.42;white-space:normal;text-wrap:pretty}}
.card .by{{left:48.6mm;bottom:8mm;font-size:2mm;font-weight:500;line-height:1;color:#cfc6b4}}
.note{{position:absolute;left:{BLEED + 5}mm;top:{BLEED + 6}mm;width:44mm;font:600 3.2mm/1.4 MR;color:#000}}
.face{{width:320px;height:320px;background:{INK}}}
.face svg{{display:block;width:100%;height:100%}}
"""


def art(inside):
    return f'<svg class="art" viewBox="{-BLEED} {-BLEED} {W + 2 * BLEED} {H + 2 * BLEED}" aria-hidden="true">{inside}</svg>'


def qr():
    # Dark squares on a light field, with a fair amount of the code repeated, so scratches do not stop it.
    return segno.make(CARD_URL, error="q", boost_error=False).svg_inline(scale=1, border=0, dark=INK, light=None, omitsize=True)


def page(kind):
    """kind is print (the scissors are a hole in the ink), picture (drawn in steel) or texture (see tools that make previews)."""
    if kind == "picture":
        ground = art(f'{SHINE}<path fill="{INK}" d="{d(SHEET)}"/><path fill="url(#s1)" d="{d(UNDER)}"/><path fill="url(#s2)" d="{d(OVER)}"/>')
    else:
        ground = art(f'<path fill="{INK}" fill-rule="evenodd" d="{d(SHEET.difference(STEEL))}"/>')
    lines = "<br>".join
    front = (f'<div class="sheet">{ground}<div class="card front"><p class="name">Trendy<br><em>Family Salon</em></p>'
             f'<p class="what">{WHAT}</p><p class="who">{OWNER}<br>{PHONE}</p></div></div>')
    back = (f'<div class="sheet">{art(f"""<path fill="{INK}" d="{d(SHEET)}"/>""")}<div class="card back"><div class="qr">{qr()}</div>'
            f'<p class="scan">{lines(SCAN)}</p><p class="where">{WHERE}</p><p class="by">{BY}</p></div></div>')
    bare = (f'<div class="sheet">{art(f"""<path fill="#e6007e" d="{d(STEEL)}"/>""")}'
            '<p class="note">Front side. No ink on the pink shape, the bare steel shows there.</p></div>') if kind == "print" else ""
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{NAME}</title><style>{STYLE}</style><body>{front}{back}{bare}</body></html>'


def face():
    """The scissors on black, for the contact picture."""
    x0, y0, x1, y1 = STEEL.bounds
    side = max(x1 - x0, y1 - y0) * 1.28
    vb = f"{(x0 + x1 - side) / 2:.2f} {(y0 + y1 - side) / 2:.2f} {side:.2f} {side:.2f}"
    return (f'<!doctype html><meta charset="utf-8"><style>*{{margin:0}}{STYLE}</style><div class="face"><svg viewBox="{vb}">'
            f'<path fill="{GOLD}" d="{d(STEEL)}"/></svg></div>')


def letters(words, font, x, baseline, size, tight, **axes):
    """A line of text as one SVG path, so the page needs no typeface for it. Sizes in card millimetres."""
    face_ = hb.Face(hb.Blob.from_file_path(font))
    f = hb.Font(face_)
    f.set_variations(axes)
    line = hb.Buffer()
    line.add_str(words)
    line.guess_segment_properties()
    hb.shape(f, line, {"kern": True, "liga": True})
    k, out, at = size / face_.upem, [], x
    for glyph, place in zip(line.glyph_infos, line.glyph_positions):
        px = lambda q, at=at, dx=place.x_offset: f"{at + (q[0] + dx) * k:.2f} {baseline - q[1] * k:.2f}"

        class Pen:
            moveTo = lambda _, a: out.append("M" + px(a))
            lineTo = lambda _, a: out.append("L" + px(a))
            qCurveTo = lambda _, *a: out.append("Q" + " ".join(map(px, a)))
            curveTo = lambda _, *a: out.append("C" + " ".join(map(px, a)))
            closePath = endPath = lambda _: out.append("Z")
        f.draw_glyph_with_pen(glyph.codepoint, Pen())
        at += place.x_advance * k + size * tight
    return "".join(out)


def front_svg():
    """The card front without its small text. build.py places it on the page the QR opens."""
    fonts = os.path.join(build.SITE, "assets", "fonts")
    trendy = letters("Trendy", ttf(os.path.join(fonts, "bodoni-moda.woff2")), 4.75, 12.58, 10, -.015, wght=600, opsz=11)
    family = letters("Family Salon", ttf(os.path.join(fonts, "bodoni-moda-italic.woff2")), 4.75, 22.38, 10, -.015, opsz=11)
    fine = lambda shape: d(shape.simplify(.006)).replace("000L", "0L")
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Trendy Family Salon">{SHINE}<path fill="{IVORY}" d="{trendy}"/><path fill="{GOLD}" d="{family}"/>'
            f'<path fill="url(#s1)" d="{fine(UNDER)}"/><path fill="url(#s2)" d="{fine(OVER)}"/></svg>\n')


def ttf(woff2):
    """HarfBuzz reads plain fonts, so the web font is unpacked into a temporary file first."""
    from fontTools.ttLib import TTFont
    plain = os.path.join(tempfile.gettempdir(), os.path.basename(woff2).replace(".woff2", ".ttf"))
    font = TTFont(woff2)
    font.flavor = None
    font.save(plain)
    return plain


def read_back(path):
    try:
        import cv2
    except ImportError:
        print("opencv is not installed, so the QR code was not read back. Scan it with a phone.")
        return
    said, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(path))
    if said != CARD_URL:
        raise SystemExit(f"The QR code on the card reads {said!r}, it should read {CARD_URL!r}")
    print("QR code reads", said)


def main():
    os.makedirs(OUT, exist_ok=True)
    work = os.path.join(build.SITE, ".card.html")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        tab = browser.new_page(viewport={"width": 1000, "height": 700}, device_scale_factor=600 / 96)

        def load(html):
            with open(work, "w", encoding="utf-8") as f:
                f.write(html)
            tab.goto("file://" + work, wait_until="networkidle")
            tab.evaluate("document.fonts.ready")
            tab.wait_for_timeout(250)
        try:
            load(page("picture"))
            for side in ("front", "back"):
                tab.screenshot(path=os.path.join(OUT, f"{NAME}-{side}.png"), clip=tab.locator("." + side).bounding_box(), full_page=True)
            tab.pdf(path=os.path.join(OUT, "trendy-paper-card.pdf"), prefer_css_page_size=True, print_background=True)
            load(page("print"))
            tab.pdf(path=os.path.join(OUT, NAME + ".pdf"), prefer_css_page_size=True, print_background=True)
            load(face())
            shot = tab.locator(".face").screenshot()
        finally:
            browser.close()
            os.path.exists(work) and os.remove(work)
    small = Image.open(io.BytesIO(shot)).convert("RGB").resize((240, 240), Image.LANCZOS)
    small.save(os.path.join(build.SITE, "assets", "img", "contact.jpg"), "JPEG", quality=84, optimize=True)
    with open(os.path.join(ROOT, "src", "card-front.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(front_svg())
    read_back(os.path.join(OUT, NAME + "-back.png"))
    for name in sorted(os.listdir(OUT)):
        print(f"{os.path.getsize(os.path.join(OUT, name)):9,d} bytes  print/{name}")


if __name__ == "__main__":
    main()

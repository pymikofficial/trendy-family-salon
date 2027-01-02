"""Writes the official logo of the salon in every form the site and the printer need.

Munawar sent the logo on 2 January 2027 as a small picture. tools/logo redraws it as clean shapes, so it stays
sharp at any size. There are two versions, light for white grounds and dark for black ones. No other logo is used.

    python3 tools/make_logo.py

It writes:
  brand/                              the files to hand to a printer or a sign maker, SVG and PNG
  site/assets/logo/                   the logo on the site (header, footer, scan page, 404 page)
  site/assets/favicon.svg, favicon.ico, icon-192.png, icon-512.png, icon-maskable-512.png, apple-touch-icon.png
  site/assets/img/contact.jpg         the small picture a phone keeps with the saved contact

Needs Google Chrome, playwright, Pillow, shapely, scipy, fontTools with brotli. Run tools/build_share_cards.py,
tools/make_card.py and build.py afterwards, because they use the logo too.
"""
import io, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
from PIL import Image
from playwright.sync_api import sync_playwright
from logo.draw import svg

SITE, BRAND = os.path.join(ROOT, "site"), os.path.join(ROOT, "brand")
SQUARE = (194, 24, 1400, 1400)                     # the drawing with even air around it
TIGHT = (254, 84, 1280, 1280)                      # closer, for tiny icons


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text + "\n")


def main():
    for tone in ("light", "dark"):
        write(f"{BRAND}/trendy-family-salon-logo-{tone}.svg", svg(tone))
        write(f"{BRAND}/trendy-family-salon-mark-{tone}.svg", svg(tone, "mark"))
    write(f"{SITE}/assets/logo/logo-dark.svg", svg("dark", fine=False))
    write(f"{SITE}/assets/logo/mark-dark.svg", svg("dark", "mark", fine=False))
    write(f"{SITE}/assets/logo/name-dark.svg", svg("dark", "name", fine=False))
    write(f"{SITE}/assets/favicon.svg", svg("dark", "icon", ground=True, fine=False, box=TIGHT, round_=300))

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--no-sandbox"])

        def picture(drawing, w, h, clear=False, pad=0, ground="transparent"):
            tab = browser.new_page(viewport={"width": w, "height": h})
            tab.set_content(f'<body style="margin:0;background:{ground}"><div style="padding:{pad}px">{drawing.replace("<svg ", f"""<svg style="display:block" width="{w - 2 * pad}" """, 1)}</div>')
            shot = Image.open(io.BytesIO(tab.screenshot(omit_background=clear)))
            tab.close()
            return shot

        for tone, ground in (("light", "#ffffff"), ("dark", "#0f0e0c")):
            high = round(1600 * 1690 / 1694) + 400
            picture(svg(tone), 2000, high, pad=200, ground=ground).convert("RGB").save(f"{BRAND}/trendy-family-salon-logo-{tone}.png", optimize=True)
            picture(svg(tone), 2000, round(1880 * 1690 / 1694) + 120, True, 60).save(f"{BRAND}/trendy-family-salon-logo-{tone}-no-background.png", optimize=True)
        # Google shows a logo on white, so it gets the light one
        picture(svg("light"), 800, round(680 * 1690 / 1694) + 120, pad=60, ground="#ffffff").convert("RGB").save(f"{SITE}/assets/logo/logo-light.png", optimize=True)
        app = picture(svg("dark", ground=True, kind="mark", box=SQUARE), 1024, 1024).convert("RGB")
        for name, size in (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180)):
            app.resize((size, size), Image.LANCZOS).save(f"{SITE}/{name}", optimize=True)
        picture(svg("dark", ground=True, kind="mark", box=(-46, -216, 1880, 1880)), 1024, 1024).convert("RGB").resize((512, 512), Image.LANCZOS).save(f"{SITE}/icon-maskable-512.png", optimize=True)
        app.resize((240, 240), Image.LANCZOS).save(f"{SITE}/assets/img/contact.jpg", "JPEG", quality=86, optimize=True)
        tiny = picture(svg("dark", "icon", ground=True, box=TIGHT, round_=300), 1024, 1024, True)
        tiny.resize((48, 48), Image.LANCZOS).save(f"{SITE}/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
        browser.close()
    for base, _, names in [*os.walk(BRAND), *os.walk(f"{SITE}/assets/logo")]:
        for n in sorted(names):
            print(f"{os.path.getsize(os.path.join(base, n)):9,d} bytes  {os.path.relpath(os.path.join(base, n), ROOT)}")


if __name__ == "__main__":
    main()

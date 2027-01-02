"""Draws the visiting card of the salon, for Munawar's own pocket (PVC, the plastic of an ATM card) and for everyone
he meets (thick paper, 300 GSM or more). Run it on a computer, not on Netlify.

    python3 tools/make_card.py

It writes:
  print/trendy-card-front.png   the two sides at 86 x 54 mm, 4064 x 2552 pixels, for a shop that prints from pictures
  print/trendy-card-back.png
  print/trendy-card.pdf         both sides with 3 mm of extra colour on every side, for a printer who cuts

The front is the official logo in its dark version with Munawar's name and number. The back is white, so the QR code
is as clear as it can be and little ink is needed. The QR opens <site>/card. That address is on every card already
made, so never remove the card page from build.py and never rename the Netlify project. The netlify.app address
keeps working after a .com is added.

Needs Google Chrome, playwright, Pillow, segno, and what tools/make_logo.py needs. opencv-python-headless reads the
code back as a check.
"""
import io, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
sys.dont_write_bytecode = True
import build
import segno
from PIL import Image
from playwright.sync_api import sync_playwright
from logo.draw import svg

OUT, NAME = os.path.join(ROOT, "print"), "trendy-card"
CARD_URL = build.ORIGIN + "/card"
W, H, BLEED = 86, 54, 3                                  # millimetres
INK, IVORY, BROWN = "#0f0e0c", "#f6f0e3", "#7d5722"
OWNER, PHONE = "Munawar", build.show(build.FACTS["whatsapp"])
SCAN = ("Scan for", "prices, photos", "and booking")
WHERE = "Prince Anwar Shah Road, opposite Lake Gardens flyover, near South City Mall. Open every day."
BY = "Designed by cosmik.work"                           # small, on the back of every client's card

STYLE = f"""
@font-face{{font-family:MO;font-weight:500;src:url(../tools/logo/fonts/montserrat-latin-500-normal.woff2)}}
@font-face{{font-family:MO;font-weight:600;src:url(../tools/logo/fonts/montserrat-latin-600-normal.woff2)}}
@font-face{{font-family:PL;font-weight:500;src:url(../tools/logo/fonts/playfair-display-latin-500-normal.woff2)}}
@page{{size:{W + 2 * BLEED}mm {H + 2 * BLEED}mm;margin:0}}
*{{box-sizing:border-box;margin:0}}
.sheet{{position:relative;width:{W + 2 * BLEED}mm;height:{H + 2 * BLEED}mm;overflow:hidden;break-after:page;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.sheet:last-child{{break-after:auto}}
.night{{background:{INK}}}
.card{{position:absolute;left:{BLEED}mm;top:{BLEED}mm;width:{W}mm;height:{H}mm;font-family:MO}}
.card>*{{position:absolute}}
.card p{{white-space:nowrap}}
.front{{color:{IVORY}}}
.logo{{left:4.6mm;top:4.5mm;width:43.9mm}}
.logo svg,.qr svg{{display:block;width:100%;height:auto}}
.line{{left:52.9mm;top:13mm;width:.26mm;height:28mm;background:linear-gradient({INK},#c8993f 22%,#c8993f 78%,{INK})}}
.name{{left:56.3mm;top:19.6mm;font:500 6.1mm/1 PL;color:#f1d48a;letter-spacing:.01em}}
.tel{{left:56.5mm;top:29.4mm;font-size:2.72mm;font-weight:600;line-height:1;letter-spacing:.01em}}
.back{{color:#1b1712}}
.qr{{left:5mm;top:7.5mm;width:39mm;height:39mm}}
.scan{{left:48.6mm;top:6.6mm;font:500 5.2mm/1.15 PL;color:{BROWN}}}
.card .where{{left:48.7mm;right:4.4mm;top:27.2mm;font-size:2.36mm;font-weight:600;line-height:1.46;white-space:normal}}
.by{{left:48.7mm;bottom:7.7mm;font-size:1.92mm;font-weight:500;line-height:1;color:#7a7062}}
"""


def page():
    # A strong code, 30 parts in 100 can be scratched and it still opens.
    code = segno.make(CARD_URL, error="h", boost_error=False).svg_inline(scale=1, border=0, dark="#1b1712", light=None, omitsize=True)
    front = (f'<div class="sheet night"><div class="card front"><div class="logo">{svg("dark", "print")}</div><i class="line"></i>'
             f'<p class="name">{OWNER}</p><p class="tel">{PHONE}</p></div></div>')
    back = (f'<div class="sheet"><div class="card back"><div class="qr">{code}</div><p class="scan">{"<br>".join(SCAN)}</p>'
            f'<p class="where">{WHERE}</p><p class="by">{BY}</p></div></div>')
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{NAME}</title><style>{STYLE}</style><body>{front}{back}</body></html>'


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
    work = os.path.join(OUT, ".card.html")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        tab = browser.new_page(viewport={"width": 1000, "height": 700}, device_scale_factor=1200 / 96)
        try:
            with open(work, "w", encoding="utf-8") as f:
                f.write(page())
            tab.goto("file://" + work, wait_until="networkidle")
            tab.evaluate("document.fonts.ready")
            tab.wait_for_timeout(300)
            for side in ("front", "back"):
                shot = tab.screenshot(clip=tab.locator("." + side).bounding_box(), full_page=True)
                Image.open(io.BytesIO(shot)).convert("RGB").resize((4064, 2552), Image.LANCZOS).save(
                    os.path.join(OUT, f"{NAME}-{side}.png"), dpi=(1200, 1200), optimize=True)
            tab.pdf(path=os.path.join(OUT, NAME + ".pdf"), prefer_css_page_size=True, print_background=True)
        finally:
            browser.close()
            os.path.exists(work) and os.remove(work)
    read_back(os.path.join(OUT, NAME + "-back.png"))
    for name in sorted(os.listdir(OUT)):
        print(f"{os.path.getsize(os.path.join(OUT, name)):9,d} bytes  print/{name}")


if __name__ == "__main__":
    main()

"""Draws the plastic (PVC) version of Munawar's card, the kind an ATM card is made of. The layout is the one in
make_card.py. Two things differ. The scissors are printed in silver, because plastic has no bare steel to show, and
the QR code repeats more of itself, because plastic gets scratched in a pocket. Run it on a computer, not on Netlify.

    python3 tools/make_pvc_card.py

It writes:
  print/trendy-pvc-card-front.png   the two sides at 86 x 54 mm, 4064 x 2552 pixels, for a shop that prints one
  print/trendy-pvc-card-back.png    card at a time from pictures
  print/trendy-pvc-card.pdf         both sides with 3 mm of extra colour on every side, for a printer who cuts
"""
import io, os
import make_card as card
import segno
from PIL import Image
from playwright.sync_api import sync_playwright

NAME = "trendy-pvc-card"
card.qr = lambda: segno.make(card.CARD_URL, error="h", boost_error=False).svg_inline(scale=1, border=0, dark=card.INK, light=None, omitsize=True)


def main():
    os.makedirs(card.OUT, exist_ok=True)
    work = os.path.join(card.build.SITE, ".pvc.html")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        tab = browser.new_page(viewport={"width": 1000, "height": 700}, device_scale_factor=1200 / 96)
        try:
            with open(work, "w", encoding="utf-8") as f:
                f.write(card.page("picture"))
            tab.goto("file://" + work, wait_until="networkidle")
            tab.evaluate("document.fonts.ready")
            tab.wait_for_timeout(250)
            for side in ("front", "back"):
                shot = tab.screenshot(clip=tab.locator("." + side).bounding_box(), full_page=True)
                Image.open(io.BytesIO(shot)).convert("RGB").resize((4064, 2552), Image.LANCZOS).save(
                    os.path.join(card.OUT, f"{NAME}-{side}.png"), dpi=(1200, 1200), optimize=True)
            tab.pdf(path=os.path.join(card.OUT, NAME + ".pdf"), prefer_css_page_size=True, print_background=True)
        finally:
            browser.close()
            os.path.exists(work) and os.remove(work)
    card.read_back(os.path.join(card.OUT, NAME + "-back.png"))


if __name__ == "__main__":
    main()

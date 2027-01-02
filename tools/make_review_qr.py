"""Draws the "Review us on Google" code of the salon, for Munawar's phone and for the counter or the mirror. Run it on a
computer, not on Netlify.

    python3 tools/make_review_qr.py

It writes:
  print/trendy-review-phone.png     1080 x 1920 pixels, Munawar keeps it in his gallery and shows it to a customer
  print/trendy-review-counter.pdf   A5, white, for any printer
  print/trendy-review-counter.png   the same A5 as a picture, 300 dots an inch
  site/assets/review-qr.svg         the code alone, for the /send page on Munawar's phone

One code, one job. A customer scans it and the star box of the salon's own page on Google opens, nothing in between.
The code opens <site>/review, and netlify.toml sends that to Google. So a printed code can be pointed somewhere else
later without printing it again. Never remove that line from netlify.toml.

Google's rules for reviews: ask every customer, not only the happy ones, and never give a discount or a gift for one.
The owner and the workers do not review their own salon.

Needs Google Chrome, playwright, Pillow, segno, and what tools/make_logo.py needs. opencv-python-headless reads the
codes back as a check.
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

OUT, NAME = os.path.join(ROOT, "print"), "trendy-review"
REVIEW_URL = build.ORIGIN + "/review"
SITE = build.ORIGIN.split("//", 1)[1]
TITLE = ("Review us on Google", "Google-এ রিভিউ দিন", "Google पर रिव्यू दें")
STEPS = (("Scan with camera", "স্ক্যান করুন", "स्कैन करें"),
         ("Tap the stars", "স্টার দিন", "स्टार दें"),
         ("Tap Post", "পোস্ট করুন", "पोस्ट करें"))
BY = "Designed by cosmik.work"
STAR = '<svg viewBox="0 0 24 24"><path d="M12 1.6l3.2 6.6 7.200 1-5.200 5.100 1.200 7.200L12 18.100 5.600 21.500l1.200-7.200L1.600 9.200l7.200-1z"/></svg>'

STYLE = """
@font-face{font-family:MO;font-weight:500;src:url(../tools/logo/fonts/montserrat-latin-500-normal.woff2)}
@font-face{font-family:MO;font-weight:600;src:url(../tools/logo/fonts/montserrat-latin-600-normal.woff2)}
@font-face{font-family:MO;font-weight:700;src:url(../tools/logo/fonts/montserrat-latin-700-normal.woff2)}
@font-face{font-family:PL;font-weight:500;src:url(../tools/logo/fonts/playfair-display-latin-500-normal.woff2)}
@font-face{font-family:BN;src:url(../site/assets/fonts/tiro-bangla.woff2);unicode-range:U+0964-0965,U+0980-09FF,U+200C-200D}
@font-face{font-family:HI;src:url(../site/assets/fonts/tiro-hindi.woff2);unicode-range:U+0900-097F,U+200C-200D}
@page{size:148mm 210mm;margin:0}
*{box-sizing:border-box;margin:0}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
/* --u is one hundredth of the width, so the phone picture and the paper share one drawing */
.sheet{position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center;text-align:center;font-family:MO,BN,HI}
.sheet svg{display:block;width:100%;height:auto}
.logo{width:calc(var(--logo)*var(--u))}
.stars{display:flex;gap:calc(1.5*var(--u));margin-top:calc(var(--gap)*var(--u))}
.stars svg{width:calc(var(--star)*var(--u));height:calc(var(--star)*var(--u));fill:var(--gold)}
h1{font:500 calc(var(--h1)*var(--u))/1.12 PL;color:var(--title);margin-top:calc(1.6*var(--u));white-space:nowrap}
.also{font-size:calc(var(--also)*var(--u));line-height:1.4;margin-top:calc(1*var(--u));color:var(--text);white-space:nowrap}
.also i{font-style:normal;color:var(--gold);margin:0 calc(1.4*var(--u))}
.code{background:#fff;padding:calc(var(--quiet)*var(--u));margin-top:calc(var(--gap)*var(--u));width:calc(var(--code)*var(--u));border-radius:calc(3*var(--u))}
.steps{display:grid;grid-template-columns:repeat(3,1fr);width:calc(96*var(--u));margin-top:calc(var(--gap)*var(--u))}
.steps div{color:var(--text);font-size:calc(var(--also)*var(--u));line-height:1.42}
.steps b{display:block;width:calc(var(--dot)*var(--u));height:calc(var(--dot)*var(--u));margin:0 auto calc(1.2*var(--u));border-radius:50%;background:var(--gold);color:var(--on);font:700 calc(.56*var(--dot)*var(--u))/calc(var(--dot)*var(--u)) MO}
.steps strong{display:block;font-weight:600;font-size:calc(var(--step)*var(--u));line-height:1.3;white-space:nowrap;color:var(--strong)}
.site{margin-top:auto;font-weight:500;font-size:calc(var(--small)*var(--u));line-height:1.5;color:var(--muted)}
.site strong{display:block;font-weight:600;font-size:calc(1.16*var(--small)*var(--u));color:var(--title)}
.by{font-weight:500;font-size:calc(.72*var(--small)*var(--u));color:var(--muted);margin-top:calc(1*var(--u))}
.phone{--u:10.8px;width:1080px;height:1920px;padding:42px 0 34px;background:radial-gradient(900px 700px at 50% 12%,#2a2317 0,#15120d 58%,#0f0e0c 100%);
--gold:#e2b43c;--on:#0f0e0c;--title:#f1d27a;--text:#e9e1d0;--strong:#fff;--muted:#b9ae98;
--logo:33.500;--gap:2.700;--star:5.200;--h1:9.300;--also:3.400;--quiet:6.667;--code:68.333;--dot:5.900;--step:3.300;--small:2.800}
.paper{--u:1.48mm;width:148mm;height:210mm;padding:8mm 0 7mm;background:#fff;
--gold:#b8862b;--on:#fff;--title:#7d5722;--text:#3a332a;--strong:#1b1712;--muted:#6d6455;
--logo:26;--gap:2.200;--star:4;--h1:8;--also:2.900;--quiet:0;--code:44.600;--dot:4.900;--step:3;--small:2.550}
.paper .code{border-radius:0;margin-top:calc(3.600*var(--u))}
.paper .steps{margin-top:calc(3.600*var(--u))}
"""


def sheet(kind):
    # Big dots matter more than repair data here: 33 dots across are read from further away than 41.
    code = segno.make(REVIEW_URL, error="m", boost_error=False).svg_inline(scale=1, border=0, dark="#14110d", light=None, omitsize=True)
    steps = "".join(f'<div><b>{n}</b><strong>{en}</strong><span lang="bn">{bn}</span><br><span lang="hi">{hi}</span></div>'
                    for n, (en, bn, hi) in enumerate(STEPS, 1))
    return (f'<div class="sheet {kind}"><div class="logo">{svg("dark" if kind == "phone" else "light", "print")}</div>'
            f'<div class="stars">{STAR * 5}</div><h1>{TITLE[0]}</h1>'
            f'<p class="also"><span lang="bn">{TITLE[1]}</span><i>|</i><span lang="hi">{TITLE[2]}</span></p>'
            f'<div class="code">{code}</div><div class="steps">{steps}</div>'
            f'<p class="site">Photos, prices and booking<strong>{SITE}</strong></p><p class="by">{BY}</p></div>')


def read_back(path):
    try:
        import cv2
    except ImportError:
        print("opencv is not installed, so the QR code was not read back. Scan it with a phone.")
        return
    said, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(path))
    if said != REVIEW_URL:
        raise SystemExit(f"The QR code in {os.path.basename(path)} reads {said!r}, it should read {REVIEW_URL!r}")
    print("QR code in", os.path.basename(path), "reads", said)


def main():
    os.makedirs(OUT, exist_ok=True)
    segno.make(REVIEW_URL, error="m", boost_error=False).save(os.path.join(ROOT, "site", "assets", "review-qr.svg"), border=4, dark="#14110d", light="#fff",
                                                              omitsize=True, xmldecl=False, nl=True)
    work = os.path.join(OUT, ".review.html")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        try:
            for kind, name, scale in (("phone", "phone", 2), ("paper", "counter", 300 * 2 / 96)):
                with open(work, "w", encoding="utf-8") as f:
                    f.write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{NAME}</title><style>{STYLE}</style><body>{sheet(kind)}</body></html>')
                tab = browser.new_page(viewport={"width": 1100, "height": 1940}, device_scale_factor=scale)
                tab.goto("file://" + work, wait_until="networkidle")
                tab.evaluate("document.fonts.ready")
                tab.wait_for_timeout(300)
                over = tab.evaluate("""() => { const s = document.querySelector('.sheet'), b = s.getBoundingClientRect();
                    return [...s.querySelectorAll('h1,p,strong,.steps,.code,.by')].filter(e => { const r = e.getBoundingClientRect();
                    return r.left < b.left || r.right > b.right || r.bottom > b.bottom }).map(e => e.textContent) }""")
                if over:
                    raise SystemExit(f"These words leave the {kind} picture: {over}")
                shot = tab.screenshot(clip=tab.locator(".sheet").bounding_box(), full_page=True)
                size, dots = ((1080, 1920), 144) if kind == "phone" else ((1748, 2480), 300)
                target = os.path.join(OUT, f"{NAME}-{name}.png")
                Image.open(io.BytesIO(shot)).convert("RGB").resize(size, Image.LANCZOS).save(target, dpi=(dots, dots), optimize=True)
                if kind == "paper":
                    tab.pdf(path=os.path.join(OUT, f"{NAME}-{name}.pdf"), prefer_css_page_size=True, print_background=True)
                tab.close()
                read_back(target)
        finally:
            browser.close()
            os.path.exists(work) and os.remove(work)
    for name in sorted(n for n in os.listdir(OUT) if n.startswith(NAME)):
        print(f"{os.path.getsize(os.path.join(OUT, name)):9,d} bytes  print/{name}")


if __name__ == "__main__":
    main()

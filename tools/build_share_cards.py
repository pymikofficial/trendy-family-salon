"""Makes the pictures people see when a link to the site is shared on WhatsApp or Facebook.

One picture per language, from src/share-card.html and the words in content/site.json.
Run it after the lowest haircut price, the opening hours or the tagline change:

    python3 tools/build_share_cards.py            all three
    python3 tools/build_share_cards.py bn hi      only these

Needs Google Chrome, playwright and Pillow, plus the free Noto Sans Bengali and
Noto Sans Devanagari fonts on the computer that runs it.
WhatsApp remembers a picture by its address for a while, so a changed card can take time to show.
"""
import asyncio, io, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
import build
from PIL import Image
from playwright.async_api import async_playwright


def card_html(lang):
    w = build.words_for(lang)
    slots = {
        "LANG_TAG": build.LANGS[lang]["tag"], "SITE": "file://" + os.path.abspath(build.SITE),
        "TAG": re.sub(r"</?em>", "", w["hero_h1"]), "WHERE": w["card_where"], "FACTS": w["card_facts"],
    }
    return re.sub(r"\{\{(\w+)\}\}", lambda m: slots[m.group(1)], build.read("src", "share-card.html"))


async def main(langs):
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        for lang in langs:
            work = os.path.join(build.SITE, "..", f".share-card-{lang}.html")
            with open(work, "w", encoding="utf-8") as f:
                f.write(card_html(lang))
            page = await browser.new_page(viewport={"width": 1200, "height": 630})
            await page.goto("file://" + os.path.abspath(work))
            await page.evaluate("document.fonts.ready")
            await page.wait_for_timeout(300)
            shot = await page.screenshot()
            await page.close()
            os.remove(work)
            out = os.path.join(build.SITE, "assets", "img", build.LANGS[lang]["card"])
            Image.open(io.BytesIO(shot)).convert("RGB").save(out, quality=84, optimize=True, progressive=True)
            print(f"{os.path.getsize(out):7,d} bytes  {build.LANGS[lang]['card']}")
        await browser.close()


asyncio.run(main(sys.argv[1:] or list(build.LANGS)))

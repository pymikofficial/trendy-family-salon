#!/usr/bin/env python3
"""Builds the website in English, Bengali and Hindi.

    python3 build.py            writes the pages into site/
    python3 build.py --check    only says whether site/ is up to date

content/site.json          every word, price and contact, in the three languages
src/page.html              the layout, shared by all three pages
src/bengali-hindi.css      extra styles for the Bengali and Hindi pages
src/card.html              the page that opens when someone scans the visiting card
src/send.html              the page Munawar uses himself, to ask a customer for a review and send the website

In the layouts in src/, [[name]] is a line from content/site.json, [[=name]] is the same line made safe
for use inside an attribute, and {{NAME}} is something worked out below.
Only the Python standard library is needed.
"""
import base64, html, json, os, re, sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site")

LANGS = {
    "en": {"label": "English", "path": "/",    "tag": "en-IN", "og": "en_IN", "card": "share-logo.jpg",    "tiro": None},
    "bn": {"label": "বাংলা",   "path": "/bn/", "tag": "bn-IN", "og": "bn_IN", "card": "share-logo-bn.jpg", "tiro": "tiro-bangla"},
    "hi": {"label": "हिन्दी",    "path": "/hi/", "tag": "hi-IN", "og": "hi_IN", "card": "share-logo-hi.jpg", "tiro": "tiro-hindi"},
}


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


DATA = json.loads(read("content", "site.json"))
FACTS, PRICES = DATA["facts"], DATA["prices"]
ORIGIN = FACTS["origin"]
SALON_ID = ORIGIN + "/#salon"

attr = lambda s: html.escape(s, quote=True)
text = lambda s: html.escape(s, quote=False)
show = lambda n: "+91 " + n[-10:-5] + " " + n[-5:]          # +91 93306 71177
money = lambda n: f"₹{n:,}"

# The salon on Google Maps. The place ID makes phones show the salon's name and not only a point on the map.
GOOGLE_PAGE = "https://www.google.com/maps?cid=" + FACTS["google_cid"]
DIRECTIONS = ("https://www.google.com/maps/dir/?api=1&destination=" + quote(f"Trendy Family Salon, {FACTS['street_address']}, Kolkata {FACTS['pin']}", safe="")
              + f"&destination_place_id={FACTS['google_place']}")

# The salon's own pages elsewhere. Leave one empty in content/site.json and it does not show.
SOCIAL = [(name, FACTS[key]) for name, key in (("Facebook", "facebook"), ("Instagram", "instagram")) if FACTS.get(key)]


def fill(line, **values):
    """Puts values into the {curly} slots of a line and leaves every other slot alone."""
    return re.sub(r"\{(\w+)\}", lambda m: str(values.get(m.group(1), m.group(0))), line)


def tidy(line):
    """Keeps pieces that belong together on one line, for example Munawar-এর, কলকাতা ৭০০০৩৩ and 30 second."""
    line = re.sub(r"([A-Za-z]+-[\u0980-\u09ff]+)", r'<span class="nb">\1</span>', line)
    line = re.sub(r"(Kolkata|কলকাতা|कोलकाता) (?=[\d০-৯]{6})", "\\1&nbsp;", line)
    return re.sub(r"([\d০-৯]) (?=km|second|কিমি|সেকেন্ড|किमी|सेकंड)", "\\1&nbsp;", line)


def find_price(panel, english_name):
    return next(i["price"] for g in PRICES[panel] for i in g["items"] if i["en"] == english_name)


def words_for(lang):
    raw = {key: line[lang] for key, line in DATA["words"].items()}
    shared = {
        "open": raw["open_time"], "close": raw["close_time"],
        "gents_cut": find_price("gents", "Haircut"), "ladies_cut": find_price("ladies", "Ladies haircut"),
    }
    return {key: fill(line, **shared) for key, line in raw.items()}


def whatsapp(message):
    return f"https://wa.me/{FACTS['whatsapp']}?text=" + quote(message, safe="")


def photo(stem, widths, sizes, alt, width, height, lazy=True, extra=""):
    srcset = ", ".join(f"/assets/img/{stem}-{w}.avif {w}w" for w in widths)
    loading = (' loading="lazy"' if lazy else "") + ' decoding="async"' + extra
    return (f'<picture><source type="image/avif" srcset="{srcset}" sizes="{sizes}">'
            f'<img src="/assets/img/{stem}.jpg" width="{width}" height="{height}" alt="{attr(alt)}"{loading}></picture>')


GALLERY = [  # name, light copies, size on screen, full size
    ("guest-3", [480, 900], "(min-width:760px) 700px, 89vw", 972, 1296),
    ("guest-5", [400, 718], "(min-width:760px) 361px, 46vw", 718, 949),
    ("guest-1", [400, 800], "(min-width:760px) 361px, 46vw", 972, 1296),
    ("guest-2", [400, 540], "(min-width:760px) 361px, 46vw", 540, 960),
    ("guest-4", [560, 1000], "(min-width:760px) 602px, 77vw", 1000, 750),
]


def gallery(w):
    out = []
    for stem, widths, sizes, width, height in GALLERY:
        alt = w["alt_" + stem]
        out.append(f'        <li><a class="shot" href="/assets/img/{stem}.jpg" aria-label="{attr(fill(w["view_photo"], alt=alt))}">'
                   f'{photo(stem, widths, sizes, alt, width, height)}</a></li>')
    return "\n".join(out)


LOOK = [  # the photos under the film in Step inside, None is the one day film
    ("at-work", [560, 1100], "(min-width:900px) 580px, 92vw", 1400, 1050),
    ("inside-chair", [360, 720], "(min-width:900px) 281px, 46vw", 900, 1350),
    ("inside-wall", [360, 720], "(min-width:900px) 281px, 46vw", 900, 1350),
    None,
    ("inside-mirror", [360, 720], "(min-width:900px) 281px, 46vw", 900, 1350),
    ("team", [560, 1100], "(min-width:900px) 580px, 92vw", 1400, 1050),
]


def look(lang, w):
    out = []
    for item in LOOK:
        if item is None:
            film = "one-day-" + ("hi" if lang == "hi" else "bn")      # the small lines in the film are Bengali or Hindi
            out.append(f'        <li class="vid"><video src="/assets/video/{film}.mp4" poster="/assets/img/{film}.webp" controls playsinline '
                       f'preload="none" width="720" height="1280" aria-label="{attr(w["day_aria"])}"></video></li>')
            continue
        stem, widths, sizes, width, height = item
        alt = w["alt_" + stem]
        out.append(f'        <li{" class=" + chr(34) + "wide" + chr(34) if width > height else ""}><a class="shot" href="/assets/img/{stem}.jpg" '
                   f'aria-label="{attr(fill(w["view_photo"], alt=alt))}">{photo(stem, widths, sizes, alt, width, height)}</a></li>')
    return "\n".join(out)


def call_film(lang):
    """The film "Munawar is calling". This cut starts when the call is picked up, the button on the page was the ringing."""
    return f'/assets/video/call-{"hi" if lang == "hi" else "bn"}.mp4'


def price_panel(lang, w, panel):
    """One price list. Every row is a WhatsApp link with that service already typed out."""
    who_en = DATA["words"][panel]["en"]
    out = [f'      <div class="menu" id="{panel}" role="tabpanel" aria-labelledby="tab-{panel}" data-for="{who_en}">',
           f'        <h3 class="menu-title">{text(w[panel])}</h3>']
    for group in PRICES[panel]:
        out.append(f'        <div class="cat"><h3>{text(group["group"][lang])}</h3><ul>')
        for item in group["items"]:
            message = fill(w["msg_book"], name=item[lang], name_en=item["en"], who=w[panel], who_en=who_en, price=f"{item['price']:,}")
            out.append(f'          <li><a class="line" href="{attr(whatsapp(message))}" target="_blank" rel="noopener">'
                       f'<span>{text(item[lang])}</span><i aria-hidden="true"></i><b>{money(item["price"])}</b></a></li>')
        out.append("        </ul></div>")
    out.append("      </div>")
    return "\n".join(out)


def structured_data(lang, w, url):
    """What Google reads. Name, address and phone are the same on all three pages, and so is the id."""
    every_price = [i["price"] for panel in PRICES.values() for g in panel for i in g["items"]]
    offers = [{"@type": "Offer", "price": str(i["price"]), "priceCurrency": "INR",
               "category": f'{w[panel]}, {g["group"][lang]}',
               "itemOffered": {"@type": "Service", "name": f"{i[lang]} ({w[panel]})"}}
              for panel in PRICES for g in PRICES[panel] for i in g["items"]]
    salon = {
        "@type": "HairSalon", "@id": SALON_ID, "name": "Trendy Family Salon",
        "alternateName": ["ট্রেন্ডি ফ্যামিলি স্যালন", "ट्रेंडी फैमिली सैलून"],
        "description": w["about_business"],
        "url": ORIGIN + "/",
        "image": [f"{ORIGIN}/assets/img/{name}.jpg" for name in ("storefront-night", "at-work", "team", "inside-chair")],
        "logo": ORIGIN + "/assets/logo/logo-light.png",
        "telephone": show(FACTS["call_1"]),
        "contactPoint": [
            {"@type": "ContactPoint", "contactType": "reservations", "telephone": show(FACTS["whatsapp"]),
             "url": "https://wa.me/" + FACTS["whatsapp"], "description": "WhatsApp booking"},
            {"@type": "ContactPoint", "contactType": "customer service", "telephone": show(FACTS["call_2"])}],
        "address": {"@type": "PostalAddress", "streetAddress": FACTS["street_address"], "addressLocality": "Kolkata",
                    "addressRegion": "West Bengal", "postalCode": FACTS["pin"], "addressCountry": "IN"},
        "geo": {"@type": "GeoCoordinates", "latitude": float(FACTS["lat"]), "longitude": float(FACTS["lng"])},
        "hasMap": GOOGLE_PAGE, "sameAs": [GOOGLE_PAGE] + [link for _, link in SOCIAL],
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": FACTS["open"], "closes": FACTS["close"]}],
        "priceRange": f"{money(min(every_price))} to {money(max(every_price))}",
        "currenciesAccepted": "INR", "areaServed": "Kolkata",
        "founder": {"@type": "Person", "name": "Munawar", "jobTitle": DATA["words"]["owner_role"]["en"], "image": ORIGIN + "/assets/img/munawar.jpg"},
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": w["price_eyebrow"], "itemListElement": offers},
    }
    graph = [
        salon,
        {"@type": "WebSite", "@id": ORIGIN + "/#website", "url": ORIGIN + "/", "name": "Trendy Family Salon",
         "inLanguage": [l["tag"] for l in LANGS.values()], "publisher": {"@id": SALON_ID}},
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": w["title"], "inLanguage": LANGS[lang]["tag"],
         "isPartOf": {"@id": ORIGIN + "/#website"}, "about": {"@id": SALON_ID}},
    ]
    packed = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return packed.replace("</", "<\\/")


def page(lang):
    L, w = LANGS[lang], words_for(lang)
    url = ORIGIN + L["path"]
    point = f"{FACTS['lat']}%2C{FACTS['lng']}"
    fonts = ["bodoni-moda", "bodoni-moda-italic", "manrope"] if not L["tiro"] else [L["tiro"], L["tiro"] + "-italic", "manrope", "bodoni-moda"]
    extra_css = ""
    if L["tiro"]:
        faces = "".join(f'@font-face{{font-family:"Tiro";font-style:{style};font-weight:400;font-display:swap;'
                        f'src:url(/assets/fonts/{name}.woff2) format("woff2")}}\n'
                        for style, name in (("normal", L["tiro"]), ("italic", L["tiro"] + "-italic")))
        extra_css = "\n" + faces + read("src", "bengali-hindi.css").strip("\n") + "\n\n"
    strip = "".join(f"<span>{text(s[lang])}</span>" for s in DATA["strip"])
    link = '<a href="https://growth.cosmik.work/" target="_blank" rel="noopener">CosmikWork</a>'

    computed = {
        "LANG_TAG": L["tag"], "URL": url, "PATH": L["path"],
        "HREFLANGS": "\n".join([f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{o["path"]}">' for code, o in LANGS.items()]
                               + [f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}/">']),
        "OG_LOCALES": "\n".join([f'<meta property="og:locale" content="{L["og"]}">']
                                + [f'<meta property="og:locale:alternate" content="{o["og"]}">' for o in LANGS.values() if o is not L]),
        "SHARE_CARD": f'{ORIGIN}/assets/img/{L["card"]}',
        "PRELOADS": "\n".join(f'<link rel="preload" href="/assets/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>' for f in fonts),
        # the slanted English letters are only needed in English, leaving them out keeps the other two pages lighter
        "ENGLISH_ITALIC": "" if L["tiro"] else ('@font-face{font-family:"Bodoni Moda";font-style:italic;font-weight:500;font-display:swap;'
                                                'src:url(/assets/fonts/bodoni-moda-italic.woff2) format("woff2")}\n'),
        "LANG_CSS": extra_css,
        "LANGBAR": "\n".join(f'  <a href="{o["path"]}" lang="{code}" hreflang="{code}"' + (' aria-current="true"' if o is L else "") + f'>{o["label"]}</a>'
                             for code, o in LANGS.items()),
        "LAT": FACTS["lat"], "LNG": FACTS["lng"],
        "WA": attr(whatsapp(w["msg_hello"])), "WA_SHOW": show(FACTS["whatsapp"]),
        "TEL1": FACTS["call_1"], "TEL1_SHOW": show(FACTS["call_1"]),
        "TEL2": FACTS["call_2"], "TEL2_SHOW": show(FACTS["call_2"]),
        "DIR": attr(DIRECTIONS), "REVIEW": attr(FACTS["google_review"]),
        "FOLLOW": ", ".join(f'<a href="{attr(link)}" target="_blank" rel="noopener me">{name}</a>' for name, link in SOCIAL),
        "MAP_EMBED": attr(f"https://www.google.com/maps?q={FACTS['lat']},{FACTS['lng']}&z=17&hl={lang}&output=embed"),
        "SHARE": attr("https://wa.me/?text=" + quote(w["share_text"] + " " + url, safe="")),
        "OPEN": FACTS["open"], "CLOSE": FACTS["close"], "YEAR": FACTS["year"],
        "CREDIT": fill(text(w["credit"]), link=link),
        "STRIP": f"      {strip}\n      {strip}",
        "MENU_GENTS": price_panel(lang, w, "gents"), "MENU_LADIES": price_panel(lang, w, "ladies"),
        "GALLERY": gallery(w), "LOOK": look(lang, w), "CALL_FILM": call_film(lang),
        "PIC_MUNAWAR": photo("munawar", [480, 900], "(min-width:900px) 400px, 92vw", w["alt_munawar"], 1200, 1500),
        "PIC_HERO_A": photo("storefront-night", [480, 800], "(min-width:900px) 304px, 62vw", w["alt_night"], 1000, 1333, lazy=False, extra=' fetchpriority="high"'),
        "PIC_HERO_B": photo("guest-5", [400, 718], "(min-width:900px) 212px, 43vw", w["alt_guest-5"], 718, 949, lazy=False),
        "PIC_DOOR": photo("storefront", [400, 800], "(min-width:900px) 405px, 48vw", w["alt_door"], 900, 1200),
        "JSONLD": structured_data(lang, w, url),
    }
    return lay_out("page.html", w, computed)


def lay_out(layout, w, computed):
    """Fills the [[words]] and the {{PIECES}} of a layout in src/."""
    def slot(m):
        if m.group(1):
            return computed[m.group(1)]
        return attr(w[m.group(3)]) if m.group(2) else tidy(w[m.group(3)])
    return re.sub(r"\{\{(\w+)\}\}|\[\[(=?)([\w-]+)\]\]", slot, read("src", layout))


# ---------- the visiting card ----------
# Its QR code opens /card. A printed card cannot be changed, so /card has to work for as long as the cards are around.
CONTACT = "trendy-family-salon.vcf"
MAKER = "918420270119"                                   # Soumik, CosmikWork


def icon(name):
    """The drawing of an icon that src/page.html already holds."""
    return re.search(rf'<symbol id="i-{name}".*? d="([^"]+)"', read("src", "page.html")).group(1)


def card_page(lang):
    """What a person sees after scanning the card: save the contact, WhatsApp, call, directions, a Google review."""
    L, w = LANGS[lang], words_for(lang)
    return lay_out("card.html", w, {
        "LANG_TAG": L["tag"], "PATH": L["path"], "URL": ORIGIN + L["path"], "CARD_URL": ORIGIN + L["path"] + "card",
        "SHARE_CARD": f'{ORIGIN}/assets/img/{L["card"]}',
        "LANGBAR": "\n".join(f'  <a href="{o["path"]}card" lang="{code}" hreflang="{code}"' + (' aria-current="true"' if o is L else "") + f'>{o["label"]}</a>'
                             for code, o in LANGS.items()),
        "VCF": CONTACT, "CALL_FILM": call_film(lang),
        "WA_CARD": attr(whatsapp(w["msg_scan"])), "WA_SHOW": show(FACTS["whatsapp"]),
        "TEL1": FACTS["call_1"], "TEL1_SHOW": show(FACTS["call_1"]),
        "DIR": attr(DIRECTIONS), "REVIEW": attr(FACTS["google_review"]),
        "ICON_WA": icon("wa"), "ICON_CALL": icon("call"), "ICON_STAR": icon("star"),
        "OPEN": FACTS["open"], "CLOSE": FACTS["close"],
        "PIC_NIGHT": photo("storefront-night", [480], "220px", "", 1000, 1333, lazy=False),
        # whoever scans a card is the best person to want one, so this line is here and nowhere else
        "WA_MAKER": attr(f"https://wa.me/{MAKER}?text=" + quote(w["msg_want"], safe="")),
    })


def contact_file():
    """The contact a phone saves from the card page. One file, in English, the same for every language."""
    esc = lambda s: str(s).replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")
    with open(os.path.join(SITE, "assets", "img", "contact.jpg"), "rb") as f:
        picture = base64.b64encode(f.read()).decode()
    lines = [
        "BEGIN:VCARD", "VERSION:3.0", "N:Trendy Family Salon;Munawar;;;", "FN:Munawar Trendy Family Salon", "ORG:Trendy Family Salon",
        f"TEL;TYPE=CELL,VOICE:+{FACTS['whatsapp']}", f"TEL;TYPE=WORK,VOICE:{FACTS['call_1']}", f"TEL;TYPE=WORK,VOICE:{FACTS['call_2']}",
        f"URL:{ORIGIN}/",
        f"ADR;TYPE=WORK:;;{esc(FACTS['street_address'])};Kolkata;West Bengal;{FACTS['pin']};India",
        f"GEO:{FACTS['lat']};{FACTS['lng']}",
        "NOTE:" + esc(DATA["words"]["scan_what"]["en"] + ". Prices, photos and WhatsApp booking are on the website."),
        "PHOTO;ENCODING=b;TYPE=JPEG:" + picture, "END:VCARD",
    ]
    # a contact file wants lines of at most 75 characters, with a space at the start of each carried over line
    folded = []
    for line in lines:
        folded += [line[:74]] + [" " + line[i:i + 73] for i in range(74, len(line), 73)]
    return "\r\n".join(folded) + "\r\n"


# ---------- Munawar's own page ----------
def thank_you(lang):
    """The WhatsApp message to a customer. The website comes first, because WhatsApp shows the picture of the first link."""
    L, w = LANGS[lang], words_for(lang)
    site = ORIGIN + (L["path"] if L["path"] != "/" else "")
    return f'{w["msg_thanks"]}\n\n{w["msg_thanks_web"]}\n{site}\n\n{w["msg_thanks_star"]}\n{ORIGIN}/review\n\nMunawar'


def send_page(lang):
    """/send, for Munawar's phone. The review code to show, and a button that opens WhatsApp with the message written."""
    L, w, message = LANGS[lang], words_for(lang), thank_you(lang)
    return lay_out("send.html", w, {
        "LANG_TAG": L["tag"], "PATH": L["path"], "SHARE_CARD": f'{ORIGIN}/assets/img/{L["card"]}',
        "LANGBAR": "\n".join(f'  <a href="{o["path"]}send" lang="{code}" hreflang="{code}"' + (' aria-current="true"' if o is L else "") + f'>{o["label"]}</a>'
                             for code, o in LANGS.items()),
        "WA_ANY": attr("https://wa.me/?text=" + quote(message, safe="")), "ICON_WA": icon("wa"),
        "BUBBLE": re.sub(r"https://\S+", lambda m: f'<a href="{m[0]}" target="_blank" rel="noopener">{m[0]}</a>', text(message)).replace("\n", "<br>"),
    })


def send_manifest(lang):
    """So that /send, added to the home screen, opens /send and not the salon page."""
    L, app = LANGS[lang], json.loads(manifest(lang))
    app.update({"name": "Trendy, send to a customer", "short_name": "Trendy Send", "description": words_for(lang)["send_desc"],
                "id": L["path"] + "send", "start_url": L["path"] + "send"})
    del app["shortcuts"]
    return json.dumps(app, ensure_ascii=False, indent=2) + "\n"


def manifest(lang):
    """Name, icon and start page when someone adds the site to their phone's home screen."""
    L, w = LANGS[lang], words_for(lang)
    icons = [{"src": f"/icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)]
    icons.append({"src": "/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"})
    return json.dumps({
        "name": "Trendy Family Salon", "short_name": "Trendy Salon", "description": w["app_desc"], "lang": L["tag"],
        "id": L["path"], "start_url": L["path"], "scope": "/", "display": "standalone",
        "background_color": "#0f0e0c", "theme_color": "#0f0e0c", "icons": icons,
        "shortcuts": [{"name": w["book_wa"], "url": "/book"}, {"name": w["price_eyebrow"], "url": L["path"] + "#services"},
                      {"name": w["directions"], "url": "/directions"}],
    }, ensure_ascii=False, indent=2) + "\n"


def sitemap():
    links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{code}" href="{ORIGIN}{o["path"]}"/>' for code, o in LANGS.items())
    links += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{ORIGIN}/"/>'
    photos = "".join(f"\n    <image:image><image:loc>{ORIGIN}/assets/img/{name}</image:loc></image:image>" for name in ("storefront-night.jpg", "storefront.jpg", "munawar.jpg", "team.jpg",
                      "at-work.jpg", "inside-chair.jpg", "inside-wall.jpg", "inside-mirror.jpg"))
    urls = "".join(f'\n  <url>\n    <loc>{ORIGIN}{o["path"]}</loc>\n    <lastmod>{FACTS["updated"]}</lastmod>{links}{photos}\n  </url>' for o in LANGS.values())
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + urls + "\n</urlset>\n")


def outputs():
    files = {"sitemap.xml": sitemap(), CONTACT: contact_file()}
    for lang, L in LANGS.items():
        folder = L["path"].strip("/")
        files[os.path.join(folder, "index.html")] = page(lang)
        files[os.path.join(folder, "site.webmanifest")] = manifest(lang)
        files[os.path.join(folder, "card.html")] = card_page(lang)
        files[os.path.join(folder, "send.html")] = send_page(lang)
        files[os.path.join(folder, "send.webmanifest")] = send_manifest(lang)
    return files


def stale():
    """Names of the built files that no longer match the words, prices and layout."""
    old = []
    for name, body in outputs().items():
        path = os.path.join(SITE, name)
        if not os.path.exists(path):
            old.append(name)
            continue
        with open(path, encoding="utf-8", newline="") as f:      # newline="" keeps the line ends of the contact file
            if f.read() != body:
                old.append(name)
    return old


if __name__ == "__main__":
    if "--check" in sys.argv:
        old = stale()
        print("Out of date, run python3 build.py: " + ", ".join(old) if old else "site/ is up to date.")
        sys.exit(1 if old else 0)
    for name, body in outputs().items():
        path = os.path.join(SITE, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
        print(f"{len(body.encode()):7,d} bytes  site/{name}")

#!/usr/bin/env python3
"""Checks the site before it is pushed. Run from the repo root:

    python3 tools/check.py

It reads the three pages in site/ (English, Bengali, Hindi) and the page behind the visiting card's
QR code, and fails loudly if a phone number, price, link, photo, address or language has drifted
out of step. Only the Python standard library is needed.
"""
import json, os, re, sys, tomllib
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
import build

problems, notes = [], []
where = ""
def need(ok, msg):
    if not ok:
        problems.append(f"{where}{msg}")

class Page(HTMLParser):
    """Collects the few things the checks below look at."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.stack, self.text = [], [], []
        self.ld, self.in_ld, self.in_style, self.in_script = [], False, False, False
        self.rows, self.row, self.panel = [], None, None
        self.bar, self.in_bar = [], False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if tag not in ("meta", "link", "img", "br", "source", "use", "path", "circle"):
            self.stack.append((tag, a))
        if tag == "script":
            self.in_script = True
            self.in_ld = a.get("type") == "application/ld+json"
            if self.in_ld:
                self.ld.append("")
        if tag == "style":
            self.in_style = True
        if tag == "nav" and a.get("class") == "langbar":
            self.in_bar = True
        if self.in_bar and tag == "a":
            self.bar.append({"lang": a.get("lang"), "href": a.get("href"), "current": "aria-current" in a})
        if "menu" in a.get("class", "").split() and a.get("data-for"):
            self.panel = a["data-for"]
        if tag == "a" and "line" in a.get("class", "").split():
            self.row = {"panel": self.panel, "name": "", "price": "", "href": a.get("href", "")}
    def handle_startendtag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = self.in_ld = False
        if tag == "style":
            self.in_style = False
        if tag == "nav":
            self.in_bar = False
        if tag == "a" and self.row:
            self.rows.append(self.row)
            self.row = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
    def handle_data(self, data):
        if self.in_ld:
            self.ld[-1] += data
            return
        if self.in_script or self.in_style:
            return
        self.text.append(data)
        if self.row and self.stack:
            top = self.stack[-1][0]
            if top == "span":
                self.row["name"] += data
            elif top == "b":
                self.row["price"] += data

DIGITS = {ord(d): str(i) for block in ("০১২৩৪৫৬৭৮৯", "०१२३४५६७८९") for i, d in enumerate(block)}
plain = lambda s: re.sub(r"\s+", " ", s).translate(DIGITS)
show = lambda n: "+91 " + n[-10:-5] + " " + n[-5:]

# A. The pages in site/ are exactly what build.py makes from the words, prices and layout
old = build.stale()
need(not old, "out of date, run python3 build.py first: " + ", ".join(old))

# B. Every line exists in all three languages, in the right script, with letters our fonts have
BENGALI, HINDI = re.compile(r"[\u0980-\u09ff]"), re.compile(r"[\u0900-\u0963\u0966-\u097f]")
LATIN_OK = r"\u0020-\u007e\u00a0-\u00ff\u2013\u2018\u2019\u201c\u201d\u2022\u2026\u20b9\u2122\u2192"
OUTSIDE = {"en": re.compile(f"[^{LATIN_OK}]"), "bn": re.compile(f"[^{LATIN_OK}\u0964\u0965\u0981-\u09ef\u200c\u200d]"),
           "hi": re.compile(f"[^{LATIN_OK}\u0900-\u0972\u200c\u200d]")}
lines = [(key, line) for key, line in build.DATA["words"].items()]
lines += [(f"strip, {s.get('en')}", s) for s in build.DATA["strip"]]
for panel, groups in build.PRICES.items():
    for g in groups:
        lines.append((f"{panel}, {g['group'].get('en')}", g["group"]))
        lines += [(f"{panel}, {i.get('en')}", i) for i in g["items"]]
for key, line in lines:
    for lang in build.LANGS:
        said = line.get(lang, "")
        need(said.strip(), f"{key} has no {lang} line")
        strange = OUTSIDE[lang].findall(said)
        need(not strange, f"{key} ({lang}) has characters our fonts do not have: {' '.join(sorted(set(strange)))}")
    need(BENGALI.search(line.get("bn", "")) , f"{key} is not translated to Bengali")
    need(HINDI.search(line.get("hi", "")), f"{key} is not translated to Hindi")
notes.append(f"{len(lines)} lines, each in {len(build.LANGS)} languages")

redirects = {r["from"] for r in tomllib.load(open(os.path.join(ROOT, "netlify.toml"), "rb")).get("redirects", [])}
need("/card" not in redirects, "/card is forwarded in netlify.toml, it should open site/card.html, the page behind the QR code on the visiting card")

same = {}          # things that must be identical on all three pages
def alike(name, value):
    first = same.setdefault(name, value)
    need(value == first, f"{name} differs from the English page")

for lang, L in build.LANGS.items():
    where = f"{L['path']}  "
    words = build.words_for(lang)
    page = open(os.path.join(SITE, L["path"].strip("/"), "index.html"), encoding="utf-8").read()
    p = Page()
    p.feed(page)
    visible = plain(" ".join(p.text))
    squeezed = plain("".join(p.text))
    attr = lambda tag, key: [a[key] for t, a in p.tags if t == tag and key in a]
    metas = {}
    for t, a in p.tags:
        if t == "meta":
            metas.setdefault(a.get("property") or a.get("name"), a.get("content", ""))

    # 1. Every local file the page points at exists
    local = set()
    for tag, key in (("img", "src"), ("video", "src"), ("video", "poster"), ("link", "href"), ("a", "href"), ("script", "src")):
        local.update(v for v in attr(tag, key) if v.startswith("/") and not v.startswith("//"))
    for srcset in attr("source", "srcset") + attr("img", "srcset"):
        local.update(part.strip().split(" ")[0] for part in srcset.split(","))
    local.update(re.findall(r"url\((/[^)]+)\)", page))
    for path in sorted(local):
        clean = path.split("#")[0].split("?")[0]
        if clean in redirects:
            continue
        target = os.path.join(SITE, clean.lstrip("/"))
        need(os.path.isfile(os.path.join(target, "index.html") if clean.endswith("/") else target), f"missing file: {path}")

    # 2. One WhatsApp number, valid call numbers, and the printed numbers match the links
    hrefs = attr("a", "href")
    wa = {urlparse(h).path.strip("/") for h in hrefs if h.startswith("https://wa.me/") and urlparse(h).path.strip("/")}
    need(len(wa) == 1, f"more than one WhatsApp number in links: {wa}")
    need(all(re.fullmatch(r"91\d{10}", n) for n in wa), f"WhatsApp number should be 91 followed by 10 digits: {wa}")
    tels = sorted({h[4:] for h in hrefs if h.startswith("tel:")})
    need(tels and all(re.fullmatch(r"\+91\d{10}", t) for t in tels), f"call links should look like tel:+91XXXXXXXXXX: {tels}")
    for n in list(wa) + tels:
        need(show(n) in visible, f"{show(n)} is linked but not printed on the page")
    alike("the phone numbers", (wa, tels))

    # 3. Price list rows
    need(len(p.rows) >= 40, f"only {len(p.rows)} price rows found")
    prices = []
    for r in p.rows:
        name, price = r["name"].strip(), r["price"].strip()
        need(name and re.fullmatch(r"₹[\d,]+", price), f"bad price row: {name!r} {price!r}")
        said = unquote(r["href"])
        need(r["href"].startswith("https://wa.me/91") and name in said and f"Rs {price[1:]})" in said,
             f"the WhatsApp message of {name} does not carry its name and price")
        if re.fullmatch(r"₹[\d,]+", price):
            prices.append(int(price[1:].replace(",", "")))
    for panel in sorted({r["panel"] for r in p.rows}, key=str):
        names = [r["name"].strip() for r in p.rows if r["panel"] == panel]
        dup = sorted({n for n in names if names.count(n) > 1})
        need(not dup, f"duplicate service names in {panel}: {dup}")
    alike("the price list", [(r["panel"], r["price"]) for r in p.rows])

    # 4. Business details for search engines agree with what is printed
    graph = []
    for block in p.ld:
        try:
            data = json.loads(block)
            graph += data.get("@graph", [data])
        except ValueError as e:
            problems.append(f"{where}structured data does not parse: {e}")
    salon = next((n for n in graph if n.get("@type") == "HairSalon"), None)
    need(salon is not None, "no HairSalon block in the structured data")
    hours = next((a for t, a in p.tags if a.get("id") == "hours"), {})
    if salon:
        adr = salon["address"]
        need(adr["streetAddress"].split(" ")[0] in visible, "house number in structured data is not printed on the page")
        need(adr.get("postalCode") and adr["postalCode"] in visible, "PIN code in structured data is not printed on the page")
        need(plain(words["address"]) in squeezed, "the address is not printed on the page")
        if lang == "en":
            need(adr["streetAddress"] in visible, "street address in structured data is not printed on the page")
        need(salon["telephone"] in visible, "main phone in structured data is not printed on the page")
        for c in salon.get("contactPoint", []):
            need(c["telephone"] in visible, f"{c['telephone']} in structured data is not printed on the page")
        spec = salon["openingHoursSpecification"][0]
        need(hours.get("data-open") == spec["opens"] and hours.get("data-close") == spec["closes"],
             "opening hours on the page (data-open, data-close) differ from the structured data")
        for key, clock in (("open_time", spec["opens"]), ("close_time", spec["closes"])):
            h, m = map(int, clock.split(":"))
            said = re.findall(r"\d+", plain(words[key]))
            need(said[:1] == [str(h % 12 or 12)] and (m == 0 or str(m) in said), f"{key} says {words[key]!r} but the salon's hour is {clock}")
            need(words[key] in words["hours_line"], f"the hours line does not use {key}")
        if prices:
            want = f"₹{min(prices)} to ₹{max(prices):,}"
            need(salon.get("priceRange") == want, f"priceRange should be {want!r}, found {salon.get('priceRange')!r}")
        need(len(salon["hasOfferCatalog"]["itemListElement"]) == len(p.rows), "the price list for Google has a different number of services")
        lat, lng = f"{salon['geo']['latitude']:.5f}", f"{salon['geo']['longitude']:.5f}"
        need(all(lat in v and lng in v for v in attr("iframe", "src")) and attr("iframe", "src"),
             f"map does not use the same map point as the structured data ({lat}, {lng})")
        # the directions open the salon's own page on Google Maps, by its place ID, so the phone shows its name
        ways = [h for h in hrefs if "google.com/maps/dir" in h]
        need(ways and all("destination_place_id=" + build.FACTS["google_place"] in h for h in ways), "directions link does not carry the salon's place ID on Google Maps")
        need(any(h == build.FACTS["google_review"] for h in hrefs), "the Google review button is missing")
        alike("the business block for Google", {k: salon[k] for k in ("@id", "url", "telephone", "address", "geo", "priceRange", "openingHoursSpecification")})

    # 5. One web address, and the three pages know about each other
    origin = build.ORIGIN
    links = [a for t, a in p.tags if t == "link"]
    canon = next((a["href"] for a in links if a.get("rel") == "canonical"), "")
    need(canon == origin + L["path"], f"canonical link should be {origin + L['path']}, found {canon}")
    want = {code: origin + o["path"] for code, o in build.LANGS.items()} | {"x-default": origin + "/"}
    need({a["hreflang"]: a["href"] for a in links if a.get("rel") == "alternate"} == want, "the links to the other languages (hreflang) are wrong")
    need(next((a.get("lang") for t, a in p.tags if t == "html"), None) == L["tag"], f"the page should say lang={L['tag']}")
    need([(b["lang"], b["href"]) for b in p.bar] == [(c, o["path"]) for c, o in build.LANGS.items()], "the language bar does not list the three languages in order")
    need([b["lang"] for b in p.bar if b["current"]] == [lang], "the language bar marks the wrong language")
    body = page[page.index("<body"):]
    need(body.index('class="langbar"') < body.index("<header"), "the language bar should come before everything else")
    for key in ("og:url", "og:image", "twitter:image"):
        need(metas.get(key, "").startswith(origin + "/"), f"{key} is not on {origin}")
    need(os.path.exists(os.path.join(SITE, metas.get("og:image", "")[len(origin):].lstrip("/"))), "link preview image file is missing")

    # 6. Copy rules and basics
    title = re.search(r"<title>(.*?)</title>", page, re.S).group(1).strip()
    need(len(title) <= 70, f"title is {len(title)} characters, keep it to 70")
    desc = metas.get("description", "")
    need(50 <= len(desc) <= 165, f"description is {len(desc)} characters, keep it between 50 and 165")
    for bad, why in (("\u2014", "em dash"), ("lorem ipsum", "placeholder text"), ("{{", "unfilled template marker"), ("[[", "unfilled word marker")):
        need(bad not in page.lower(), f"found {why} in the page")
    need(not re.search(r"\{[a-z_]+\}", " ".join(p.text) + " ".join(unquote(h) for h in hrefs)), "a {slot} was left unfilled")
    for t, a in p.tags:
        if t == "img":
            need("alt" in a, f"image without alt text: {a.get('src')}")
            need(a.get("width") and a.get("height"), f"image without width and height: {a.get('src')}")
        if t == "a" and a.get("target") == "_blank":
            need("noopener" in a.get("rel", ""), f"new tab link without rel=noopener: {a.get('href')}")

    notes.append(f"{L['path']:5s} {L['label']}: {len(p.rows)} prices, {len(local)} local files, title {len(title)}, description {len(desc)} characters")
    if lang == "en" and salon:
        notes.append(f"      WhatsApp {', '.join(show(n) for n in wa)}; calls {', '.join(show(t) for t in tels)}")
        notes.append(f"      map point {lat}, {lng}; hours {spec['opens']} to {spec['closes']}; price range {salon.get('priceRange')}")

# 7. The page behind the QR code on the visiting card, and the contact it saves
with open(os.path.join(SITE, build.CONTACT), encoding="utf-8", newline="") as f:
    contact = f.read()
need("\n" not in contact.replace("\r\n", ""), "the contact file lost its Windows line ends, phones may refuse it")
whole = contact.replace("\r\n ", "").split("\r\n")
need(whole[0] == "BEGIN:VCARD" and whole[-2:] == ["END:VCARD", ""], "the contact file is cut short")
saved = {l.split(":", 1)[1] for l in whole if l.startswith("TEL")}
need(saved == {"+" + build.FACTS["whatsapp"], build.FACTS["call_1"], build.FACTS["call_2"]}, f"the contact file has other numbers: {saved}")
need(f"URL:{build.ORIGIN}/" in whole, "the contact file has another web address")
need(any(l.startswith("PHOTO") and len(l) > 2000 for l in whole), "the contact file has no picture")
for lang, L in build.LANGS.items():
    where = f"{L['path']}card  "
    page = open(os.path.join(SITE, L["path"].strip("/"), "card.html"), encoding="utf-8").read()
    p = Page()
    p.feed(page)
    words, visible = build.words_for(lang), " ".join("".join(p.text).split())
    hrefs = [a.get("href", "") for t, a in p.tags if t == "a"]
    need("/" + build.CONTACT in hrefs, "the save contact button is missing")
    maker = [h for h in hrefs if h.startswith("https://wa.me/" + build.MAKER)]
    need(len(maker) == 1 and "Trendy Family Salon" in unquote(maker[0]), "the line for people who want such a card is missing")
    wa = [h for h in hrefs if h.startswith("https://wa.me/") and h not in maker]
    need(len(wa) == 2 and len(set(wa)) == 1 and urlparse(wa[0]).path == "/" + build.FACTS["whatsapp"], f"WhatsApp button is wrong: {wa}")
    need(wa and "scan" in unquote(wa[0]).lower(), "the WhatsApp message does not say that the card was scanned")
    need("tel:" + build.FACTS["call_1"] in hrefs, "the call button is missing")
    need(build.call_film(lang) in hrefs and '<dialog class="lb" id="call"' in page, "the call from Munawar is missing")
    need(any("google.com/maps/dir" in h and "destination_place_id=" + build.FACTS["google_place"] in h for h in hrefs), "the directions button does not open the salon on Google Maps")
    need(any(h == build.FACTS["google_review"] for h in hrefs), "the Google review button is missing")
    for n in (build.FACTS["whatsapp"], build.FACTS["call_1"]):
        need(show(n) in visible, f"{show(n)} is not printed on the page")
    need([(b["lang"], b["href"]) for b in p.bar] == [(c, o["path"] + "card") for c, o in build.LANGS.items()], "the language bar is wrong")
    need([b["lang"] for b in p.bar if b["current"]] == [lang], "the language bar marks the wrong language")
    need(f'<link rel="canonical" href="{build.ORIGIN}{L["path"]}">' in page, "the page should name the salon page as the main one for Google")
    for h in hrefs:
        clean = h.split("#")[0]
        if clean.startswith("/") and not any(os.path.isfile(os.path.join(SITE, clean.strip("/"), *end)) for end in ((), ("index.html",))) and not os.path.isfile(os.path.join(SITE, clean.strip("/") + ".html")):
            need(False, f"missing page or file: {h}")
    for path in re.findall(r'(?:src|srcset|href)="(/[^" ]+\.(?:avif|jpg|png|ico|svg|woff2))|url\((/[^)]+)\)', page):
        need(os.path.isfile(os.path.join(SITE, (path[0] or path[1]).lstrip("/"))), f"missing file: {path[0] or path[1]}")
    need("{{" not in page and "[[" not in page and "\u2014" not in page, "an unfilled marker or an em dash in the page")
    need(50 <= len(words["scan_desc"]) <= 165 and len(words["scan_title"]) <= 70, "the title or description is too long")
where = ""
notes.append(f"/card in {len(build.LANGS)} languages, contact file with {len(saved)} numbers and a picture")

# Munawar's own page, /send: the review code to show and the WhatsApp message with both links
need("/send" not in redirects, "/send is forwarded in netlify.toml, it should open site/send.html")
for lang, L in build.LANGS.items():
    where = f"{L['path']}send  "
    page = open(os.path.join(SITE, L["path"].strip("/"), "send.html"), encoding="utf-8").read()
    p = Page()
    p.feed(page)
    hrefs = [a.get("href", "") for t, a in p.tags if t == "a"]
    wa = [h for h in hrefs if h.startswith("https://wa.me/")]
    need(len(wa) == 1 and wa[0].startswith("https://wa.me/?text="), f"the green button should open WhatsApp without a number: {wa}")
    message = unquote(wa[0].split("text=", 1)[1]) if wa else ""
    links = re.findall(r"https://\S+", message)
    need(links == [build.ORIGIN + (L["path"] if lang != "en" else ""), build.ORIGIN + "/review"], f"the message should carry the website and then the review link: {links}")
    need(message == build.thank_you(lang), "the message is not the one in content/site.json")
    need([(b["lang"], b["href"]) for b in p.bar] == [(c, o["path"] + "send") for c, o in build.LANGS.items()], "the language bar is wrong")
    need('<meta name="robots" content="noindex">' in page, "this page is for Munawar, Google should not list it")
    need('src="/assets/review-qr.svg"' in page and os.path.isfile(os.path.join(SITE, "assets", "review-qr.svg")), "the review code is missing")
    need("{{" not in page and "[[" not in page and "\u2014" not in page, "an unfilled marker or an em dash in the page")
    need(json.load(open(os.path.join(SITE, L["path"].strip("/"), "send.webmanifest"), encoding="utf-8"))["start_url"] == L["path"] + "send", "the home screen icon opens another page")
where = ""
need({"/fb", "/ig"} <= redirects, "/fb or /ig is missing in netlify.toml, the films on Facebook and Instagram use them")
need("/review" in redirects, "/review is missing in netlify.toml, every printed review code opens it")
notes.append(f"/send in {len(build.LANGS)} languages")

# 8. robots.txt, sitemap and the home screen files
for name in ("robots.txt", "sitemap.xml"):
    body = open(os.path.join(SITE, name), encoding="utf-8").read()
    found = set(re.findall(r"https://[^\s<\"]+", body))
    need(found and all(u.startswith(build.ORIGIN + "/") for u in found), f"{name} mentions a different web address than {build.ORIGIN}")
    if name == "sitemap.xml":
        need(re.findall(r"<loc>([^<]+)</loc>\n    <lastmod>", body) == [build.ORIGIN + o["path"] for o in build.LANGS.values()], "the sitemap does not list the three pages")
proof = "google47a9ce0e297b1eb4.html"
need(os.path.exists(os.path.join(SITE, proof)) and open(os.path.join(SITE, proof), encoding="utf-8").read().strip() == "google-site-verification: " + proof,
     "Google's proof file for Search Console is missing or changed")
for L in build.LANGS.values():
    app = json.load(open(os.path.join(SITE, L["path"].strip("/"), "site.webmanifest"), encoding="utf-8"))
    need(app["start_url"] == L["path"], f"the home screen icon of {L['path']} opens {app['start_url']}")
notes.append(f"web address {build.ORIGIN}")

print("\n".join("  " + n for n in notes))
if problems:
    print("\nPROBLEMS")
    print("\n".join("  - " + x for x in problems))
    sys.exit(1)
print("\nAll checks passed.")

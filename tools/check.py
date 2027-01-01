#!/usr/bin/env python3
"""Checks the site before it is pushed. Run from the repo root:

    python3 tools/check.py

It reads site/index.html and fails loudly if a phone number, price, link, photo or
address has drifted out of step. Only the Python standard library is needed.
"""
import json, os, re, sys, tomllib
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = os.path.join(ROOT, "site")
page = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()

problems, notes = [], []
def need(ok, msg):
    if not ok:
        problems.append(msg)

class Page(HTMLParser):
    """Collects the few things the checks below look at."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.stack, self.text = [], [], []
        self.ld, self.in_ld, self.in_style, self.in_script = [], False, False, False
        self.rows, self.row, self.panel = [], None, None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        self.stack.append((tag, a))
        if tag == "script":
            self.in_script = True
            self.in_ld = a.get("type") == "application/ld+json"
            if self.in_ld:
                self.ld.append("")
        if tag == "style":
            self.in_style = True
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

p = Page()
p.feed(page)
visible = re.sub(r"\s+", " ", " ".join(p.text))
attr = lambda tag, key: [a[key] for t, a in p.tags if t == tag and key in a]

# 1. Every local file the page points at exists
local = set()
for tag, key in (("img", "src"), ("video", "src"), ("video", "poster"), ("link", "href"), ("a", "href"), ("script", "src")):
    local.update(v for v in attr(tag, key) if v.startswith("/") and not v.startswith("//"))
for srcset in attr("source", "srcset") + attr("img", "srcset"):
    local.update(part.strip().split(" ")[0] for part in srcset.split(","))
redirects = {r["from"] for r in tomllib.load(open(os.path.join(ROOT, "netlify.toml"), "rb")).get("redirects", [])}
need("/card" in redirects, "the /card short link is missing, the QR code on the metal card depends on it")
for path in sorted(local):
    clean = path.split("#")[0].split("?")[0]
    if clean in ("", "/") or clean in redirects:
        continue
    need(os.path.exists(os.path.join(SITE, clean.lstrip("/"))), f"missing file: {path}")
notes.append(f"{len(local)} local files referenced, all present" )

# 2. One WhatsApp number, valid call numbers, and the printed numbers match the links
hrefs = attr("a", "href")
wa = {urlparse(h).path.strip("/") for h in hrefs if h.startswith("https://wa.me/") and urlparse(h).path.strip("/")}
need(len(wa) == 1, f"more than one WhatsApp number in links: {wa}")
need(all(re.fullmatch(r"91\d{10}", n) for n in wa), f"WhatsApp number should be 91 followed by 10 digits: {wa}")
tels = sorted({h[4:] for h in hrefs if h.startswith("tel:")})
need(tels and all(re.fullmatch(r"\+91\d{10}", t) for t in tels), f"call links should look like tel:+91XXXXXXXXXX: {tels}")
show = lambda n: "+91 " + n[-10:-5] + " " + n[-5:]
for n in list(wa) + tels:
    need(show(n) in visible, f"{show(n)} is linked but not printed on the page")
notes.append(f"WhatsApp {', '.join(show(n) for n in wa)}; calls {', '.join(show(t) for t in tels)}")

# 3. Price list rows
rows = p.rows
need(len(rows) >= 40, f"only {len(rows)} price rows found")
prices = []
for r in rows:
    name, price = r["name"].strip(), r["price"].strip()
    need(name and re.fullmatch(r"₹[\d,]+", price), f"bad price row: {name!r} {price!r}")
    need(r["href"].startswith("https://wa.me/"), f"price row does not open WhatsApp: {name}")
    if re.fullmatch(r"₹[\d,]+", price):
        prices.append(int(price[1:].replace(",", "")))
for panel in sorted({r["panel"] for r in rows}, key=str):
    names = [r["name"].strip() for r in rows if r["panel"] == panel]
    dup = sorted({n for n in names if names.count(n) > 1})
    need(not dup, f"duplicate service names in {panel}: {dup}")
    notes.append(f"{panel}: {len(names)} services")

# 4. Business details for search engines agree with what is printed
graph = []
for block in p.ld:
    try:
        data = json.loads(block)
        graph += data.get("@graph", [data])
    except ValueError as e:
        problems.append(f"structured data does not parse: {e}")
salon = next((n for n in graph if n.get("@type") == "HairSalon"), None)
need(salon is not None, "no HairSalon block in the structured data")
if salon:
    adr = salon["address"]
    need(adr["streetAddress"].split(",")[0] in visible, "street address in structured data is not printed on the page")
    need(adr.get("postalCode") and adr["postalCode"] in visible, "PIN code in structured data is not printed on the page")
    need(salon["telephone"] in visible, "main phone in structured data is not printed on the page")
    for c in salon.get("contactPoint", []):
        need(c["telephone"] in visible, f"{c['telephone']} in structured data is not printed on the page")
    hours = next((a for t, a in p.tags if a.get("id") == "hours"), {})
    spec = salon["openingHoursSpecification"][0]
    need(hours.get("data-open") == spec["opens"] and hours.get("data-close") == spec["closes"],
         "opening hours on the page (data-open, data-close) differ from the structured data")
    if prices:
        want = f"₹{min(prices)} to ₹{max(prices):,}"
        need(salon.get("priceRange") == want, f"priceRange should be {want!r}, found {salon.get('priceRange')!r}")
    lat, lng = f"{salon['geo']['latitude']:.5f}", f"{salon['geo']['longitude']:.5f}"
    for what, values in (("map", attr("iframe", "src")), ("directions link", [h for h in hrefs if "google.com/maps" in h])):
        need(values and all(lat in unquote(v) and lng in unquote(v) for v in values),
             f"{what} does not use the same map point as the structured data ({lat}, {lng})")
    notes.append(f"map point {lat}, {lng}; hours {spec['opens']} to {spec['closes']}; price range {salon.get('priceRange')}")

# 5. One web address everywhere
canon = next((a["href"] for t, a in p.tags if t == "link" and a.get("rel") == "canonical"), "")
origin = canon.rstrip("/")
need(origin.startswith("https://"), "canonical link is missing or not https")
metas = {a.get("property") or a.get("name"): a.get("content", "") for t, a in p.tags if t == "meta"}
for key in ("og:url", "og:image", "twitter:image"):
    need(metas.get(key, "").startswith(origin + "/"), f"{key} is not on {origin}")
need(os.path.exists(os.path.join(SITE, metas.get("og:image", "")[len(origin):].lstrip("/"))), "link preview image file is missing")
for name in ("robots.txt", "sitemap.xml"):
    body = open(os.path.join(SITE, name), encoding="utf-8").read()
    found = set(re.findall(r"https://[^\s<\"]+", body))
    need(found and all(u.startswith(origin + "/") or "sitemaps.org" in u or "google.com/schemas" in u for u in found),
         f"{name} mentions a different web address than {origin}")
if salon:
    need(salon["url"].startswith(origin), "structured data url is not on the canonical address")
notes.append(f"web address {origin}")

# 6. Copy rules and basics
title = re.search(r"<title>(.*?)</title>", page, re.S).group(1).strip()
need(len(title) <= 70, f"title is {len(title)} characters, keep it to 70")
desc = metas.get("description", "")
need(50 <= len(desc) <= 165, f"description is {len(desc)} characters, keep it between 50 and 165")
for bad, why in (("\u2014", "em dash"), ("lorem", "placeholder text"), ("{{", "unfilled template marker")):
    need(bad not in page.lower() if bad == "lorem" else bad not in page, f"found {why} in the page")
for t, a in p.tags:
    if t == "img":
        need("alt" in a, f"image without alt text: {a.get('src')}")
        need(a.get("width") and a.get("height"), f"image without width and height: {a.get('src')}")
    if t == "a" and a.get("target") == "_blank":
        need("noopener" in a.get("rel", ""), f"new tab link without rel=noopener: {a.get('href')}")

print("\n".join("  " + n for n in notes))
if problems:
    print("\nPROBLEMS")
    print("\n".join("  - " + x for x in problems))
    sys.exit(1)
print("\nAll checks passed.")

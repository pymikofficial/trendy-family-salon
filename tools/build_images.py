"""Makes the small AVIF copies of the photos that the page loads first.

The JPEG files in site/assets/img are the masters. Run this after adding or replacing a photo:
    python3 tools/build_images.py
Needs Pillow 11.3 or newer (AVIF support).
"""
import os
from PIL import Image

IMG = os.path.join(os.path.dirname(__file__), "..", "site", "assets", "img")
# master file -> widths to make
JOBS = {
    "storefront-night.jpg": [480, 800],
    "storefront.jpg": [400, 800],
    "guest-1.jpg": [400, 800],
    "guest-2.jpg": [400, 540],
    "guest-3.jpg": [480, 900],
    "guest-4.jpg": [560, 1000],
    "guest-5.jpg": [400, 718],
    "munawar.jpg": [480, 900],
    "team.jpg": [560, 1100],
    "inside-chair.jpg": [360, 720],
    "inside-wall.jpg": [360, 720],
    "inside-mirror.jpg": [360, 720],
    "at-work.jpg": [560, 1100],
}
QUALITY = 58

for name, widths in JOBS.items():
    src = Image.open(os.path.join(IMG, name)).convert("RGB")
    for w in widths:
        w = min(w, src.width)
        h = round(src.height * w / src.width)
        out = os.path.join(IMG, f"{os.path.splitext(name)[0]}-{w}.avif")
        src.resize((w, h), Image.LANCZOS).save(out, "AVIF", quality=QUALITY, speed=3)
        print(f"{os.path.basename(out):28s} {w}x{h}  {os.path.getsize(out)//1024} KB")

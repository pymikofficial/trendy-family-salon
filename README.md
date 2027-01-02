# Trendy Family Salon

Website for Trendy Family Salon, 261/3 Prince Anwar Shah Road, Manna Khabar More, Kolkata 700033, in three languages.

| Language | Address |
| --- | --- |
| English | https://trendy-family-salon.netlify.app |
| বাংলা | https://trendy-family-salon.netlify.app/bn/ |
| हिन्दी | https://trendy-family-salon.netlify.app/hi/ |

The first thing on every page is a bar with the three languages. Netlify publishes the `site` folder on every push to `main`.

## What is where

| Path | What it is |
| --- | --- |
| `content/site.json` | **Every word, price, phone number and the address**, each line in English, Bengali and Hindi. This is the file to edit. |
| `src/page.html` | The layout, styles and small script, shared by all three pages. |
| `src/bengali-hindi.css` | Extra styles for the Bengali and Hindi pages. |
| `src/card.html`, `src/card-front.svg` | The layout of the page that the QR code on the metal card opens, and the name and scissors at its top. |
| `build.py` | Puts the words into the layouts and writes the three pages, the card pages, the contact file, the sitemap and the home screen files into `site`. |
| `site/index.html`, `site/bn/index.html`, `site/hi/index.html` | The finished pages. Made by `build.py`, never edit them by hand. |
| `site/card.html`, `site/bn/card.html`, `site/hi/card.html`, `site/trendy-family-salon.vcf` | The page behind the QR code and the contact it saves. Also made by `build.py`. |
| `print` | The metal visiting card for the card maker, and both sides as pictures. |
| `site/404.html` | Page shown for a wrong link. |
| `site/assets/img` | Photos. The `.jpg` files are the masters, the `.avif` files are lighter copies made from them. |
| `site/assets/video` | The salon tour and the walk to the door. |
| `site/assets/fonts` | Bodoni Moda and Manrope for English, Tiro Bangla and Tiro Devanagari Hindi for the headings in those languages. All are under the Open Font License. |
| `netlify.toml` | Publish folder, security headers, caching and the short links. |
| `tools/check.py` | Checks all three pages before a push. |
| `tools/build_images.py`, `tools/build_fonts.py`, `tools/build_share_cards.py` | Rebuild the light photo copies, the fonts and the link preview pictures. |
| `tools/make_card.py` | Draws the metal visiting card. |

## Every change, three steps

1. Edit `content/site.json`. Change the line in all three languages.
2. Build and check.

```
python3 build.py
```

```
python3 tools/check.py
```

3. Fix anything the checker reports, then commit and push. The site is live in a few seconds.

The checker confirms that the pages match the words file, every line exists in all three languages and in the right script, prices, phone numbers, hours and the map point are the same on every page, each price row opens WhatsApp with the right service, every photo and file exists, and the details told to Google match what is printed.

## Changing things

1. **A price or a service.** Find the row under `prices` and edit the name or the number. The price is written once and used in all three languages. The WhatsApp message, the lowest price in the search text and the price range for Google follow on their own.
2. **Opening hours.** Change `open` and `close` under `facts`, then `open_time` and `close_time` under `words`. Every sentence that mentions the hours, and the open now line, follow. Then run `tools/build_share_cards.py`, because the hours are also in the link preview pictures.
3. **Phone or WhatsApp number.** Change it under `facts`. Also update the `/book` link in `netlify.toml`.
4. **Address or map point.** Change `street_address`, `pin`, `lat` and `lng` under `facts` and the `address` line under `words`. Also update `/directions` in `netlify.toml`.
5. **Any sentence.** Find it under `words`. Keep names such as Munawar, Trendy Family Salon and WhatsApp in English letters in every language. Prices and phone numbers use 0 to 9 everywhere. Times and the address use Bengali digits on the Bengali page.
6. **A photo.** Add the new `.jpg` to `site/assets/img` under a new name, point `build.py` at it, add it to `tools/build_images.py` and run that script. Phones keep photos for 30 days, so never reuse an old file name for a different photo.
7. Set `updated` under `facts` to the day of the change, it goes into the sitemap.

## WhatsApp messages

A tap on a price opens WhatsApp with a message in the visitor's own language. The service, Gents or Ladies and the price are also written in English inside the brackets, so Munawar always knows which row it is.

## Short links

These work on the live address and are handy for messages, posters and QR codes.

| Link | Goes to |
| --- | --- |
| `/book` or `/whatsapp` | WhatsApp chat with the salon |
| `/card` | The page behind the QR code on the metal card, `/bn/card` and `/hi/card` are the same in Bengali and Hindi. A real page, not a forward. Never remove it |
| `/bangla` or `/bengali`, `/hindi`, `/english` | The site in that language |
| `/directions` or `/map` | Google Maps directions to the door |
| `/prices` or `/menu` | The price list |
| `/gents`, `/ladies` | That price list, already opened |

## The visiting cards, steel and paper

Munawar keeps one steel card in his wallet and shows it when someone asks for his details. `tools/make_card.py` draws it, 86 x 54 mm, the size of an ATM card.

- Front: the salon's name, "Hair, beauty and family care" (the line on the salon's own T-shirts), his name and the WhatsApp number. The scissors are not printed. They are the bare steel of the card, showing through the black.
- Back: the QR code, what it opens, where the salon is, and "Designed by cosmik.work" in small letters.
- `print/trendy-metal-card.pdf` is for the card maker, with 3 mm of extra colour on every side for cutting. Its third page shows where no ink goes.
- `print/trendy-paper-card.pdf` is the same card for a print shop, on thick paper (300 GSM or more), for Munawar to give to everyone. The scissors are printed in silver grey there.

The QR code opens `/card`, a page with four big buttons: save the contact, WhatsApp, call, directions. Then the price list and the salon. The WhatsApp message from this page says that the card was scanned, so Munawar can tell where the customer came from. The last line on the page is for anyone who wants a card like it, and opens a WhatsApp chat with Soumik.

A plastic card, the kind an ATM card is made of, comes from `tools/make_pvc_card.py`. Same layout, with the scissors printed in silver and a QR code that still opens when it is scratched. The files are `print/trendy-pvc-card-front.png` and `-back.png` for a shop that prints from pictures, and `print/trendy-pvc-card.pdf` for a printer who cuts.

Steel cannot be changed, so two rules hold for good. Never remove the card pages from `build.py`, and never rename the Netlify project `trendy-family-salon`. The netlify.app address keeps working after a .com is added. To send scans somewhere else, change the page at `/card`, not the card.

After changing a number, the address or the card picture, run `python3 build.py`, so the contact file follows. The card itself is redrawn with `python3 tools/make_card.py`. The maker, the price and the rules for every client's card are in the Claude doc "Metal card, shared notes".

## Moving to a custom domain

1. Add the domain in Netlify and make it the primary domain.
2. Change `origin` under `facts` in `content/site.json`, and the address in `site/robots.txt`.
3. Build, check, then push.

## Notes

1. The map and the directions link use a map point, not a place search. Google still lists the salon at an old address, so a search by name would send people to the wrong place. Once the Google listing is corrected, the map can point at the listing instead.
2. The page sends a strict security policy. If you add anything loaded from another website, for example an analytics script, allow it in the `Content-Security-Policy` line in `netlify.toml` or the browser will block it.
3. Plain text on the Bengali and Hindi pages uses the phone's own letters, so those pages stay light. Only the headings use our own fonts.

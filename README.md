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
| `src/card.html` | The layout of the page that the QR code on the visiting card opens. |
| `src/send.html` | The layout of `/send`, the page Munawar uses himself to ask for a review and send the website. |
| `build.py` | Puts the words into the layouts and writes the three pages, the card pages, the contact file, the sitemap and the home screen files into `site`. |
| `site/index.html`, `site/bn/index.html`, `site/hi/index.html` | The finished pages. Made by `build.py`, never edit them by hand. |
| `site/card.html`, `site/bn/card.html`, `site/hi/card.html`, `site/trendy-family-salon.vcf` | The page behind the QR code and the contact it saves. Also made by `build.py`. |
| `brand` | The official logo of the salon, light and dark, as SVG and PNG. These are the files to hand to a printer or a sign maker. |
| `print` | The visiting card, both sides as pictures and as a PDF, and the "Review us on Google" code for the phone and for the counter. |
| `site/404.html` | Page shown for a wrong link. |
| `site/assets/img` | Photos. The `.jpg` files are the masters, the `.avif` files are lighter copies made from them. |
| `site/assets/video` | The salon tour and the walk to the door. |
| `site/assets/fonts` | Bodoni Moda and Manrope for English, Tiro Bangla and Tiro Devanagari Hindi for the headings in those languages. All are under the Open Font License. |
| `netlify.toml` | Publish folder, security headers, caching and the short links. |
| `tools/check.py` | Checks all three pages before a push. |
| `tools/build_images.py`, `tools/build_fonts.py`, `tools/build_share_cards.py` | Rebuild the light photo copies, the fonts and the link preview pictures. |
| `tools/make_logo.py`, `tools/logo` | Draw the official logo and write it in every size, the icons of the site too. |
| `tools/make_card.py` | Draws the visiting card. |
| `tools/make_review_qr.py` | Draws the review code, for the phone, for the counter and for `/send`. |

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
| `/card` | The page behind the QR code on the visiting card, `/bn/card` and `/hi/card` are the same in Bengali and Hindi. A real page, not a forward. Never remove it |
| `/send` | Munawar's own page, in the three languages. The review code to show a customer, and a button that opens WhatsApp with the website and the review link already written. Google does not list it |
| `/bangla` or `/bengali`, `/hindi`, `/english` | The site in that language |
| `/directions` or `/map` | Google Maps directions to the door |
| `/review` | The star box of the salon on Google, for reviews |
| `/prices` or `/menu` | The price list |
| `/gents`, `/ladies` | That price list, already opened |

## The logo

On 2 January 2027 Munawar sent the logo he uses on his T-shirts and his door, the golden scissors with the family in a circle. It is the only logo of the salon from that day. Two versions, light for white grounds and dark for black ones. The drawing the site had before is gone.

- `brand` holds the files for a printer, a sign maker or a social page.
- `site/assets/logo` holds the ones the pages show, in the header, the footer, the scan page and the 404 page.
- After a change in `tools/logo`, run `tools/make_logo.py`, `tools/build_share_cards.py`, `tools/make_card.py` and `python3 build.py`, in this order.

## Google Search Console

The site is registered there under Soumik's own Google account, since 2 January 2027. `site/google47a9ce0e297b1eb4.html`
is Google's proof for it, so never delete that file. Search Console shows which words people type before they see the site.

## Which page brings customers

Films on Facebook end with `/fb` and films on Instagram with `/ig`. Both open Munawar's WhatsApp, and the ready message
says on which page the customer saw the film.

## Munawar is calling

The round picture of Munawar under the first buttons, and on top of the card's scan page, opens a 15 second film
where he invites people himself. `site/assets/video/call-bn.mp4` has Bengali words and is used on the English and
Bengali pages, `call-hi.mp4` has Hindi words. These two are cut to start when the call is picked up, because the
button on the page already does the ringing. Without JavaScript the link simply plays the film.

## Asking for reviews

One code, one job. `tools/make_review_qr.py` draws `print/trendy-review-phone.png` for Munawar's gallery, `print/trendy-review-counter.pdf` (A5) for the counter or the mirror, and the code on `/send`. All of them open `/review`, and `netlify.toml` sends that to the star box of the salon on Google, so a printed code can be pointed elsewhere without printing again. Never remove that forward.

On `/send` he types the customer's number, or leaves it empty and picks a chat, and WhatsApp opens with the message written. The number goes to WhatsApp only, the page keeps nothing. The message is made of `msg_thanks`, `msg_thanks_web` and `msg_thanks_star` in `content/site.json`.

Google's rules: ask every customer and not only the happy ones, never give a discount or a gift for a review, and the owner and the workers do not review their own salon.

## The visiting card

One design for two uses. A PVC card, the plastic of an ATM card, for Munawar's own pocket, and the same card on thick paper (300 GSM or more) for everyone he meets. `tools/make_card.py` draws it, 86 x 54 mm.

- Front: the dark logo, his name and the WhatsApp number. Back: white, with the QR code, the address and what the scan gives.
- `print/trendy-card-front.png` and `-back.png` are for a shop that prints one card at a time from pictures.
- `print/trendy-card.pdf` is for a printer who cuts, with 3 mm of extra colour on every side.

The QR code opens `/card`, a page with five big buttons: save the contact, WhatsApp, call, directions, and a Google review. Then the price list and the salon. The WhatsApp message from this page says that the card was scanned, so Munawar can tell where the customer came from. The last line on the page is for anyone who wants a card like it, and opens a WhatsApp chat with Soumik.

A printed card cannot be changed, so two rules hold for good. Never remove the card pages from `build.py`, and never rename the Netlify project `trendy-family-salon`. The netlify.app address keeps working after a .com is added. To send scans somewhere else, change the page at `/card`, not the card.

After changing a number, the address or the card picture, run `python3 build.py`, so the contact file follows. The card itself is redrawn with `python3 tools/make_card.py`. The maker, the price and the rules for every client's card are in the Claude doc "Metal card, shared notes".

## Moving to a custom domain

1. Add the domain in Netlify and make it the primary domain.
2. Change `origin` under `facts` in `content/site.json`, and the address in `site/robots.txt`.
3. Build, check, then push.

## Notes

1. The Google listing was corrected on 2 January 2027, so the directions open the salon's own page on Google Maps by its place ID. The map on the page still uses the map point, because that is what draws the red pin. A second, older listing with the same name sits at the old Bikramgarh address, so never link to a plain search by name.
2. The page sends a strict security policy. If you add anything loaded from another website, for example an analytics script, allow it in the `Content-Security-Policy` line in `netlify.toml` or the browser will block it.
3. Plain text on the Bengali and Hindi pages uses the phone's own letters, so those pages stay light. Only the headings use our own fonts.

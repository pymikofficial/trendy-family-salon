# Trendy Family Salon

Website for Trendy Family Salon, 261/3 Prince Anwar Shah Road, Manna Khabar More, Kolkata 700033.

Live at https://trendy-family-salon.netlify.app

Plain HTML, no build step. Netlify publishes the `site` folder on every push to `main`.

## What is where

| Path | What it is |
| --- | --- |
| `site/index.html` | The whole page. Text, prices, styles and the small script are all in this one file. |
| `site/404.html` | Page shown for a wrong link. |
| `site/assets/img` | Photos. The `.jpg` files are the masters, the `.avif` files are lighter copies made from them. |
| `site/assets/video` | The salon tour and the walk to the door. |
| `site/assets/fonts` | Bodoni Moda and Manrope, cut down to what the site uses. Both are under the Open Font License. |
| `site/robots.txt`, `site/sitemap.xml` | Help Google find and read the page. |
| `site/site.webmanifest`, icons in `site/` | Name and icon when someone adds the site to their phone home screen. |
| `netlify.toml` | Publish folder, security headers, caching and the short links. |
| `tools/check.py` | Checks the page before a push. |
| `tools/build_images.py`, `tools/build_fonts.py` | Rebuild the light photo copies and the fonts. |

## Before every push

```
python3 tools/check.py
```

It confirms that every photo and file exists, there is one WhatsApp number everywhere, the printed phone numbers match the links, every price row is well formed, and the address, hours, map point and price range told to Google match what is printed on the page. Fix anything it reports before pushing.

## Changing things

Everything a visitor sees is written directly in `site/index.html`. The script at the bottom only adds extras and reads its values from the page, so there is one place to edit.

1. **A price or a service.** Find the row in the `Gents` or `Ladies` list and edit the name or the number. Each row is one line. The WhatsApp message for that row is built from the row itself.
2. **Lowest or highest price changed.** Update `priceRange` near the top of the file. The checker tells you the exact value.
3. **Opening hours.** Search for `9 AM to 10 PM` and update each place, then update `data-open` and `data-close` on the hours line and `opens` and `closes` near the top of the file. The open now line follows `data-open` and `data-close`.
4. **Phone or WhatsApp number.** Search for the old number and replace it everywhere, in both forms, for example `919330671177` and `93306 71177`. Also update the `/book` link in `netlify.toml`.
5. **Address or map point.** Search for `261/3` for the address and `22.50134` for the map point, and update every place, including `netlify.toml`.
6. **A photo.** Add the new `.jpg` to `site/assets/img` under a new name, point the page at it, add it to `tools/build_images.py` and run that script. Phones keep photos for 30 days, so never reuse an old file name for a different photo.

## Short links

These work on the live address and are handy for messages, posters and QR codes.

| Link | Goes to |
| --- | --- |
| `/book` or `/whatsapp` | WhatsApp chat with the salon |
| `/card` | The home page. This is the address inside the QR code on the metal card, so never remove it |
| `/directions` or `/map` | Google Maps directions to the door |
| `/prices` or `/menu` | The price list |
| `/gents`, `/ladies` | That price list, already opened |

## Moving to a custom domain

1. Add the domain in Netlify and make it the primary domain.
2. Replace `https://trendy-family-salon.netlify.app` with the new address in `site/index.html`, `site/robots.txt` and `site/sitemap.xml`.
3. Run `python3 tools/check.py`, then push.

## Notes

1. The map and the directions link use a map point, not a place search. Google still lists the salon at an old address, so a search by name would send people to the wrong place. Once the Google listing is corrected, the map can point at the listing instead.
2. The page sends a strict security policy. If you add anything loaded from another website, for example an analytics script, allow it in the `Content-Security-Policy` line in `netlify.toml` or the browser will block it.

# Trendy Family Salon

Website for Trendy Family Salon, near South City Mall, Kolkata.

Plain HTML, no build step. Netlify deploys every push to `main`.

## Updating details

All business details live in one block at the bottom of `index.html`, between the `SALON DETAILS` comments.

1. `SALON` holds phone, WhatsApp, address, map search text and hours.
2. `SERVICES` holds the menu. Leave `price` empty to show "Ask on WhatsApp".
3. `GUESTS` lists the gallery photos in `assets/img/`.

Empty values are hidden or softened automatically, so the site never shows a broken button.

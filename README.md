# SR Aqua Water Purifiers

Website for SR Aqua Water Purifiers, a water purifier and kitchen chimney sales and service shop in Avancha, Thimmajipet mandal, Nagarkurnool district, Telangana. Live at https://sraquafilters.com.

Customers browse the purifier models, ask for prices, request filter changes and repairs, and contact the shop by phone or WhatsApp in English or Telugu. There is no checkout and no customer database: the forms prepare a WhatsApp message on the customer's phone.

Proprietor: Gangula Ravinder Reddy. Call / WhatsApp 93978 86776. Second number 98486 87801. Exact shop pin: 16.710772, 78.249207 (supplied by the owner).

## How the site is built

| What | Where |
| --- | --- |
| Shop facts (phones, address, PIN, map pin, hours, Google profile), models, page text | `scripts/build_site.py` (`SHOP` and `MODELS` at the top) |
| Styles (design notes at the top of the file) | `dist/style.css` |
| Forms, header menu, photo viewer, offline support | `dist/app.js` |
| WhatsApp number used by the forms | `dist/config.js` (keep in step with `SHOP['whatsapp']`) |
| Security and cache headers | `dist/_headers` |
| Images served by the site | `dist/assets/` (resized copies made by `scripts/make_images.py`; water-drop artwork made by `scripts/make_water_marks.py`) |
| Image masters and old logo versions | `source-assets/` (not deployed) |
| Design history and image-edit prompts | `docs/` |

`scripts/build_site.py` writes every HTML page, `404.html`, `offline.html`, `manifest.webmanifest`, `sw.js`, `sitemap.xml`, `robots.txt` and `_redirects` into `dist/`. Do not edit those files by hand. Commit the regenerated `dist/` with your change.

Search (SEO) decisions, the keyword map and what each page targets are in [`docs/SEO.md`](docs/SEO.md). Read it before adding or renaming pages.

```sh
python3 scripts/build_site.py && python3 scripts/check_site.py   # build and check
node --check dist/app.js                                         # JavaScript syntax
npx wrangler dev                                                 # preview with Cloudflare's clean URLs
python3 scripts/make_images.py                                   # only after replacing an image master (needs Pillow)
python3 scripts/make_water_marks.py                              # only after changing the water-drop artwork
```

`check_site.py` fails on broken links or images, links that end in `.html`, missing titles, descriptions or canonical URLs, invalid structured data, FAQ data that does not match the questions on the page, the same question on two pages, one-sided hreflang links, a robots.txt that blocks the site or lacks the sitemap, a page without a 301 in `_redirects`, images over 300 KB, stale `?v=` hashes, wrong WhatsApp numbers, an incomplete sitemap or an uninstallable manifest.

### Page addresses

Pages use clean URLs: `/products`, `/products/dolphin`, `/service`, `/contact`. Cloudflare serves `contact.html` for `/contact`, so internal links, canonical tags and the sitemap must never use `.html`. `check_site.py` enforces this.

On its own, Cloudflare answers `/contact.html` with a temporary 307 redirect. The generated `dist/_redirects` file turns each of those into a permanent 301, which is what search engines want. After a deploy, `curl -sI https://sraquafilters.com/contact.html` should show `301` and `location: /contact`.

### Phones and the installable app

The site is built for Chrome on Android and Safari on iPhone first: a compact header with a Menu button and a Telugu / English link stays at the top, a Call / WhatsApp bar stays at the bottom, body text is 17 px and no text is smaller than 13 px, form fields are 17 px so iPhone Safari does not zoom, and notched phones get safe-area padding. Layouts are checked at 360 and 390 px wide (common Android phones and iPhones) and on desktop.

It is also an installable web app. On Android, Chrome offers "Install app" (or menu → Add to Home screen). On iPhone, Safari → Share → Add to Home Screen. The app opens full screen with the SR Aqua icon. Without internet, the service worker (`sw.js`) shows an offline page with both phone numbers, which still work as calls. No native iOS or Android app is involved.

## Waiting on the shop owner

These values are left empty or marked "OWNER" in `scripts/build_site.py`. Nothing is invented: an empty value is simply left out of the pages and of Google's data.

- **Opening hours** (`SHOP['opening_hours']`): shown on the contact page and footer and sent to Google once filled in.
- **Google Business Profile link** (`SHOP['google_business_url']`): create or claim the profile at business.google.com with the same name, phone and map pin, then paste its share link. The map links switch to it automatically.
- **PIN code**: 509302 is India Post's PIN for Avancha. Please confirm.
- **Villages and towns served** (`SHOP['area_served']`). Only places listed here are shown as "places we visit" and sent to Google. Nearby towns in `NEARBY` are shown as "call to check" until the owner confirms them.
- **Other listings** (`SHOP['profiles']`): Justdial, Facebook, Instagram and similar links, once they exist. They are sent to Google as `sameAs`.
- **Specifications and a starting price for each model** (`MODELS[...]['specs']`): brand, purification type, tank size, "price from" (a whole number of rupees, such as `12500`). A specification table appears on the model page once any value is filled in, and a model with a price also gets Google Product data.
- **Annual maintenance plans (AMC)**: the service page only says "ask us". If the shop offers one, describe it there with its real terms.
- **Kitchen chimneys**: the brands the shop sells (`CHIMNEY_BRANDS`), which brands it repairs, its cleaning and installation charges, and whether installation includes the wall opening for the duct and the power point. Until then the chimney pages say "ask us".
- **Telugu text**: written for this site; a native speaker should read it once.

## Hosting on Cloudflare

The site is deployed as Cloudflare Workers static assets (`wrangler.jsonc`), building from the `main` branch. Merging to `main` deploys to the live site.

- Build command: `python3 scripts/build_site.py && python3 scripts/check_site.py`
- Deploy command: `npx wrangler deploy`
- Root directory: `/` (repository root). No environment variables or paid services.
- `wrangler.jsonc` uses `html_handling: "auto-trailing-slash"` (clean URLs) and `not_found_handling: "404-page"` (serves `dist/404.html`).

### Cloudflare dashboard checklist

1. **www address.** `www.sraquafilters.com` has no DNS record today, so it does not open. Add a proxied DNS record for `www` and a Redirect Rule (Rules → Redirect Rules → template "Redirect from WWW to root") that sends it to `https://sraquafilters.com` with a 301.
2. **HTTPS.** SSL/TLS → Edge Certificates: turn on "Always Use HTTPS"; set minimum TLS 1.2. Leave Cloudflare's own HSTS setting off, because `_headers` already sends HSTS and two copies would conflict.
3. **Do not rewrite pages.** Speed → Optimization: keep Rocket Loader off. Scrape Shield: keep Email Address Obfuscation off. Both inject scripts that the site's Content-Security-Policy blocks.
4. **Caching.** Do not add a "Cache Everything" or similar Cache Rule for HTML pages. Pages must be revalidated so that updates show at once; images, CSS and JS already get long cache headers from `_headers`.
5. **Bots.** If WhatsApp or Facebook link previews stop showing, check Security → Bots: Bot Fight Mode can block preview crawlers. If Cloudflare's managed robots.txt (AI Crawl Control) is turned on, it adds its own lines to `robots.txt`; open https://sraquafilters.com/robots.txt afterwards and check that it still ends with the sitemap line and does not disallow Googlebot or Bingbot.
6. **Analytics (optional).** Cloudflare Web Analytics is cookieless. Its script is blocked by the current Content-Security-Policy; allow `https://static.cloudflareinsights.com` in `script-src` and `https://cloudflareinsights.com` in `connect-src` in `_headers` before turning it on.
7. **Preview builds (optional).** Workers Builds can upload a preview version for branches other than `main`, which lets you test a pull request on a phone before merging. Disable them if unused.
8. **Access.** The public shop must not sit behind Cloudflare Access.
9. **Accounts.** Turn on two-factor authentication for Cloudflare and GitHub. Never commit API tokens.

After each deploy, check the live headers:

```sh
curl -sI https://sraquafilters.com/ | grep -iE 'content-security|strict-transport|cross-origin-opener'
curl -sI https://sraquafilters.com/contact.html | grep -iE '^HTTP|^location'   # 307 to /contact
curl -sI https://sraquafilters.com/assets/icon-192.png | grep -i cache-control   # max-age=604800
curl -sI https://sraquafilters.com/no-such-page | head -1                         # 404
```

### Google Search Console

Add `sraquafilters.com` as a Domain property (Cloudflare can add the DNS verification record for you), submit `https://sraquafilters.com/sitemap.xml`, and use URL Inspection on the home page to request indexing. Then do the same in Bing Webmaster Tools, which can import the site straight from Search Console. The owner's full off-site plan (Google Business Profile, reviews, directory listings) is summarised in `docs/SEO.md`.

## Legacy hosting

The site was first published on ChatGPT Sites (https://rr-filters-hyderabad.calmpearl17.chatgpt.site). Its project identity is in `.openai/hosting.json`; delete that file once Cloudflare is confirmed as the only host.

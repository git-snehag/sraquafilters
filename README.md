# SR Aqua Water Purifiers

Target custom domain: https://sraquafilters.com

Original hosted site: https://rr-filters-hyderabad.calmpearl17.chatgpt.site

Static website in `dist/`, published on the existing Sites project. Hosting identity is in `.openai/hosting.json`; preserve it when updating this site.

## Edit and preview

- Page content and shared HTML: `scripts/build_site.py`. Run `python3 scripts/build_site.py` after editing it.
- Responsive styles: `dist/style.css`.
- Navigation, catalogue search, photo dialog, and WhatsApp message handling: `dist/app.js`.
- WhatsApp number configuration: `dist/config.js`. Static WhatsApp and call links are generated in `scripts/build_site.py`; update both if numbers change.
- Local preview: `python3 -m http.server 4173 --bind 127.0.0.1 --directory dist`.
- Static checks: `python3 scripts/check_site.py` and `node --check dist/app.js`.

## Current site

13 pages: Home, catalogue, six model detail pages, service, about, contact, kitchen chimneys, and privacy. Catalogue search, photo enlargement, prefilled service links, English/Telugu WhatsApp forms, mobile navigation, and call/contact controls are included.

The six retained clean product photos are served as 750px-wide WebP files (27–48 KB each). Original files remain available. No third-party fonts, analytics, or new image assets are required. Existing edited-photo documentation is in `image-edit-notes.md`.

Proprietor: Gangula Ravinder Reddy. Primary call/WhatsApp: 9397886776. Secondary call: 9848687801. Address: Avancha, Thimmajipet, Nagarkurnool, Telangana.

No prices, tank capacities, filtration configurations, warranty durations, opening hours, or customer testimonials were invented. Quotes and specifications must be confirmed with the shop. The shop map uses the owner-supplied exact pin: https://maps.google.com/?q=16.710772,78.249207. Forms prepare messages locally and do not store customer submissions on a website backend.

Search indexing is enabled, with page titles, descriptions, canonical URLs, Open Graph metadata, business structured data, robots.txt, and a sitemap using the current public URL. Update those URLs together if the domain changes later.

## Validation for the rebuild

Passed: generated-page checks for internal links/assets, unique IDs, one H1, language, metadata, JSON-LD, sitemap, and WhatsApp recipients. JavaScript syntax and message checks cover all six purifier models, chimney separation, service details, English/Telugu text, URL encoding, and missing phone configuration. All 24 checked local HTTP endpoints (pages, styles, scripts, sitemap, robots, and WebP images) returned successful responses. Browser-driven visual and device QA remains unverified: Chrome control timed out and no browser tab connector was available in this session.

## Supplied logo update

The user-supplied gold droplet and aqua-wave badge is used in the shared header, footer, About page, and favicon. The surrounding paper was removed with the built-in image tool; the transparent PNG master and optimized WebP are in `dist/assets/sr-aqua-badge-v2.*`. Responsive CSS frames the visible badge without the surrounding transparent space. The header and footer use the logo alone, with no repeated name beside it. Existing original SVG assets remain retained.

Transparent logo revision: `sr-aqua-transparent-v4.png` and `.webp` remove the dark badge and background rings, retaining the gold droplet, SR initials, aqua waves, SR Aqua name, and WATER PURIFIERS descriptor. The descriptor is deep teal for contrast on the light site. The logo stands alone in the header/footer and About section.

Logo revision 5 restores the concentric gold rings behind the droplet while retaining the transparent background. Current assets are `sr-aqua-rings-v5.png`, `sr-aqua-rings-v5.webp`, and `sr-aqua-favicon-v5.png`.

Animated logo: three SVG gold-ring layers fade out and back in from outer to inner, offset by 0.65 seconds in a 6-second cycle. The no-rings transparent bitmap sits above them so the droplet, waves, and text stay still. Reduced-motion preferences show all rings statically. The favicon remains static.

Logo motion revision 7: a reconstructed stationary gold/text bitmap is overlaid with independent SVG upper/lower aqua ribbons and a faceted diamond. Both ribbons move outward in opposite directions then return; the diamond lifts, turns, and returns on the same 6-second cycle. Ring fades continue. Reduced-motion mode stops all decorative motion. SVG gradients have unique IDs for each logo instance.

Colour revision 8: aqua header (#e8f8f7), seafoam footer (#cce9e5), deep teal utility/footer bars (#073e43), teal actions (#075c60), and restrained gold rules (#b68a35). The help-to-choose panel uses warm ivory. Light logo surfaces preserve the dark descriptor; existing ring/ribbon/diamond motion is unchanged. Mobile navigation shares the aqua surface. Text/background contrast and generated-page checks were run; browser visual QA remains unavailable in this session.

Logo and copy revision 9: the main transparent logo now uses a blue crystal water droplet, white SR initials with a restrained gold edge, blue/aqua brand lettering, and a navy descriptor. Gold rings and animated aqua ribbons remain. The home, footer, About, button, and metadata copy now uses shorter everyday language, with Telugu support in the home and footer descriptions, so village and town customers can quickly understand sales, filter-change, and repair services.

Natural-water logo revision 10 replaces the rejected dark crystal-blue droplet. Based on USGS and NOAA explanations of clear-water colour, the droplet now has a nearly clear centre, pale aqua and cyan body, and restrained azure at the thicker edges. It keeps the white SR initials, fine gold outline, gold ring animation, aqua ribbon animation, diamond motion, and transparent background.

Homepage revision 11 replaces the repeated Aqua ERA purifier in the opening hero with the retained `morning-water.png` lifestyle image, optimized as `morning-water-hero.webp`. The circular crop shows a clear pitcher and drinking glasses in a warm home kitchen. Actual purifier models remain in the collection below, while the hero now communicates the benefit of clean water at home.

Homepage revision 12 replaces the bubbly water image with the retained still-water version, optimized as `clear-water-hero.webp` (133 KB). The kitchen, pitcher, glasses, circular crop, and clean-water message remain unchanged.

Mobile navigation revision 13 removes the hamburger control. At 760px and below, the logo sits beside a compact two-column navigation grid, keeping Home, Water purifiers, Service & repair, About us, and Contact visible at all times. The active page uses a teal fill, and Contact spans the final row for a larger tap target.

Mobile navigation revision 14 replaces the boxed grid with a lighter professional header. The logo is centered above a five-column text navigation bar; all links remain visible, subtle vertical rules separate them, and the current page uses teal text with a thin gold underline. There are no button fills, rounded boxes, or hamburger control.

Logo motion revision 15 adds a restrained colour cycle to the two aqua ribbons and centre diamond. During the existing six-second movement, they shift gently from bright aqua toward natural water blue and return. The droplet, gold rings, lettering, and reduced-motion presentation remain unchanged; reduced-motion mode keeps the water elements at their original aqua colour.

Logo contrast revision 16 separates the light clear-water droplet, richer turquoise ribbons, and ice-white centre diamond by lightness as well as hue. The ribbons now use a deep teal boundary and white highlight; the diamond uses white/pale-cyan facets, a stronger deep-teal outline, and a white/teal shadow. The diamond still moves but no longer shares the ribbons' colour-cycle filter, preserving its visibility at small sizes.

Logo lettering revision 17 changes only the large `SR Aqua` wordmark from bright cyan to a rich dark water-blue gradient with restrained pale-cyan highlights. The natural-water droplet, white/gold SR initials, dark `WATER PURIFIERS` descriptor, gold rings, SVG ribbons, diamond, and all motion remain unchanged.

Logo lettering revision 18 deepens the large `SR Aqua` wordmark to navy, using a restrained medium-blue edge so the letters stay clear at mobile sizes. All other logo artwork and motion remain unchanged.

Logo lettering revision 19 changes only the large SR Aqua wordmark to solid dark navy, removing the bright edging and highlights. The transparent logo base is `dist/assets/sr-aqua-solid-navy-text-base-v19.png`; animated SVG artwork and site colors remain unchanged. Generated with the built-in imagegen tool.

## GitHub source

Repository: https://github.com/git-snehag/sraquafilters

Imported from published Sites version 29 (source commit `d605a327f1820780b531f1f96c0abfda7f49ffbc`). The `dist/` files match that version. Pushing to GitHub alone does not redeploy the existing Sites website.

## Cloudflare Pages setup

Connect `git-snehag/sraquafilters` in Cloudflare Workers & Pages → Create application → Continue to Pages → Import an existing Git repository.

- Production branch: `main`
- Framework preset: None
- Build command: `python3 scripts/build_site.py && python3 scripts/check_site.py`
- Build output directory: `dist`
- Root directory: leave blank (repository root)
- Plan: Free; no Functions, database, or paid services required

After the first successful deployment, add `sraquafilters.com` in the Pages project's Custom domains tab and follow Cloudflare's DNS setup. The earlier ChatGPT Sites A and TXT records are not the Pages hosting configuration. Domain renewal remains a separate charge. Account connection and domain activation are pending; this repository preparation does not create a Cloudflare project.

## Cloudflare Workers static deployment and security

The Workers setup screen is also supported through `wrangler.jsonc`. Use the same Python build command, deploy command `npx wrangler deploy`, and repository root `/`. Disable preview builds if unused; no environment variables are needed. The public shop must not require Cloudflare Access sign-in. Static files are served without a Worker script.

`dist/_headers` restricts scripts and styles to this origin, blocks framing, plugins and browser network API connections, prevents MIME sniffing, restricts device permissions, and enables HSTS for this hostname only. External WhatsApp and map links remain available. The forms compose messages in the browser; there is no form submission endpoint or customer database.

After deployment, verify these response headers over HTTPS. Add the custom domain in Workers Settings → Domains & Routes. Account-level security, certificate activation and DNS require Cloudflare dashboard access and are not verified by repository checks. Enable two-factor authentication on Cloudflare and GitHub. Never commit API tokens.

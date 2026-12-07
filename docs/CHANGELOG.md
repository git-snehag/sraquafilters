# Design history

Logo, colour and layout revisions, newest first. The entries before December 2026 were moved here from the README. Image masters named below now live in `source-assets/`; the site serves resized WebP copies from `dist/assets/`. Prompts used for the image edits are in `docs/design-notes/`.

## Fresh aqua redesign (December 2026)

The whole site was redesigned after the owner reviewed sample pages. Choices the owner made: light "fresh aqua" colours (pale aqua surfaces, deep teal headings and Call buttons, WhatsApp in its own green) instead of the darker blue and green first sample, and clear aqua water drops as decoration. The owner rejected grey-rimmed bubbles and large translucent circles because they looked like oil marks, so the drops have no grey rims and never sit behind text or the Call / WhatsApp buttons.

- Compact 64 px header with the droplet logo, a Menu button and a Telugu / English link; full navigation and a Call button on wide screens.
- Home page opens with who and where, Call and WhatsApp buttons and three real purifiers from the shop (the stock kitchen photo was retired), then "What do you need?" tiles, all six models with an Ask price button, service links, real shop photos, the owner's numbers, the shop banner with directions, and the questions.
- Every model card has an Ask price button that opens WhatsApp with the model named. The purifiers page has a two-question "Not sure which one?" helper.
- The contact page has one list for buying and for service; a service choice sends a service request.
- Service and guide pages have a Call / WhatsApp card beside the text on wide screens.
- The animated logo now appears on the About page only. Fonts are the phone's own, as before.
- Titles, descriptions, canonical links, structured data and the sitemap are unchanged. The home and contact page headings changed; no internal links were lost.

## Supplied logo update

The user-supplied gold droplet and aqua-wave badge is used in the shared header, footer, About page, and favicon. The surrounding paper was removed with the built-in image tool; the transparent PNG master and optimized WebP are in `source-assets/sr-aqua-badge-v2.*`. Responsive CSS frames the visible badge without the surrounding transparent space. The header and footer use the logo alone, with no repeated name beside it. Existing original SVG assets remain retained.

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

Logo lettering revision 19 changes only the large SR Aqua wordmark to solid dark navy, removing the bright edging and highlights. The transparent logo base is `source-assets/sr-aqua-solid-navy-text-base-v19.png`; animated SVG artwork and site colors remain unchanged. Generated with the built-in imagegen tool.

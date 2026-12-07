# Search (SEO) plan for sraquafilters.com

Written December 2026. Audience: India, Telangana, homes around Avancha (Thimmajipet mandal, Nagarkurnool district). Languages: English and Telugu.

## What is realistic

Nobody can guarantee first-page Google results, and anyone who promises that is selling something. A village shop will not outrank Kent, Aquaguard, Amazon, Flipkart, Urban Company or Justdial for "water filter" or "RO water purifier" across Telangana, and it should not try.

What a local shop can win:

1. **The Google Maps "local pack"** (the map with three shops) for searches such as "water purifier near me", "RO repair near me" or "RO service Jadcherla" made by people near the shop. This is decided mainly by the **Google Business Profile**, its reviews, and the shop's distance from the searcher. The website helps, but it is not the main factor.
2. **Specific local searches** such as "water purifier shop Avancha", "RO filter change Thimmajipet", "kitchen chimney repair Nagarkurnool", where there is little competition.
3. **Brand searches**: "SR Aqua", "SR Aqua water purifiers", the owner's name, the phone number.

## Keyword map

No keyword tool with Telangana search volumes was used, so volumes are unknown. Keywords are chosen by intent: someone who wants to buy or fix a purifier near the shop. Place names other than Avancha are **guesses** about where customers come from, until the owner confirms them in `SHOP['area_served']`.

| Page | Main searches it is written for | Also covers |
| --- | --- | --- |
| `/` | water purifier shop Avancha, water purifier Nagarkurnool, RO service Thimmajipet, SR Aqua | water filter shop near me, kitchen chimney |
| `/te` | వాటర్ ప్యూరిఫైయర్, ఆర్‌ఓ సర్వీస్, వాటర్ ఫిల్టర్ రిపేర్ (Telugu searches and voice search) | ఫిల్టర్ మార్పు, కిచెన్ చిమ్నీ |
| `/products` | home water purifier price, buy water purifier Nagarkurnool | RO water purifier for home |
| `/products/<model>` | the model name, model name + price | |
| `/service` | RO repair, water purifier repair, RO service, RO not working | water filter repair, AMC, low flow, leakage |
| `/water-filter-replacement` | RO filter change, RO membrane replacement, filter candle | sediment filter, carbon filter, UV lamp |
| `/water-purifier-installation` | water purifier installation, RO installation | reinstall after moving house |
| `/choose-water-purifier` | RO vs UV vs UF, best purifier for borewell water, TDS level | Mission Bhagiratha water, fluoride, IS 10500 |
| `/chimneys` | kitchen chimney shop Avancha / Nagarkurnool, kitchen chimney price | buy a chimney, chimney dealer near me |
| `/kitchen-chimney-installation` | kitchen chimney installation, chimney fitting | chimney height above stove, duct pipe, wall opening |
| `/kitchen-chimney-cleaning` | chimney cleaning, chimney service, chimney deep cleaning | baffle filter cleaning, auto-clean, oil cup |
| `/kitchen-chimney-repair` | chimney repair, chimney not working, chimney suction problem | chimney noise, oil dripping, motor, auto-clean not working |
| `/choose-kitchen-chimney` | which chimney to buy, chimney size for 3 or 4 burner stove | suction m³/hr, baffle vs filterless, ducted vs ductless |
| `/service-areas` | water purifier Jadcherla / Nagarkurnool / Mahabubnagar / Kalwakurthy / Thimmajipet | |
| `/contact` | SR Aqua phone number, SR Aqua address | directions |

Each page has one clear topic, so pages do not compete with each other.

## Decisions, and why

- **No separate page per town.** Pages like "/water-purifier-jadcherla" that swap the town name on the same text are "doorway pages", which Google's spam policy targets. There is one `/service-areas` page instead. Add a page for a town only when there is something real and different to say about it (jobs done there, a second shop, local water problems the owner knows).
- **Unconfirmed places are not claimed.** `/service-areas` lists Avancha as served and the other towns as "call to check". The structured data (`areaServed`) only names confirmed places.
- **No Product structured data until a model has a price.** Google reports Product data without a price, review or rating as an error. It is generated automatically once `price_from` is filled in.
- **No ratings or reviews in the structured data.** Google ignores self-written review markup for a local business, and inventing it breaks Google's rules. Reviews belong on the Google Business Profile.
- **FAQ structured data is included** on pages with visible questions, but expect nothing from it in Google: Google stopped showing FAQ rich results for every site on 7 May 2026 (it had limited them to government and health sites since 2023). Google says the markup does no harm and need not be removed, and other search engines and AI tools may still read it. The visible questions are what matter. `check_site.py` makes sure the data matches the visible questions and that no question appears on two pages.
- **Kitchen chimneys follow the purifier pattern** (December 2026): `/chimneys` is the shop page and hub, with one page each for installation, cleaning and service, and repair, plus a buying guide. Each page has its own questions, and none of them is a page per town. Brands, prices and whether the shop makes the wall opening for a duct are not known yet, so the pages say "ask us" (see `CHIMNEY_BRANDS` in `build_site.py`).
- **hreflang** links `/` (en-IN) and `/te` (te-IN) both ways, with `/` as x-default. Only add a Telugu page when it has a full Telugu translation, and add it to `TRANSLATIONS` in `build_site.py`.
- **robots.txt allows everything.** Pages that must not appear in search (404, offline) use a `noindex` meta tag, which Google can only read if the page is not blocked.
- **Old `.html` addresses** get a permanent 301 through `dist/_redirects`.
- **Core Web Vitals** (lab check, emulated slow 4G and a 4x slower phone CPU, December 2026): LCP about 0.7 to 1.0 s, CLS 0, page weight 100 to 280 KB, JavaScript 7 KB. Google's limits are LCP under 2.5 s and CLS under 0.1. Real-user numbers will appear in Search Console once the site has enough visitors.

## Off-site plan for the owner (this matters more than the website)

In order of impact:

1. **Google Business Profile** (business.google.com). Create or claim it with exactly the same name, phone number and address as the website: "SR Aqua Water Purifiers", 93978 86776, Avancha, Thimmajipet, Nagarkurnool, Telangana 509302. Place the map pin on the shop. Choose the primary category closest to the business (for example "Water purification company" or "Water filter supplier"; pick from the list Google offers) and add secondary categories such as "Appliance repair service" and a kitchen appliance category if offered. Add opening hours, real photos of the shop, the products and the signboard, list each service (RO repair, filter replacement, installation, chimney sales and repair), and set the service area to the villages the shop really visits. Then put the profile link in `SHOP['google_business_url']`.
2. **Reviews.** Ask every happy customer for a Google review, with a direct review link sent on WhatsApp after each job. Reply to every review, in the language it was written in. Never buy reviews or write them yourself: Google removes them and can suspend the profile.
3. **Directory listings (citations)** with the same name, phone and address: Justdial, Sulekha, IndiaMART, Facebook page, Bing Places (can import from Google). Add each link to `SHOP['profiles']`.
4. **Google Search Console**: add the site, submit the sitemap, request indexing of the home page, then check the Pages and Performance reports every month.
5. **Bing Webmaster Tools**: import from Search Console.
6. **Cloudflare**: fix `www.sraquafilters.com` (DNS record and a 301 to the main address) and turn on Always Use HTTPS (see the README checklist).
7. **Local links and mentions**: brand dealers' "find a dealer" pages, local news or community pages, WhatsApp status and Facebook posts that link to the website.

## What to measure

- Search Console: impressions and clicks for local searches, pages indexed, Core Web Vitals.
- Google Business Profile: calls, direction requests, website clicks, searches that showed the profile.
- Ask new customers "how did you find us?".

"""Build the SR Aqua Water Purifiers website into dist/.

    python3 scripts/build_site.py && python3 scripts/check_site.py

Every shop fact lives in SHOP and MODELS below. The pages, the Google structured
data, the WhatsApp links, the web-app manifest, the offline page, the service
worker and the sitemap are all generated from them.

Edited by hand (not generated): dist/style.css, dist/app.js, dist/config.js,
dist/_headers, and the images in dist/assets/ (see scripts/make_images.py).
"""
from pathlib import Path
from urllib.parse import quote
import hashlib
import html
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
BASE = 'https://sraquafilters.com'

# ---------------------------------------------------------------------------
# Shop facts. Leave a value as None until the owner confirms it. Anything that
# is None is left out of the pages and out of the Google structured data.
# ---------------------------------------------------------------------------
SHOP = {
    'name': 'SR Aqua Water Purifiers',
    'short_name': 'SR Aqua',
    'name_te': 'ఎస్.ఆర్ ఆక్వా వాటర్ ప్యూరిఫైయర్స్',
    'proprietor': 'Gangula Ravinder Reddy',
    'proprietor_te': 'గంగుల రవీందర్ రెడ్డి',
    'phone': '+919397886776',  # main call and WhatsApp number
    'phone_display': '93978 86776',
    'phone2': '+919848687801',  # second call number
    'phone2_display': '98486 87801',
    'whatsapp': '919397886776',  # if this changes, also change dist/config.js
    'village': 'Avancha',
    'mandal': 'Thimmajipet',
    'district': 'Nagarkurnool',
    'state': 'Telangana',
    # India Post lists PIN 509302 for Avancha (branch office). OWNER: please confirm.
    'postal_code': '509302',
    # Exact shop pin supplied by the owner.
    'latitude': 16.710772,
    'longitude': 78.249207,
    # OWNER TODO: the shop's Google Business Profile link (Google Maps > Share).
    'google_business_url': None,
    # OWNER TODO: opening hours, for example
    # [('Monday to Saturday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'], '09:00', '20:00'),
    #  ('Sunday', ['Sunday'], '10:00', '14:00')]
    'opening_hours': None,
    # OWNER TODO: add the villages and towns the shop really visits for installation
    # and repair. Only places listed here are shown as "we visit" and sent to Google.
    'area_served': ['Avancha'],
    # OWNER TODO: links to the shop's own listings once they exist (Google Business
    # Profile is above; add Justdial, Facebook, Instagram, IndiaMART, YouTube ...).
    # They go into the structured data as sameAs, which ties the listings to this site.
    'profiles': [],
}

# Towns near the shop. Shown on /service-areas as "nearby, call to check" until the
# owner moves a place into SHOP['area_served']. Never claim service in a place the
# owner has not confirmed: that is how local pages turn into doorway spam.
NEARBY = [
    ('Thimmajipet', 'తిమ్మాజిపేట', 'our mandal centre'),
    ('Jadcherla', 'జడ్చర్ల', 'on the Hyderabad–Bengaluru highway'),
    ('Nagarkurnool', 'నాగర్‌కర్నూల్', 'our district headquarters'),
    ('Mahabubnagar', 'మహబూబ్‌నగర్', 'the neighbouring district headquarters'),
    ('Kalwakurthy', 'కల్వకుర్తి', 'in Nagarkurnool district'),
]
PLACE_TE = {'Avancha': 'అవంచ', **{name: te for name, te, _ in NEARBY}}

# Water purifier models. Spec values are shown only once they are filled in.
# OWNER TODO: fill in brand, purification type, tank size and a starting price.
# 'price_from' is a whole number of rupees, for example 'price_from': 12500. Once a
# model has one, its page also gets Google Product data with that price.
SPEC_LABELS = [
    ('brand', 'Brand'),
    ('technology', 'Purification'),
    ('storage', 'Storage tank'),
    ('price_from', 'Price from'),
]
MODELS = [
    {'slug': 'aqua-era-silk', 'name': 'Aqua ERA Silk', 'finish': 'Champagne', 'specs': {},
     'description': 'A champagne finish with a ribbed front panel and a centrally placed dispensing tap.'},
    {'slug': 'postik-p51', 'name': 'Postik P51', 'finish': 'Blue', 'specs': {},
     'description': 'A blue cabinet with a front dispensing tap and indicator panel.'},
    {'slug': 'newdrop-leo', 'name': 'NewDrop Leo', 'finish': 'Dark', 'specs': {},
     'description': 'A dark cabinet with a transparent front panel and contrasting trim.'},
    {'slug': 'aqua-shine', 'name': 'Aqua Shine', 'finish': 'White & copper', 'specs': {},
     'description': 'A white cabinet with copper-coloured accents and a front dispensing area.'},
    {'slug': 'purala-supra', 'name': 'Purala Supra', 'finish': 'Plum', 'specs': {},
     'description': 'A plum-coloured cabinet with an integrated dispensing area.'},
    {'slug': 'dolphin', 'name': 'Dolphin', 'finish': 'White & lavender', 'specs': {},
     'description': 'A rounded white cabinet with a translucent lavender front.'},
]

# Form choices: English value (sent to the shop) and Telugu text (used when the
# customer sends the message in Telugu).
ENQUIRY_CHOICES = (
    [('Help choosing a water purifier', 'వాటర్ ప్యూరిఫైయర్ ఎంచుకోవడానికి సహాయం')]
    + [(m['name'], m['name']) for m in MODELS]
    + [('Kitchen chimney', 'కిచెన్ చిమ్నీ')]
)
SERVICE_CHOICES = [
    ('Filter replacement', 'ఫిల్టర్ మార్పు'),
    ('Low or no water flow', 'నీరు తక్కువగా రావడం / రాకపోవడం'),
    ('Water leakage', 'నీరు లీక్ అవడం'),
    ('Unusual taste or smell', 'నీటి రుచి లేదా వాసనలో తేడా'),
    ('Other purifier repair', 'ఇతర ప్యూరిఫైయర్ రిపేర్'),
    ('Kitchen chimney service / repair', 'కిచెన్ చిమ్నీ సర్వీస్ / రిపేర్'),
]

NAV = [
    ('Home', 'index', 'హోమ్'),
    ('Water purifiers', 'products', 'ప్యూరిఫైయర్లు'),
    ('Chimneys', 'chimneys', 'చిమ్నీలు'),
    ('Service & repair', 'service', 'సర్వీస్ & రిపేర్'),
    ('About us', 'about', 'మా గురించి'),
    ('Contact', 'contact', 'సంప్రదించండి'),
]

# Questions and answers. Each list is shown on a page and sent to Google as FAQPage
# data, so the visible text and the structured data always match.
FAQ_BUYING = [
    ('Which purifier should I choose?',
     'Tell us your water source (borewell, tank or Mission Bhagiratha tap water), household size and budget. '
     'We will discuss the available models and confirm their specifications before you decide. '
     'Our guide on choosing between RO, UV and UF explains the basics.'),
    ('Can I get the price before visiting?',
     'Yes. Use “Request price” on any product page to ask for the current price, stock and installation details on WhatsApp, or call the shop.'),
    ('Do you service existing purifiers?',
     'Contact us about filter replacement, leaks, low water flow or other repair needs. Share the brand, model and your village '
     'so we can confirm service availability and charges.'),
    ('What warranty and installation are included?',
     'These depend on the model and quotation. Ask us to confirm warranty cover, installation charges and filter replacement costs before you buy.'),
]
FAQ_SERVICE = [
    ('Can you repair a purifier I bought somewhere else?',
     'Tell us the brand and model, and send a photo on WhatsApp. We will tell you whether we can service it and what it may cost before anyone visits.'),
    ('Do you offer an annual maintenance contract (AMC)?',
     'Ask us whether an annual maintenance plan is available for your purifier and what it includes before you sign up.'),
    ('What will the service cost?',
     'We confirm the visit charge and the cost of any parts with you before starting the work.'),
]
FAQ_CHIMNEY = [
    ('What size of kitchen chimney do I need?',
     'A common rule is a chimney at least as wide as your stove: about 60 cm for a 2 or 3 burner stove and about 90 cm for a 3 or 4 burner stove. '
     'Send us your stove size and a photo of the wall and we will suggest options.'),
    ('How often should chimney filters be cleaned?',
     'With Indian cooking, baffle and mesh filters usually need washing every few weeks. Auto-clean chimneys still need their oil cup emptied. '
     'Follow your chimney’s manual, or ask us for a service.'),
    ('Do you install and repair chimneys?',
     'Yes, we sell, install and repair kitchen chimneys. Tell us the brand, model and problem so we can confirm the charges.'),
]

CALL = f"tel:{SHOP['phone']}"
CALL2 = f"tel:{SHOP['phone2']}"
LAT_LNG = f"{SHOP['latitude']}%2C{SHOP['longitude']}"
MAP_URL = SHOP['google_business_url'] or f'https://www.google.com/maps/search/?api=1&query={LAT_LNG}'
DIRECTIONS_URL = f'https://www.google.com/maps/dir/?api=1&destination={LAT_LNG}'
SHARE_IMAGE = '/assets/sr-aqua-share-1200x630.jpg'
LOGO_SRC = '/assets/sr-aqua-logo-v19'
OFFLINE_PRECACHE_IMAGES = [f'{LOGO_SRC}-240.webp', f'{LOGO_SRC}-400.webp']


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def esc(text):
    return html.escape(str(text), quote=True)


def url(key):
    """Clean public URL for a page key: 'index' -> '/', 'products/dolphin' -> '/products/dolphin'."""
    return '/' if key == 'index' else f'/{key}'


def versioned(path):
    """Add a content hash so browsers can cache the file and still get updates."""
    digest = hashlib.sha256((OUT / path.lstrip('/')).read_bytes()).hexdigest()[:10]
    return f'{path}?v={digest}'


def wa(interest='', kind='enquiry'):
    message = 'Hello SR Aqua Water Purifiers! ' + (
        'I would like to request service.' if kind == 'repair' else 'I am interested in a water purifier.')
    if interest:
        message += '\n' + ('Service required: ' if kind == 'repair' else 'Interested in: ') + interest
    message += '\n' + ('Please share service availability and charges.' if kind == 'repair'
                       else 'Please share the price, specifications, availability, and installation details.')
    return f"https://wa.me/{SHOP['whatsapp']}?text=" + quote(message)


def wa_text(message):
    return f"https://wa.me/{SHOP['whatsapp']}?text=" + quote(message)


def button(label, href, secondary=False, extra=''):
    cls = 'button secondary' if secondary else 'button'
    return f'<a class="{cls}" href="{esc(href)}"{" " + extra if extra else ""}>{label} <span aria-hidden="true">↗</span></a>'


def eyebrow(text):
    return f'<p class="eyebrow">{text}</p>'


def intro(kicker, title, text, text_te=''):
    te = f'<p class="intro-te" lang="te">{text_te}</p>' if text_te else ''
    return f'<section class="page-intro container">{eyebrow(kicker)}<h1>{title}</h1><p class="lead">{text}</p>{te}</section>'


def product_img(slug, name, loading='lazy', sizes='(max-width: 760px) 130px, 220px', priority=False):
    src = f'/assets/products/{slug}-clean'
    extra = ' fetchpriority="high"' if priority else ''
    return (f'<img src="{src}.webp" srcset="{src}-400.webp 400w, {src}.webp 750w" sizes="{sizes}" '
            f'alt="{esc(name)} water purifier" width="750" height="1000" loading="{loading}" decoding="async"{extra}>')


def card(model):
    slug, name, finish = model['slug'], model['name'], model['finish']
    href = url(f'products/{slug}')
    return (f'<article class="product-card" data-product="{esc(name.lower())} {esc(finish.lower())}">'
            f'<a class="product-image" href="{href}">{product_img(slug, name)}<span class="image-link" aria-hidden="true">↗</span></a>'
            f'<div class="product-info"><p class="product-category">WATER PURIFIER · {esc(finish.upper())}</p>'
            f'<h3><a href="{href}">{esc(name)}</a></h3>'
            f'<div class="card-bottom"><span>Price on enquiry</span>'
            f'<a class="text-link" href="{href}">View model <span aria-hidden="true">→</span></a></div></div></article>')


def faq(items):
    return '<div class="faq-list">' + ''.join(
        f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in items) + '</div>'


def faq_section(kicker, heading, items):
    return f'<section class="section container faq-section"><div>{eyebrow(kicker)}<h2>{heading}</h2></div>{faq(items)}</section>'


def breadcrumbs(items):
    """Visible breadcrumb trail. items: [(name, path), ...], last item is the current page."""
    *parents, (current, _path) = items
    links = ''.join(f'<a href="{path}">{esc(name)}</a><span aria-hidden="true">/</span>' for name, path in parents)
    return (f'<nav class="container breadcrumb" aria-label="Breadcrumb">{links}'
            f'<span aria-current="page">{esc(current)}</span></nav>')


def related(links, heading='Related pages'):
    """A short list of links to related pages, for internal linking."""
    cards = ''.join(f'<a href="{href}"><strong>{esc(name)}</strong><small>{esc(note)}</small></a>' for name, href, note in links)
    return f'<section class="container related-links"><h2>{heading}</h2><div>{cards}</div></section>'


def address_html(with_pin=True):
    pin = f" {SHOP['postal_code']}" if with_pin and SHOP['postal_code'] else ''
    return f"{SHOP['village']}, {SHOP['mandal']}<br>{SHOP['district']}, {SHOP['state']}{pin}"


def time_label(hhmm):
    hour, minute = (int(part) for part in hhmm.split(':'))
    suffix = 'AM' if hour < 12 else 'PM'
    return f'{(hour % 12) or 12}:{minute:02d} {suffix}'


def hours_rows():
    if not SHOP['opening_hours']:
        return []
    return [(label, f'{time_label(opens)} – {time_label(closes)}') for label, _days, opens, closes in SHOP['opening_hours']]


# ---------------------------------------------------------------------------
# Logo: a still bitmap with animated SVG rings, ribbons and diamond on top.
# ---------------------------------------------------------------------------
logo_serial = 0


def logo_art(alt='', sizes='142px', lazy=False):
    global logo_serial
    logo_serial += 1
    uid = f'logo-{logo_serial}'
    rings = ''.join(
        f'<g class="logo-ring logo-ring-{i}"><circle cx="615" cy="510" r="{radius}" fill="none" stroke="#b98324" stroke-width="6"/>'
        f'<circle cx="615" cy="510" r="{radius}" fill="none" stroke="#f4d270" stroke-width="2"/></g>'
        for i, radius in enumerate((440, 385, 330)))
    waves = f'''<svg class="logo-wave-layer" viewBox="0 0 1230 1278" aria-hidden="true" focusable="false"><defs>
 <linearGradient id="{uid}-aqua" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#efffff"/><stop offset=".18" stop-color="#33d6e2"/><stop offset=".52" stop-color="#0087a1"/><stop offset=".78" stop-color="#00b8c8"/><stop offset="1" stop-color="#70f4f1"/></linearGradient>
 <linearGradient id="{uid}-gem" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ffffff"/><stop offset=".48" stop-color="#c7f7f8"/><stop offset="1" stop-color="#65d2dd"/></linearGradient>
 </defs><g class="logo-wave logo-wave-upper">
 <path d="M450 786C537 671 641 665 750 742C871 839 971 837 1055 714C1034 861 920 915 794 850C651 746 561 723 450 786Z" fill="url(#{uid}-aqua)" stroke="#056e84" stroke-width="7" stroke-linejoin="round"/>
 <path d="M458 778C556 674 644 691 752 763C871 853 973 849 1044 736" fill="none" stroke="#f1ffff" stroke-width="8" stroke-linecap="round"/>
 <path d="M483 777C574 720 649 728 759 807C881 895 973 875 1031 787" fill="none" stroke="#24d0d5" stroke-width="6" stroke-linecap="round"/>
 </g><g class="logo-wave logo-wave-lower"><g transform="translate(0,-18)">
 <path d="M180 850C222 728 335 714 460 815C592 928 687 957 779 855C750 977 633 1008 507 943C376 845 297 785 180 850Z" fill="url(#{uid}-aqua)" stroke="#056e84" stroke-width="7" stroke-linejoin="round"/>
 <path d="M190 831C268 726 360 758 465 844C586 944 687 975 767 883" fill="none" stroke="#f1ffff" stroke-width="8" stroke-linecap="round"/>
 <path d="M203 836C295 792 351 800 457 889C585 992 684 986 747 930" fill="none" stroke="#24d0d5" stroke-width="6" stroke-linecap="round"/>
 </g></g><g class="logo-diamond">
 <path d="M615 747L688 792V876L615 919L542 876V792Z" fill="url(#{uid}-gem)" stroke="#064e61" stroke-width="8" stroke-linejoin="round"/>
 <path d="M615 747L588 808L542 792Z" fill="#ffffff"/><path d="M615 747L643 808L688 792Z" fill="#bff5f7"/>
 <path d="M542 792L570 838L542 876Z" fill="#8fe8ed"/><path d="M688 792L657 838L688 876Z" fill="#55c8d4"/>
 <path d="M570 838L615 873L588 808Z" fill="#e9ffff"/><path d="M643 808L615 873L657 838Z" fill="#9be9ed"/>
 <path d="M542 876L588 872L615 919Z" fill="#bdf5f6"/><path d="M688 876L642 872L615 919Z" fill="#70d7df"/>
 <path d="M615 747V919M542 792L615 824L688 792M542 876H688M588 808H643L615 873L588 808L570 838L615 919L657 838L643 808M542 792L615 873L688 792M542 876L615 747L688 876" fill="none" stroke="#0a6878" stroke-width="4" stroke-linejoin="round"/>
 </g></svg>'''
    loading = ' loading="lazy"' if lazy else ''
    img = (f'<img class="brand-badge" src="{LOGO_SRC}-400.webp" '
           f'srcset="{LOGO_SRC}-240.webp 240w, {LOGO_SRC}-400.webp 400w, {LOGO_SRC}-720.webp 720w" sizes="{sizes}" '
           f'width="1230" height="1278" alt="{esc(alt)}" decoding="async"{loading}>')
    return (f'<span class="logo-frame"><svg class="logo-ring-layer" viewBox="0 0 1230 1278" aria-hidden="true" focusable="false">{rings}</svg>'
            f'{img}{waves}</span>')


# ---------------------------------------------------------------------------
# Structured data for Google
# ---------------------------------------------------------------------------
def business_schema():
    data = {
        '@type': 'Store',
        '@id': f'{BASE}/#shop',
        'name': SHOP['name'],
        'alternateName': [SHOP['short_name'], SHOP['name_te']],
        'description': ('Water purifier and kitchen chimney sales, installation, filter replacement and repair '
                        f"in {SHOP['village']}, {SHOP['mandal']} mandal, {SHOP['district']} district, {SHOP['state']}."),
        'url': f'{BASE}/',
        'telephone': SHOP['phone'],
        'logo': f'{BASE}/assets/icon-512.png',
        'image': [f'{BASE}{SHARE_IMAGE}', f'{BASE}/assets/shop-banner-1200.webp'],
        'address': {
            '@type': 'PostalAddress',
            'streetAddress': f"{SHOP['village']} village, {SHOP['mandal']} mandal, {SHOP['district']} district",
            'addressLocality': SHOP['village'],
            'addressRegion': SHOP['state'],
            'postalCode': SHOP['postal_code'],
            'addressCountry': 'IN',
        },
        'geo': {'@type': 'GeoCoordinates', 'latitude': SHOP['latitude'], 'longitude': SHOP['longitude']},
        'hasMap': MAP_URL,
        'areaServed': area_served_schema(),
        'knowsLanguage': ['en', 'te'],
        'hasOfferCatalog': {
            '@type': 'OfferCatalog',
            'name': 'Water purifier and kitchen chimney sales and service',
            'itemListElement': [
                {'@type': 'Offer', 'itemOffered': {'@id': f'{BASE}{url(key)}#service'}} for key, *_ in SERVICES],
        },
        'contactPoint': [
            {'@type': 'ContactPoint', 'telephone': SHOP['phone'], 'contactType': 'sales',
             'availableLanguage': ['English', 'Telugu']},
            {'@type': 'ContactPoint', 'telephone': SHOP['phone2'], 'contactType': 'customer service',
             'availableLanguage': ['English', 'Telugu']},
        ],
    }
    if not SHOP['postal_code']:
        del data['address']['postalCode']
    same_as = ([SHOP['google_business_url']] if SHOP['google_business_url'] else []) + SHOP['profiles']
    if same_as:
        data['sameAs'] = same_as
    if SHOP['opening_hours']:
        data['openingHoursSpecification'] = [
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': days, 'opens': opens, 'closes': closes}
            for _label, days, opens, closes in SHOP['opening_hours']]
    return data


def area_served_schema():
    return [{'@type': 'Place', 'name': f"{place}, {SHOP['district']} district, {SHOP['state']}"}
            if place == SHOP['village'] else {'@type': 'Place', 'name': f"{place}, {SHOP['state']}"}
            for place in SHOP['area_served']]


# Services that get their own page and their own Google Service data:
# (page key, service name, serviceType).
SERVICES = [
    ('service', 'Water purifier repair and RO service', 'Water purifier repair'),
    ('water-filter-replacement', 'Water filter and RO membrane replacement', 'Water filter replacement'),
    ('water-purifier-installation', 'Water purifier installation', 'Water purifier installation'),
    ('chimneys', 'Kitchen chimney sales, installation and repair', 'Kitchen chimney installation and repair'),
]


def service_schema(key, description):
    _key, name, service_type = next(s for s in SERVICES if s[0] == key)
    return {'@type': 'Service', '@id': f'{BASE}{url(key)}#service', 'name': name, 'serviceType': service_type,
            'description': description, 'url': f'{BASE}{url(key)}', 'provider': {'@id': f'{BASE}/#shop'},
            'areaServed': area_served_schema(), 'availableLanguage': ['English', 'Telugu']}


def faq_schema(items):
    return {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}


def product_schema(model):
    """Only for a model with a confirmed starting price: Google rejects Product data without an offer."""
    data = {'@type': 'Product', 'name': model['name'], 'description': model['description'],
            'image': f"{BASE}/assets/products/{model['slug']}-clean.webp", 'color': model['finish'],
            'url': f"{BASE}{url('products/' + model['slug'])}",
            # A "price from" is a lowest price, so it is an AggregateOffer with lowPrice.
            'offers': {'@type': 'AggregateOffer', 'lowPrice': str(model['specs']['price_from']), 'priceCurrency': 'INR',
                       'seller': {'@id': f'{BASE}/#shop'}}}
    if model['specs'].get('brand'):
        data['brand'] = {'@type': 'Brand', 'name': model['specs']['brand']}
    return data


def website_schema():
    return {'@type': 'WebSite', '@id': f'{BASE}/#website', 'name': SHOP['name'], 'alternateName': SHOP['short_name'],
            'url': f'{BASE}/', 'inLanguage': ['en-IN', 'te-IN'], 'publisher': {'@id': f'{BASE}/#shop'}}


def breadcrumb_schema(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': name, 'item': f'{BASE}{path}'}
        for i, (name, path) in enumerate(items, 1)]}


# ---------------------------------------------------------------------------
# Page layout
# ---------------------------------------------------------------------------
PAGES = []  # (key, indexable)


# Pages that exist in both languages: English key -> Telugu key. Both pages get
# hreflang links to each other, and the English page is the x-default.
TRANSLATIONS = {'index': 'te'}


def hreflang_links(key):
    pairs = {en: te for en, te in TRANSLATIONS.items()}
    en = key if key in pairs else next((e for e, t in pairs.items() if t == key), None)
    if en is None:
        return ''
    return (f'<link rel="alternate" hreflang="en-IN" href="{BASE}{url(en)}">'
            f'<link rel="alternate" hreflang="te-IN" href="{BASE}{url(pairs[en])}">'
            f'<link rel="alternate" hreflang="x-default" href="{BASE}{url(en)}">')


def full_title(title):
    """Page title with the shop name, shortened so Google shows it without cutting it off (about 60 characters)."""
    for suffix in (SHOP['name'], SHOP['short_name']):
        if len(title) + len(suffix) + 3 <= 65:
            return f'{title} | {suffix}'
    return title


def layout(key, title, description, content, active='', extra_schema=(), indexable=True, lang='en'):
    page_title = full_title(title)
    canonical = f'{BASE}{url(key)}'
    te = lang == 'te'
    nav = ''.join(
        f'<a href="{url(target)}"' + (' aria-current="page"' if target == active else '') + f'>{esc(name_te if te else name)}</a>'
        for name, target, name_te in NAV)
    if te:
        topbar = f'<span>అవంచ, తెలంగాణ · అమ్మకాలు & సర్వీస్ · <a href="/" lang="en" hreflang="en">English</a></span><a href="{CALL}">కాల్ {SHOP["phone_display"]}</a>'
        mobile_bar = f'<a href="{CALL}">షాప్‌కు కాల్ చేయండి</a><a href="{wa()}">వాట్సాప్ ↗</a>'
    else:
        topbar = (f'<span>Local sales & service · Avancha, Telangana · <a href="{url("te")}" lang="te" hreflang="te">తెలుగు</a></span>'
                  f'<a href="{CALL}">Call {SHOP["phone_display"]}</a>')
        mobile_bar = f'<a href="{CALL}">Call the shop</a><a href="{wa()}">Chat on WhatsApp ↗</a>'
    brand = f'<a class="brand" href="/" aria-label="{SHOP["name"]} home">' + logo_art(sizes='(max-width: 760px) 82px, 142px') + '</a>'
    footer_brand = (f'<a class="brand" href="/" aria-label="{SHOP["name"]} home">'
                    + logo_art(sizes='(max-width: 760px) 177px, 191px', lazy=True) + '</a>')
    schema = {'@context': 'https://schema.org', '@graph': [business_schema(), *extra_schema]}
    robots = '' if indexable else '<meta name="robots" content="noindex">'
    seo = (f'<link rel="canonical" href="{canonical}">{hreflang_links(key)}'
           f'<meta property="og:url" content="{canonical}">') if indexable else ''
    hours = ''.join(f'<p class="footer-hours">{esc(label)}: {esc(times)}</p>' for label, times in hours_rows())
    page = f'''<!doctype html>
<html lang="{'te' if te else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#073e43">
<title>{esc(page_title)}</title>
<meta name="description" content="{esc(description)}">
{robots}{seo}
<meta property="og:site_name" content="{SHOP['name']}">
<meta property="og:locale" content="{'te_IN' if te else 'en_IN'}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(page_title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:image" content="{BASE}{SHARE_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="SR Aqua Water Purifiers banner and logo">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/sr-aqua-favicon-v5.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{SHOP['short_name']}">
<link rel="stylesheet" href="{versioned('/style.css')}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
<script src="{versioned('/config.js')}" defer></script>
<script src="{versioned('/app.js')}" defer></script>
</head>
<body>
<a class="skip" href="#main">{'కంటెంట్‌కు వెళ్ళండి' if te else 'Skip to content'}</a><div class="topbar"><div class="container">{topbar}</div></div><header><div class="container header-inner">{brand}<nav id="main-nav" aria-label="Main navigation">{nav}</nav><a class="header-contact" href="{wa()}">WhatsApp <span aria-hidden="true">↗</span></a></div></header><main id="main">{content}</main>
<footer><div class="container footer-grid"><div>{footer_brand}<p>Water purifiers for village and town homes.<br>Call us to buy, change filters, or request a repair.</p><p lang="te">గ్రామాలు మరియు పట్టణాల్లోని ఇళ్లకు వాటర్ ప్యూరిఫైయర్ల అమ్మకాలు, ఫిల్టర్ మార్పు మరియు రిపేర్ సేవలు.</p></div><div><h2>Explore</h2><a href="{url('products')}">Water purifiers</a><a href="{url('service')}">Purifier repair & RO service</a><a href="{url('water-filter-replacement')}">Filter & membrane change</a><a href="{url('water-purifier-installation')}">Purifier installation</a><a href="{url('choose-water-purifier')}">RO, UV or UF? Buying guide</a><a href="{url('chimneys')}">Kitchen chimneys</a><a href="{url('service-areas')}">Areas we serve</a><a href="{url('about')}">About SR Aqua</a><a href="{url('te')}" lang="te" hreflang="te">తెలుగులో చదవండి</a></div><div><h2>Visit & contact</h2><p>{address_html()}</p>{hours}<a href="{CALL}">{SHOP['phone_display']}</a><a href="{CALL2}">{SHOP['phone2_display']}</a><a href="{url('contact')}">Shop details →</a><a href="{DIRECTIONS_URL}" target="_blank" rel="noopener noreferrer">Get directions ↗ · <span lang="te">దారి చూడండి</span></a></div></div><div class="footer-base"><div class="container footer-bottom"><span>© <span id="year">2026</span> {SHOP['name']}</span><a href="{url('privacy')}">Privacy</a><span>Proprietor: {SHOP['proprietor']}</span></div></div></footer>
<div class="mobile-contact">{mobile_bar}</div>
</body>
</html>
'''
    page = page.replace('\n\n', '\n')
    target = OUT / ('index.html' if key == 'index' else f'{key}.html')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding='utf-8')
    PAGES.append((key, indexable))


# ---------------------------------------------------------------------------
# Enquiry and service forms (they prepare a WhatsApp message; see dist/app.js)
# ---------------------------------------------------------------------------
def label(english, telugu, optional=False):
    opt = ' <span class="optional">(optional)</span>' if optional else ''
    return f'<span class="label-text">{english}{opt}</span> <span class="label-te" lang="te">{telugu}</span>'


def contact_form(service=False):
    choices = SERVICE_CHOICES if service else ENQUIRY_CHOICES
    options = ''.join(
        f'<option value="{esc(value)}" data-te="{esc(te)}">{esc(value)}{" · " + esc(te) if te != value else ""}</option>'
        for value, te in choices)
    field = 'issue' if service else 'interest'
    model_field = (f'<label>{label("Purifier / appliance model", "బ్రాండ్ / మోడల్", True)}'
                   '<input name="model" maxlength="150" placeholder="Brand and model, if known"></label>') if service else ''
    question = label('Describe the issue', 'సమస్య ఏమిటి?', True) if service else label('Anything you’d like to ask?', 'ఇంకేమైనా అడగాలా?', True)
    placeholder = 'Tell us what is happening' if service else 'Your water source, budget, or questions'
    return (f'<form class="enquiry-form" data-contact-form="{"repair" if service else "enquiry"}">'
            f'<h2>{"Tell us what needs attention" if service else "Let’s find your purifier"}</h2>'
            '<p>We’ll continue the conversation on WhatsApp. <span lang="te">మీ సందేశం వాట్సాప్‌లో పంపండి.</span></p>'
            '<div class="form-grid">'
            f'<label>{label("Your name", "మీ పేరు", True)}<input name="name" autocomplete="name" maxlength="100" placeholder="Your name"></label>'
            f'<label>{label("Village / locality", "గ్రామం / ప్రాంతం", True)}<input name="locality" autocomplete="address-level3" maxlength="150" placeholder="Your village or area"></label>'
            '</div>'
            f'<label>{label("Service required" if service else "I’m interested in", "ఏ సర్వీస్ కావాలి?" if service else "మీకు ఏం కావాలి?")}'
            f'<select name="{field}">{options}</select></label>'
            f'{model_field}'
            f'<label>{question}<textarea name="details" rows="3" maxlength="1200" placeholder="{placeholder}"></textarea></label>'
            '<div class="form-actions">'
            '<button class="button" type="submit" name="language" value="en">Continue on WhatsApp <span aria-hidden="true">↗</span></button>'
            '<button class="button secondary telugu-button" type="submit" name="language" value="te" lang="te">తెలుగులో వాట్సాప్ సందేశం పంపండి <span aria-hidden="true">↗</span></button>'
            '</div>'
            f'<small class="form-note">Opens a message for you to review and send. Your details are not submitted to this website. <a href="{url("privacy")}">Privacy</a></small>'
            '<p class="form-status" role="status"></p></form>')


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def build_home():
    hero_img = ('<img class="hero-lifestyle" src="/assets/clear-water-hero.webp" '
                'srcset="/assets/clear-water-hero-640.webp 640w, /assets/clear-water-hero-960.webp 960w, /assets/clear-water-hero.webp 1536w" '
                'sizes="(max-width: 380px) 383px, (max-width: 760px) 435px, 630px" '
                'alt="Still clear drinking water in a glass pitcher and glasses in a home kitchen" '
                'width="1536" height="1024" fetchpriority="high" decoding="async">')
    home = (
        f'<section class="hero"><div class="container hero-grid"><div class="hero-copy">{eyebrow("SR AQUA · WATER PURIFIERS")}'
        '<h1>Water purifiers,<br>filters & repair.<br><em>Close by in Avancha.</em></h1>'
        '<p class="lead">Need a water purifier for your home? See our models, ask the price, or call us for an RO filter change or repair in and around Avancha, Thimmajipet, Nagarkurnool district.</p>'
        '<p class="hero-te" lang="te">మీ ఇంటికి వాటర్ ప్యూరిఫైయర్ కావాలా? కొత్త ప్యూరిఫైయర్, ఫిల్టర్ మార్పు లేదా రిపేర్ కోసం మమ్మల్ని సంప్రదించండి.</p>'
        f'<div class="actions">{button("See water purifiers", url("products"))}{button("Request a repair", url("service"), True)}</div>'
        f'<div class="hero-contact"><span>Have a question? <a href="{CALL}">{SHOP["phone_display"]}</a></span></div></div>'
        '<div class="hero-stage"><span class="stage-label">CLEAN WATER AT HOME</span><div class="hero-orbit"></div>'
        f'<div class="hero-photo-wrap">{hero_img}</div>'
        '<div class="hero-caption hero-photo-caption"><span><small>FOR EVERY HOME</small><strong>Clear water for everyday life.</strong></span>'
        '<span class="water-drop" aria-hidden="true">◌</span></div></div></div></section>'
        '<div class="benefit-strip"><div class="container"><span><b>01</b> Explore six purifier models</span><span><b>02</b> Get a personal quotation</span><span><b>03</b> Ask about service & repairs</span></div></div>'
        f'<section class="section container"><div class="section-heading"><div>{eyebrow("THE PURIFIER COLLECTION")}<h2>Find your everyday essential.</h2></div>'
        f'<a class="text-link" href="{url("products")}">View all 6 models →</a></div>'
        f'<div class="product-grid">{"".join(card(m) for m in MODELS[:3])}</div>'
        '<p class="section-note">Ask us for the current price, filtration specifications, warranty, and installation details for your chosen model.</p></section>'
        f'<section class="service-feature"><div class="container service-grid"><div>{eyebrow("ALREADY OWN A PURIFIER?")}'
        '<h2>Keep your purifier<br>in good hands.</h2><p>From a filter change to a leak or low water flow, tell us what needs attention. We’ll confirm the next step and service availability.</p>'
        f'{button("Request service", url("service"))}</div><div class="service-rows">'
        f'<a href="{url("water-filter-replacement")}"><span class="service-icon">01</span><span><strong>Filter & RO membrane replacement</strong><small>Sediment, carbon, membrane and UV parts</small></span><span aria-hidden="true">↗</span></a>'
        f'<a href="{url("service")}"><span class="service-icon">02</span><span><strong>Water purifier repair</strong><small>Leaks, low flow, no water and other issues</small></span><span aria-hidden="true">↗</span></a>'
        f'<a href="{url("water-purifier-installation")}"><span class="service-icon">03</span><span><strong>Installation</strong><small>New purifiers, and moving one to a new house</small></span><span aria-hidden="true">↗</span></a>'
        '</div></div></section>'
        f'<section class="visit-band chimney-band container"><div>{eyebrow("KITCHEN CHIMNEYS")}<h2>Kitchen chimneys too.</h2>'
        '<p>We sell and repair kitchen chimneys. Ask us about models, prices, and installation.</p>'
        '<p lang="te">కిచెన్ చిమ్నీల అమ్మకాలు మరియు రిపేర్ కూడా చేస్తాము.</p></div>'
        f'{button("Chimney sales & service", url("chimneys"), True)}</section>'
        f'<section class="section container steps-section"><div>{eyebrow("A SIMPLE WAY TO GET STARTED")}<h2>From browsing<br>to better-informed buying.</h2></div>'
        '<ol class="steps"><li><span>01</span><h3>Choose a model</h3><p>Browse the collection or ask us to help you shortlist.</p></li>'
        '<li><span>02</span><h3>Get the details</h3><p>Confirm the price, specifications, warranty, and installation.</p></li>'
        '<li><span>03</span><h3>Speak with our shop</h3><p>Arrange a visit or discuss availability on WhatsApp.</p></li></ol></section>'
        f'<section class="visit-band container"><div>{eyebrow("YOUR LOCAL SHOP")}<h2>Meet SR Aqua in Avancha.</h2>'
        f'<p>Speak with {SHOP["proprietor"]} about a new purifier or care for the one you own.</p></div>'
        f'{button("Shop & contact details", url("contact"), True)}</section>'
        f'<section class="visit-band container"><div>{eyebrow("WHERE WE WORK")}<h2>Homes around Avancha.</h2>'
        '<p>Our shop is in Avancha village, Thimmajipet mandal, between Jadcherla and Nagarkurnool. '
        'Living in a nearby village or town? Call us to check whether we can visit for installation or repair.</p></div>'
        f'{button("Areas we serve", url("service-areas"), True)}</section>'
        f'<section class="section container guide-band"><div>{eyebrow("RO, UV OR UF?")}<h2>Not sure what your water needs?</h2>'
        '<p>Borewell water and Mission Bhagiratha tap water are very different. Our short guide explains which purifier type suits which water.</p>'
        f'<a class="text-link" href="{url("choose-water-purifier")}">Read the buying guide →</a></div></section>'
        + faq_section('BEFORE YOU CHOOSE', 'A few helpful answers.', FAQ_BUYING))
    layout('index', 'Water Purifiers & RO Service in Avancha, Nagarkurnool',
           'Water purifier sales, RO repair, filter change and kitchen chimneys in Avancha, Thimmajipet, Nagarkurnool, Telangana. '
           f'Call or WhatsApp {SHOP["phone_display"]} for prices.',
           home, 'index', extra_schema=[website_schema(), faq_schema(FAQ_BUYING)])


def build_products():
    products = breadcrumbs([('Home', '/'), ('Water purifiers', url('products'))]) + intro('OUR COLLECTION', 'Water purifiers for your home.',
                     'Explore six models from our shop. Open a model to see its photo and request the details that matter for your home.',
                     'మా షాప్‌లోని ఆరు వాటర్ ప్యూరిఫైయర్ మోడళ్లు చూడండి. ధర కోసం వాట్సాప్ చేయండి.') + (
        '<section class="container catalogue"><div class="catalogue-toolbar"><p aria-live="polite"><span id="product-count">6</span> models</p>'
        '<label class="search-label"><span class="visually-hidden">Search purifier models</span>'
        '<input id="product-search" type="search" placeholder="Search by model or colour…"></label></div>'
        f'<div class="product-grid" id="product-grid">{"".join(card(m) for m in MODELS)}</div>'
        f'<p id="no-results" hidden>No models match your search. Try another name or <a href="{url("contact")}">ask us for help</a>.</p>'
        '<div class="info-note"><strong>Make an informed choice.</strong><p>Capacity, filtration configuration (RO, UV, UF), warranty and installation charges vary by model. Request a current quotation before ordering. '
        f'Not sure which type your water needs? Read our <a href="{url("choose-water-purifier")}">guide to choosing RO, UV or UF</a>.</p></div></section>'
        '<section class="container bottom-cta"><div><h2>Not sure where to start?</h2><p>Tell us your water source, household size, and budget.</p></div>'
        f'{button("Help me choose", url("contact"))}</section>')
    layout('products', 'Home Water Purifiers for Sale in Avancha, Nagarkurnool',
           'See six home water purifiers at SR Aqua, Avancha: Aqua ERA Silk, Postik P51, NewDrop Leo, Aqua Shine, Purala Supra and Dolphin. Ask the price on WhatsApp.',
           products, 'products', extra_schema=[breadcrumb_schema([('Home', '/'), ('Water purifiers', url('products'))])])


def build_product(model):
    slug, name, finish = model['slug'], model['name'], model['finish']
    specs = [(label_text, f"₹{model['specs'][key]:,} onwards" if key == 'price_from' else model['specs'][key])
             for key, label_text in SPEC_LABELS if model['specs'].get(key)]
    spec_table = ('<table class="spec-table"><caption>Specifications</caption><tbody>'
                  + ''.join(f'<tr><th scope="row">{esc(k)}</th><td>{esc(v)}</td></tr>' for k, v in specs)
                  + '</tbody></table>') if specs else ''
    others = [m for m in MODELS if m is not model][:3]
    content = (
        f'<nav class="container breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span>'
        f'<a href="{url("products")}">Water purifiers</a><span aria-hidden="true">/</span><span aria-current="page">{esc(name)}</span></nav>'
        '<section class="container product-detail"><div class="detail-photo">'
        f'<button class="photo-open" type="button" data-photo="/assets/products/{slug}-clean.webp" data-title="{esc(name)}" aria-label="Enlarge {esc(name)} photo">'
        f'{product_img(slug, name, "eager", "(max-width: 760px) 270px, 405px", priority=True)}<span>Enlarge photo ⤢</span></button></div>'
        f'<div class="detail-copy">{eyebrow("WATER PURIFIER")}<h1>{esc(name)}</h1><p class="lead">{esc(model["description"])}</p>'
        f'<p class="finish-tag">{esc(finish)} finish</p>{spec_table}'
        '<div class="price-box"><strong>Request current price</strong><p>Get availability and a quotation directly from our shop.</p></div>'
        f'<div class="actions">{button("Request price", wa(name))}{button("Call the shop", CALL, True)}</div>'
        '<div class="detail-checklist"><h2>Before you buy, we’ll help you confirm</h2><ul>'
        '<li>Purification technology and tank capacity</li><li>Suitability for your water source</li>'
        '<li>Warranty coverage and replacement filters</li><li>Installation requirements and total cost</li></ul></div>'
        '<p class="small-note">The photograph shows the model’s appearance. Please confirm the supplied configuration and included accessories with our shop.</p></div></section>'
        '<section class="container product-support"><div><h2>Need help choosing?</h2><p>Share your water source and budget. We’ll discuss suitable options.</p>'
        f'<a class="text-link" href="{url("contact")}">Ask our team →</a></div>'
        '<div><h2>Already have this model?</h2><p>Tell us about filter replacement or repair needs.</p>'
        f'<a class="text-link" href="{url("service")}?model={quote(name)}">Request service →</a> '
        f'<a class="text-link" href="{url("water-filter-replacement")}">Filter replacement →</a></div></section>'
        f'<section class="section container"><div class="section-heading"><h2>Explore other models</h2><a class="text-link" href="{url("products")}">View collection →</a></div>'
        f'<div class="product-grid">{"".join(card(x) for x in others)}</div></section>'
        f'<dialog class="photo-dialog" aria-label="{esc(name)} enlarged photo"><button class="dialog-close" type="button" aria-label="Close photo">×</button>'
        f'<img alt="" width="750" height="1000"><p>{esc(name)}</p></dialog>')
    crumbs = breadcrumb_schema([('Home', '/'), ('Water purifiers', url('products')), (name, url(f'products/{slug}'))])
    schema = [crumbs] + ([product_schema(model)] if model['specs'].get('price_from') else [])
    layout(f'products/{slug}', f'{name} Water Purifier, Price on Request, Avancha',
           f'{name} water purifier ({finish.lower()} finish) at SR Aqua, Avancha, Nagarkurnool. '
           f'Ask the price, specs, warranty and installation on WhatsApp or call {SHOP["phone_display"]}.',
           content, 'products', extra_schema=schema)


def build_about():
    banner = ('<section class="container banner-figure"><figure>'
              '<img src="/assets/shop-banner-1200.webp" srcset="/assets/shop-banner-800.webp 800w, /assets/shop-banner-1200.webp 1200w" '
              'sizes="(max-width: 1240px) calc(100vw - 36px), 1200px" width="1200" height="375" loading="lazy" decoding="async" '
              'alt="SR Aqua Water Purifiers banner: all types of water purifiers and chimneys, sales and service. Proprietor Gangula Ravinder Reddy, '
              'cell 9397886776 and 9848687801, Avancha, Thimmajipet, Nagarkurnool.">'
              '<figcaption>Our shop banner: water purifiers and chimneys, sales and service.</figcaption></figure></section>')
    about = breadcrumbs([('Home', '/'), ('About us', url('about'))]) + intro('ABOUT SR AQUA', 'A local shop you can call or visit.',
                  'We sell water purifiers and kitchen chimneys. We also help with filter changes and repairs in Avancha, Thimmajipet, Nagarkurnool.') + (
        '<section class="container about-grid"><div class="about-mark about-brand">'
        + logo_art('SR Aqua Water Purifiers — blue water droplet with SR initials and aqua waves', sizes='(max-width: 760px) 306px, 340px')
        + f'<p lang="te">{SHOP["name_te"]}</p></div><div><h2>Simple help from your local shop.</h2>'
        '<p class="lead">If you need a new purifier or your old purifier is not working well, call us, send a WhatsApp message, or visit our shop.</p>'
        '<p>We will show you the available models and explain the price, filters, installation, and repair charges before you decide.</p>'
        f'<div class="owner"><small>PROPRIETOR</small><h3>{SHOP["proprietor"]}</h3><p lang="te">{SHOP["proprietor_te"]}</p></div>'
        f'{button("Contact our shop", url("contact"))}</div></section>'
        + banner +
        '<section class="section container"><div class="section-heading"><h2>What can we help with?</h2></div><div class="about-services">'
        f'<a href="{url("products")}"><span>01</span><h3>Water purifiers</h3><p>See the models and ask the current price.</p><b>See purifiers →</b></a>'
        f'<a href="{url("service")}"><span>02</span><h3>Filter change & repair</h3><p>Tell us what problem your purifier has.</p><b>Request service →</b></a>'
        f'<a href="{url("chimneys")}"><span>03</span><h3>Kitchen chimneys</h3><p>Ask about chimney sales and service.</p><b>Ask about chimneys →</b></a>'
        '</div></section>')
    layout('about', 'About Our Shop in Avancha, Thimmajipet',
           f'Meet SR Aqua Water Purifiers and proprietor {SHOP["proprietor"]}. Water purifier and kitchen chimney sales and service in Avancha, Thimmajipet, Nagarkurnool.',
           about, 'about', extra_schema=[breadcrumb_schema([('Home', '/'), ('About us', url('about'))])])


def build_contact():
    rows = hours_rows()
    if rows:
        hours = '<dt>Opening hours</dt><dd><ul class="hours-list">' + ''.join(
            f'<li><span>{esc(day)}</span> <span>{esc(times)}</span></li>' for day, times in rows) + '</ul></dd>'
        hours_button = ''
    else:
        hours = '<dt>Before you visit</dt><dd>Call or message to confirm opening hours before visiting.</dd>'
        hours_button = button('Ask about opening hours', wa_text(
            'Hello SR Aqua Water Purifiers! I would like to visit your shop. Please share your opening hours.'), True)
    contact = breadcrumbs([('Home', '/'), ('Contact', url('contact'))]) + intro('VISIT & CONTACT', 'Talk to SR Aqua.', 'Ask about a model, get a quotation, or plan a visit to our shop.') + (
        f'<section class="container form-layout"><div class="shop-details"><h2>{SHOP["name"]}</h2><p lang="te">{SHOP["name_te"]}</p><dl>'
        f'<dt>Find us</dt><dd>{address_html()}<p lang="te">అవంచ గ్రామం, తిమ్మాజిపేట మండలం,<br>నాగర్‌కర్నూల్ జిల్లా, తెలంగాణ</p></dd>'
        f'<dt>Call or WhatsApp</dt><dd><a href="{CALL}">{SHOP["phone_display"]}</a></dd>'
        f'<dt>Additional contact</dt><dd><a href="{CALL2}">{SHOP["phone2_display"]}</a></dd>'
        f'<dt>Proprietor</dt><dd>{SHOP["proprietor"]}</dd>{hours}</dl>{hours_button}'
        f'<a class="area-map text-link" href="{DIRECTIONS_URL}" target="_blank" rel="noopener noreferrer">Get directions to our shop ↗<br><span lang="te">మా దుకాణానికి దారి చూడండి ↗</span></a>'
        f'<a class="area-map text-link" href="{MAP_URL}" target="_blank" rel="noopener noreferrer">See the shop on Google Maps ↗</a>'
        f'<a class="area-map text-link" href="{url("service-areas")}">Areas we serve →</a>'
        f'</div>{contact_form()}</section>')
    layout('contact', 'Contact: Phone, WhatsApp & Directions',
           f'Call SR Aqua Water Purifiers on {SHOP["phone"][3:]} or {SHOP["phone2"][3:]}. Shop in Avancha, Thimmajipet, Nagarkurnool, Telangana. '
           'Ask about purifiers, RO service and chimneys.',
           contact, 'contact', extra_schema=[breadcrumb_schema([('Home', '/'), ('Contact', url('contact'))])])


def service_page(key, kicker, h1, lead, lead_te, body, faq_items, title, description, crumb, active='service'):
    """A service page: breadcrumbs, intro, body, FAQ, with Breadcrumb, Service and FAQPage data."""
    trail = [('Home', '/'), (crumb, url(key))]
    content = breadcrumbs(trail) + intro(kicker, h1, lead, lead_te) + body
    schema = [breadcrumb_schema(trail), service_schema(key, description)]
    if faq_items:
        content += faq_section('QUESTIONS', 'Good to know.', faq_items)
        schema.append(faq_schema(faq_items))
    layout(key, title, description, content, active, extra_schema=schema)


def prose(*blocks):
    return '<section class="container prose seo-prose">' + ''.join(blocks) + '</section>'


def bullets(items):
    return '<ul>' + ''.join(f'<li><strong>{esc(a)}</strong> {esc(b)}</li>' for a, b in items) + '</ul>'


SERVICE_LINKS = [
    ('Filter & membrane replacement', '/water-filter-replacement', 'Sediment, carbon, RO membrane, UV'),
    ('Purifier repair', '/service', 'Low flow, leaks, noise, taste'),
    ('Installation', '/water-purifier-installation', 'New purifiers and house moves'),
    ('RO, UV or UF?', '/choose-water-purifier', 'Which purifier suits your water'),
    ('Kitchen chimneys', '/chimneys', 'Sales, installation and repair'),
    ('Areas we serve', '/service-areas', 'Avancha and nearby towns'),
]


def links_except(path):
    return [link for link in SERVICE_LINKS if link[1] != path][:4]


FAQ_FILTER = [
    ('How often should RO filters be changed?',
     'It depends on your water and how much you use. Many makers suggest changing the sediment and carbon filters about every 6 to 12 months '
     'and the RO membrane less often. Check your purifier’s manual, or ask us to look at it.'),
    ('Is a “candle” the same as a filter?',
     'Yes. Many people call the filter cartridges “candles”. Tell us what your purifier has, or send a photo, and we will identify the right ones.'),
    ('Will a new membrane fix low water flow?',
     'Sometimes. Low flow can also come from a blocked sediment filter, low inlet pressure or a pump problem, so we check before replacing parts.'),
]
FAQ_INSTALL = [
    ('Is installation included in the price?',
     'It depends on the model and quotation. We confirm installation charges and any extra fittings with you before you buy.'),
    ('What happens to the RO reject water?',
     'RO purifiers send part of the water to a drain. Many families collect it for washing utensils, mopping or watering plants. Ask us how to route it in your kitchen.'),
]
FAQ_GUIDE = [
    ('Do I need RO for borewell water?',
     'Usually, yes. Borewell water often has high TDS or hardness, and in parts of Telangana high fluoride. A TDS reading confirms it.'),
    ('Is RO a bad idea for low-TDS water?',
     'RO on water that is already low in TDS removes more minerals than needed and wastes water. A purifier with a TDS controller or mineral cartridge, '
     'or a UV or UF purifier, can suit such water better.'),
    ('What is a safe TDS level?',
     'India’s drinking water standard, IS 10500, sets 500 mg per litre as the acceptable limit and 2,000 mg per litre as the permissible limit when no other source is available.'),
]
FAQ_TE = [
    ('ధర ముందే తెలుసుకోవచ్చా?',
     'అవును. వాట్సాప్‌లో మోడల్ పేరు పంపండి లేదా కాల్ చేయండి. ధర, ఇన్‌స్టాలేషన్, వారంటీ వివరాలు చెబుతాము.'),
    ('వేరే చోట కొన్న ప్యూరిఫైయర్ రిపేర్ చేస్తారా?',
     'బ్రాండ్, మోడల్ చెప్పి, ఫోటో వాట్సాప్ చేయండి. సర్వీస్ చేయగలమో లేదో, ఎంత ఖర్చవుతుందో ముందే చెబుతాము.'),
    ('ఫిల్టర్లు ఎంత కాలానికి ఒకసారి మార్చాలి?',
     'మీ నీరు, వాడకాన్ని బట్టి మారుతుంది. చాలా కంపెనీలు సెడిమెంట్, కార్బన్ ఫిల్టర్లను సుమారు 6 నుండి 12 నెలలకు ఒకసారి మార్చమని సూచిస్తాయి. ఆర్‌ఓ మెంబ్రేన్ ఎక్కువ కాలం పనిచేస్తుంది.'),
]


def build_service():
    body = (
        '<section class="container form-layout"><div class="service-explainer"><h2>How to request service</h2><ol class="numbered-list">'
        '<li><strong>Tell us the issue</strong><p>Include your purifier brand, model and village if you know them.</p></li>'
        '<li><strong>Add a photo in WhatsApp</strong><p>A photo of the purifier and the problem helps us understand your request.</p></li>'
        '<li><strong>Confirm the visit</strong><p>We discuss availability, charges and any parts needed before the visit.</p></li></ol>'
        f'<div class="call-card"><span>Prefer to speak with us?</span><a href="{CALL}">{SHOP["phone_display"]} ↗</a><p lang="te">సర్వీస్ కోసం మమ్మల్ని సంప్రదించండి</p></div></div>'
        f'{contact_form(True)}</section>'
        + prose('<h2>Common water purifier problems</h2>'
                '<p>These are the problems people call us about most, and what they often point to. We check before replacing any part.</p>'
                + bullets([
                    ('No water, or very slow water.', 'Often a blocked sediment filter, a worn RO membrane, low inlet pressure or a pump fault.'),
                    ('Water leaking.', 'Usually a loose or cracked pipe fitting, a filter housing or the storage tank.'),
                    ('Pump noise, or the purifier never stops running.', 'Can point to a pressure switch, float or valve problem.'),
                    ('Bad taste or smell, or a higher TDS reading.', 'The filters or membrane are usually due, or the UV lamp has failed.'),
                    ('Purifier does not switch on.', 'Power supply, adapter or a control fault.'),
                ])
                + f'<p>Filters due? See <a href="{url("water-filter-replacement")}">filter and RO membrane replacement</a>. '
                  'Ask us whether an annual maintenance plan (AMC) is available for your purifier.</p>')
        + related(links_except('/service')))
    service_page('service', 'WATER PURIFIER SERVICE', 'Water purifier repair and RO service.',
                 'Is your purifier giving less water, leaking or tasting different? Tell us the problem. We confirm availability and charges '
                 'before arranging a visit in and around Avancha, Thimmajipet.',
                 'వాటర్ ప్యూరిఫైయర్ రిపేర్, ఆర్‌ఓ సర్వీస్, ఫిల్టర్ మార్పు కోసం మమ్మల్ని సంప్రదించండి. నీరు తక్కువగా రావడం, లీకేజ్, రుచిలో తేడా వంటి సమస్యలకు కాల్ చేయండి.',
                 body, FAQ_SERVICE, 'RO Water Purifier Repair & Service in Avancha',
                 'Water purifier and RO repair in Avancha, Thimmajipet, Nagarkurnool: low flow, leaks, noise, bad taste. '
                 f'Charges confirmed before the visit. Call {SHOP["phone_display"]}.', 'Service & repair')


def build_filter_replacement():
    body = (
        prose('<h2>What gets replaced</h2>'
              + bullets([
                  ('Sediment filter.', 'Stops sand, rust and mud. It clogs first, especially with borewell water.'),
                  ('Carbon filters.', 'Remove chlorine, bad taste and smell, before and after the membrane.'),
                  ('RO membrane.', 'Removes dissolved salts (TDS), hardness and fluoride. It lasts longer than the other filters.'),
                  ('UV lamp or UF membrane.', 'Deal with germs. A UV lamp can fail while the purifier still looks fine.'),
                  ('Mineral or alkaline cartridge.', 'Fitted in some purifiers to add minerals back after RO.'),
              ])
              + '<h2>Signs your filters are due</h2>'
              + bullets([
                  ('The tank fills slowly', 'or the flow from the tap has dropped.'),
                  ('The water tastes or smells different', 'from usual.'),
                  ('A TDS meter shows a rising reading', 'compared with when the purifier was new.'),
                  ('The filter-change light is on,', 'or it has been more than a year since the last change.'),
              ])
              + '<h2>Send us these details</h2>'
              '<p>Your purifier’s brand and model, a photo of the filters, when they were last changed, and your village. '
              'We will confirm the right filters and the charge before we visit.</p>')
        + f'<section class="container offline-actions"><div class="actions">'
          f'{button("Request a filter change", url("service") + "?issue=Filter%20replacement")}'
          f'{button("Call " + SHOP["phone_display"], CALL, True)}</div></section>'
        + related(links_except('/water-filter-replacement')))
    service_page('water-filter-replacement', 'FILTER REPLACEMENT', 'Water filter and RO membrane replacement.',
                 'Purifiers need new filters from time to time to keep the water clean and the flow steady. Tell us your purifier’s brand '
                 'and model and we will confirm the right filters and the charge.',
                 'ఫిల్టర్ (క్యాండిల్), ఆర్‌ఓ మెంబ్రేన్, UV ల్యాంప్ మార్పు కోసం మీ ప్యూరిఫైయర్ బ్రాండ్, మోడల్ చెప్పండి.',
                 body, FAQ_FILTER, 'RO Filter & Membrane Replacement in Avancha',
                 'RO filter, candle, membrane and UV lamp replacement for home water purifiers in Avancha, Thimmajipet, Nagarkurnool. '
                 f'Call or WhatsApp {SHOP["phone_display"]}.', 'Filter replacement')


def build_installation():
    body = (
        prose('<h2>What your kitchen needs</h2>'
              + bullets([
                  ('A wall spot', 'near the kitchen tap, away from the stove and direct sunlight.'),
                  ('A water inlet:', 'the line from your overhead tank or tap.'),
                  ('A power socket nearby,', 'for RO and UV purifiers.'),
                  ('A drain for RO reject water.', 'Collect it for washing, mopping or plants rather than wasting it.'),
              ])
              + '<h2>Moving house?</h2>'
              '<p>Ask us about removing your purifier carefully and fitting it again at your new house.</p>'
              '<h2>Send us these details</h2>'
              '<p>A photo of the wall where the purifier will go, your water source (borewell, tank or Mission Bhagiratha tap) and the purifier model. '
              'We confirm installation charges and any extra fittings with your quotation.</p>')
        + f'<section class="container offline-actions"><div class="actions">'
          f'{button("Ask about installation", wa_text("Hello SR Aqua Water Purifiers! I would like a water purifier installed. Please share the details and charges."))}'
          f'{button("See water purifiers", url("products"), True)}</div></section>'
        + related(links_except('/water-purifier-installation')))
    service_page('water-purifier-installation', 'INSTALLATION', 'Water purifier installation.',
                 'Buying a purifier, or moving one to a new house? Here is what a good installation needs, and what to send us so we can confirm the charges.',
                 'కొత్త వాటర్ ప్యూరిఫైయర్ ఇన్‌స్టాలేషన్, ఇల్లు మారినప్పుడు తీసి మళ్లీ అమర్చడం గురించి మమ్మల్ని అడగండి.',
                 body, FAQ_INSTALL, 'Water Purifier Installation in Avancha',
                 'Water purifier installation in Avancha, Thimmajipet, Nagarkurnool: what your kitchen needs, moving house, and charges confirmed '
                 f'with your quotation. Call {SHOP["phone_display"]}.', 'Installation', active='products')


def build_guide():
    trail = [('Home', '/'), ('Buying guide', url('choose-water-purifier'))]
    content = breadcrumbs(trail) + intro(
        'BUYING GUIDE', 'RO, UV or UF: which water purifier do you need?',
        'The right purifier depends on your water, not on the advert. Here is a simple way to decide, written for homes around Nagarkurnool and Mahabubnagar.',
        'బోర్ నీరు, మిషన్ భగీరథ నీరు: మీ నీటికి ఏ వాటర్ ప్యూరిఫైయర్ సరైనదో తెలుసుకోండి.') + prose(
        '<h2>Start with your water source</h2>'
        + bullets([
            ('Borewell water.', 'Often high in dissolved salts (TDS) and hardness, and in parts of Telangana in fluoride. An RO purifier is usually needed.'),
            ('Mission Bhagiratha or other treated tap water.', 'Already treated and usually lower in TDS. A UV or UF purifier may be enough, as long as your storage tank is clean.'),
            ('Both, or you are not sure.', 'An RO purifier with a TDS controller or mineral cartridge handles both kinds of water.'),
        ])
        + '<h2>What TDS tells you</h2>'
        '<p>TDS (total dissolved solids) is the amount of salts and minerals dissolved in water, measured in mg per litre (ppm). '
        'India’s drinking water standard, IS 10500, sets 500 mg per litre as the acceptable limit and 2,000 as the permissible limit when no other source is available. '
        'Above about 500, RO is usually advised. On water that is already low in TDS, RO removes more than needed and wastes water.</p>'
        '<h2>RO, UV and UF in one line each</h2>'
        + bullets([
            ('RO (reverse osmosis):', 'pushes water through a very fine membrane. Removes dissolved salts, hardness, fluoride and most germs. Needs electricity and sends some water to the drain.'),
            ('UV (ultraviolet):', 'kills bacteria and viruses with UV light. Does not remove salts or chemicals. Needs electricity and clear water.'),
            ('UF (ultrafiltration):', 'a membrane that removes bacteria and cloudiness without electricity. Does not remove dissolved salts.'),
        ])
        + '<p>Many home purifiers combine them, for example RO + UV + UF.</p>'
        '<h2>Before you buy, also ask about</h2>'
        + bullets([
            ('Tank size', 'for your family and how often the power goes off.'),
            ('Warranty and filter costs,', 'not only the purifier price.'),
            ('Service nearby.', 'A purifier is only as good as its next filter change.'),
        ])
        + f'<p>Not sure about your water? Call us on <a href="{CALL}">{SHOP["phone_display"]}</a> with your water source, or ask whether we can check its TDS. '
          f'Then see <a href="{url("products")}">our water purifier models</a>.</p>') + related(links_except('/choose-water-purifier'))
    content += faq_section('QUESTIONS', 'Good to know.', FAQ_GUIDE)
    layout('choose-water-purifier', 'RO, UV or UF? Choosing a Water Purifier in Telangana',
           'Borewell or Mission Bhagiratha water? How to choose between RO, UV and UF purifiers, what TDS means, and what to ask before you buy. From SR Aqua, Avancha.',
           content, 'products', extra_schema=[breadcrumb_schema(trail), faq_schema(FAQ_GUIDE)])


def build_areas():
    trail = [('Home', '/'), ('Areas we serve', url('service-areas'))]
    served = ''.join(f'<li><strong>{esc(p)}</strong> <span lang="te">{esc(PLACE_TE.get(p, ""))}</span></li>' for p in SHOP['area_served'])
    nearby = ''.join(f'<li><strong>{esc(name)}</strong> <span lang="te">{esc(te)}</span>, {esc(note)}</li>'
                     for name, te, note in NEARBY if name not in SHOP['area_served'])
    content = breadcrumbs(trail) + intro(
        'AREAS WE SERVE', 'Water purifier sales and service around Avancha.',
        f'SR Aqua is in Avancha village, Thimmajipet mandal, Nagarkurnool district, between Jadcherla and Nagarkurnool. '
        'Here is where we visit, and how to check whether we can come to you.',
        'మా షాప్ అవంచ గ్రామం, తిమ్మాజిపేట మండలం, నాగర్‌కర్నూల్ జిల్లాలో ఉంది. మేము మీ ఊరికి రాగలమో కాల్ చేసి తెలుసుకోండి.') + prose(
        f'<h2>Our shop</h2><p>{address_html()}. <a href="{DIRECTIONS_URL}" target="_blank" rel="noopener noreferrer">Get directions ↗</a></p>'
        f'<h2>Places we visit</h2><ul>{served}</ul>'
        + (f'<h2>Nearby towns</h2><p>If you live in or around one of these towns, call us with your village and the problem. '
           f'We will tell you whether we can visit and what it will cost.</p><ul>{nearby}</ul>' if nearby else '')
        + f'<p>Call <a href="{CALL}">{SHOP["phone_display"]}</a> or <a href="{CALL2}">{SHOP["phone2_display"]}</a>, '
          f'or <a href="{wa_text("Hello SR Aqua Water Purifiers! Can you visit my village? My village is: ")}">send your village on WhatsApp</a>.</p>'
    ) + related(links_except('/service-areas'), 'Our services')
    layout('service-areas', 'Water Purifier Service Areas: Avancha, Nagarkurnool',
           'SR Aqua, Avancha (Thimmajipet mandal): water purifier sales and RO service near Jadcherla, Nagarkurnool, '
           'Mahabubnagar and Kalwakurthy. Call to check your village.',
           content, 'contact', extra_schema=[breadcrumb_schema(trail)])


def build_telugu():
    services = [
        ('వాటర్ ప్యూరిఫైయర్ అమ్మకాలు', 'మోడళ్లు చూసి ధర అడగండి', url('products')),
        ('ఆర్‌ఓ ఫిల్టర్ (క్యాండిల్) & మెంబ్రేన్ మార్పు', 'సెడిమెంట్, కార్బన్, మెంబ్రేన్, UV', url('water-filter-replacement')),
        ('ప్యూరిఫైయర్ రిపేర్', 'నీరు రాకపోవడం, లీకేజ్, రుచిలో తేడా', url('service')),
        ('ప్యూరిఫైయర్ ఇన్‌స్టాలేషన్', 'కొత్త ప్యూరిఫైయర్, ఇల్లు మారినప్పుడు', url('water-purifier-installation')),
        ('కిచెన్ చిమ్నీలు', 'అమ్మకాలు, ఇన్‌స్టాలేషన్ & రిపేర్', url('chimneys')),
    ]
    cards = ''.join(f'<a href="{href}"><strong>{esc(a)}</strong><small>{esc(b)} · <span lang="en">English</span></small></a>'
                    for a, b, href in services)
    places = ', '.join(te for _name, te, _note in NEARBY)
    wa_te = wa_text('నమస్కారం ఎస్.ఆర్ ఆక్వా! నాకు వాటర్ ప్యూరిఫైయర్ గురించి వివరాలు కావాలి.')
    content = intro('ఎస్.ఆర్ ఆక్వా · అవంచ', 'వాటర్ ప్యూరిఫైయర్ అమ్మకాలు, ఆర్‌ఓ సర్వీస్ & రిపేర్.',
                    f'{SHOP["name_te"]}: అవంచ గ్రామం, తిమ్మాజిపేట మండలం, నాగర్‌కర్నూల్ జిల్లా. కొత్త వాటర్ ప్యూరిఫైయర్, ఫిల్టర్ మార్పు, '
                    'రిపేర్ మరియు కిచెన్ చిమ్నీల కోసం కాల్ లేదా వాట్సాప్ చేయండి.') + (
        f'<section class="container offline-actions"><div class="actions">{button("కాల్ " + SHOP["phone_display"], CALL)}'
        f'{button("వాట్సాప్ చేయండి", wa_te, True)}</div></section>'
        f'<section class="container related-links"><h2>మా సేవలు</h2><div>{cards}</div></section>'
        + prose('<h2>ఏ ప్యూరిఫైయర్ కొనాలి?</h2>'
                '<p>బోర్ నీటిలో సాధారణంగా TDS (కరిగిన లవణాలు) ఎక్కువగా ఉంటాయి, కాబట్టి ఆర్‌ఓ ప్యూరిఫైయర్ అవసరం అవుతుంది. '
                'మిషన్ భగీరథ నీరు ముందే శుద్ధి చేయబడుతుంది; దానికి UV లేదా UF సరిపోవచ్చు. మీ నీటికి ఏది సరైనదో మాతో మాట్లాడండి.</p>'
                f'<h2>మా షాప్</h2><p>అవంచ గ్రామం, తిమ్మాజిపేట మండలం, నాగర్‌కర్నూల్ జిల్లా, తెలంగాణ {SHOP["postal_code"] or ""}<br>'
                f'యజమాని: {SHOP["proprietor_te"]}<br>ఫోన్: <a href="{CALL}">{SHOP["phone_display"]}</a>, <a href="{CALL2}">{SHOP["phone2_display"]}</a><br>'
                f'<a href="{DIRECTIONS_URL}" target="_blank" rel="noopener noreferrer">దారి చూడండి ↗</a></p>'
                f'<h2>దగ్గరి ప్రాంతాలు</h2><p>{places} పరిసర గ్రామాల వారు: మేము మీ ఊరికి రాగలమో కాల్ చేసి తెలుసుకోండి.</p>')
        + faq_section('ప్రశ్నలు', 'తరచుగా అడిగే ప్రశ్నలు', FAQ_TE))
    layout('te', 'వాటర్ ప్యూరిఫైయర్ అమ్మకాలు & ఆర్‌ఓ సర్వీస్, అవంచ',
           'అవంచ, తిమ్మాజిపేట, నాగర్‌కర్నూల్: వాటర్ ప్యూరిఫైయర్ అమ్మకాలు, ఆర్‌ఓ ఫిల్టర్ మార్పు, రిపేర్, కిచెన్ చిమ్నీలు. '
           f'కాల్ లేదా వాట్సాప్: {SHOP["phone_display"]}.',
           content, 'index', extra_schema=[faq_schema(FAQ_TE)], lang='te')


def build_chimneys():
    chimney_url = wa_text('Hello SR Aqua Water Purifiers! I am interested in a kitchen chimney. Please share available models, pricing, and installation details.')
    body = (
        '<section class="container chimney-grid"><article><span class="large-number">01</span><h2>Looking for a new chimney?</h2>'
        '<p>Share your kitchen layout, stove size and budget. We’ll discuss available options and installation details.</p>'
        f'{button("Enquire about chimneys", chimney_url)}</article>'
        '<article><span class="large-number">02</span><h2>Need chimney service?</h2>'
        '<p>Tell us the brand, model and issue. Add a photo on WhatsApp so we can discuss the next step.</p>'
        f'{button("Request chimney service", url("service") + "?issue=Kitchen%20chimney%20service%20%2F%20repair", True)}</article></section>'
        + prose('<h2>Choosing a kitchen chimney</h2>'
                + bullets([
                    ('Size:', 'at least as wide as your stove, usually 60 cm or 90 cm.'),
                    ('Suction power', '(in m³/hr): more suction suits frequent frying and tadka.'),
                    ('Filter type:', 'baffle filters handle oil and spices well; auto-clean chimneys collect oil in a cup.'),
                    ('Ducted or ductless:', 'a duct to the outside removes smoke and heat better, but needs a wall opening.'),
                ])
                + '<h2>Common chimney problems</h2>'
                + bullets([
                    ('Weak suction.', 'Usually clogged filters or a blocked duct.'),
                    ('Oil dripping', 'from the filters or the hood.'),
                    ('Loud noise or vibration', 'from the motor or fan.'),
                    ('Auto-clean, lights or buttons not working.', '')
                ])
                + '<h2>Helpful details to send us</h2><ul>'
                '<li>The width of your stove or hob, and how many burners it has</li>'
                '<li>A photo of the wall where the chimney will go</li>'
                '<li>For service: the chimney brand, model and what is wrong</li></ul>')
        + related(links_except('/chimneys')))
    service_page('chimneys', 'KITCHEN CHIMNEYS', 'Kitchen chimney sales, installation and repair.',
                 'Speak with our shop about a new kitchen chimney, installation, cleaning or repair for the one you have.',
                 'కొత్త కిచెన్ చిమ్నీ, ఇన్‌స్టాలేషన్ లేదా చిమ్నీ రిపేర్ కోసం మమ్మల్ని సంప్రదించండి.',
                 body, FAQ_CHIMNEY, 'Kitchen Chimney Sales & Repair in Avancha, Nagarkurnool',
                 'Kitchen chimney sales, installation, cleaning and repair in Avancha, Thimmajipet, Nagarkurnool. Ask about models, prices and service '
                 f'on {SHOP["phone_display"]}.', 'Kitchen chimneys', active='chimneys')


def build_privacy():
    privacy = intro('YOUR INFORMATION', 'Privacy at SR Aqua.', 'How enquiry details are handled on this website.') + (
        '<section class="container prose"><h2>Enquiry forms</h2><p>The forms on this site prepare a WhatsApp message on your device. They do not send or store your name, locality, model, or message on a website database. You choose whether to send the message in WhatsApp.</p>'
        '<h2>WhatsApp and phone calls</h2><p>If you send a message or call us, the information you share is received by SR Aqua Water Purifiers to respond to your product or service enquiry. WhatsApp and other external services operate under their own privacy policies.</p>'
        '<h2>Website delivery</h2><p>The website does not add advertising trackers or analytics scripts. The hosting provider may process technical connection information to deliver and protect the website. Your browser may keep a copy of the offline page so it can still show the shop’s phone number when there is no internet.</p>'
        f'<h2>Questions</h2><p>For questions about information you have shared with our shop, call <a href="{CALL}">{SHOP["phone_display"]}</a>.</p></section>')
    layout('privacy', 'Privacy', 'Information about enquiry forms and contacting SR Aqua Water Purifiers through WhatsApp.', privacy)


def build_not_found():
    content = intro('PAGE NOT FOUND', 'This page isn’t here.',
                    'The link may be old or mistyped. Try one of these pages, or call the shop.',
                    'ఈ పేజీ దొరకలేదు. క్రింది పేజీలు చూడండి లేదా షాప్‌కు కాల్ చేయండి.') + (
        '<section class="container notfound-links"><ul>'
        f'<li><a href="{url("products")}">Water purifiers</a></li><li><a href="{url("chimneys")}">Kitchen chimneys</a></li>'
        f'<li><a href="{url("service")}">Service & repair</a></li><li><a href="{url("contact")}">Contact & directions</a></li></ul>'
        f'<div class="actions">{button("Call " + SHOP["phone_display"], CALL)}{button("Chat on WhatsApp", wa(), True)}</div></section>')
    layout('404', 'Page not found', 'This page could not be found on the SR Aqua Water Purifiers website.', content, indexable=False)


def build_offline():
    content = intro('NO INTERNET', 'You’re offline.',
                    'Check your mobile data or Wi-Fi and try again. You can still call the shop.',
                    'ఇంటర్నెట్ లేదు. మీరు షాప్‌కు కాల్ చేయవచ్చు.') + (
        f'<section class="container offline-actions"><div class="actions">{button("Call " + SHOP["phone_display"], CALL)}'
        f'{button("Call " + SHOP["phone2_display"], CALL2, True)}</div></section>')
    layout('offline', 'Offline', 'You are offline. Call SR Aqua Water Purifiers.', content, indexable=False)


# ---------------------------------------------------------------------------
# Web app manifest, service worker, sitemap, robots.txt
# ---------------------------------------------------------------------------
def build_manifest():
    manifest = {
        'name': SHOP['name'],
        'short_name': SHOP['short_name'],
        'description': 'Water purifiers and kitchen chimneys: sales, filter change and repair in Avancha, Telangana.',
        'id': '/',
        'start_url': '/',
        'scope': '/',
        'display': 'standalone',
        'lang': 'en-IN',
        'background_color': '#ffffff',
        'theme_color': '#073e43',
        'icons': [
            {'src': '/assets/icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
            {'src': '/assets/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
            {'src': '/assets/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
        ],
        'shortcuts': [
            {'name': 'Water purifiers', 'url': url('products')},
            {'name': 'Request service', 'url': url('service')},
            {'name': 'Contact & directions', 'url': url('contact')},
        ],
    }
    (OUT / 'manifest.webmanifest').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def build_service_worker():
    precache = [url('offline'), versioned('/style.css'), versioned('/app.js'), versioned('/config.js'), *OFFLINE_PRECACHE_IMAGES]
    fingerprint = hashlib.sha256(
        ('\n'.join(precache) + (OUT / 'offline.html').read_text(encoding='utf-8')).encode()).hexdigest()[:10]
    worker = f'''// Generated by scripts/build_site.py. Do not edit by hand.
// Shows the offline page, with the shop's phone numbers, when a page cannot load.
const CACHE = 'sr-aqua-{fingerprint}';
const OFFLINE_URL = '{url('offline')}';
const PRECACHE = {json.dumps(precache)};

self.addEventListener('install', (event) => {{
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(PRECACHE)).then(() => self.skipWaiting()));
}});

self.addEventListener('activate', (event) => {{
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
}});

self.addEventListener('fetch', (event) => {{
  const request = event.request;
  if (request.method !== 'GET') return;
  if (request.mode === 'navigate') {{
    event.respondWith(fetch(request).catch(() => caches.match(OFFLINE_URL)));
    return;
  }}
  const address = new URL(request.url);
  if (address.origin === self.location.origin && PRECACHE.includes(address.pathname + address.search)) {{
    event.respondWith(caches.match(request).then((cached) => cached || fetch(request)));
  }}
}});
'''
    (OUT / 'sw.js').write_text(worker, encoding='utf-8')


def build_sitemap():
    keys = sorted(key for key, indexable in PAGES if indexable)
    keys.sort(key=lambda key: (key != 'index', key))
    body = ''.join(f'<url><loc>{BASE}{url(key)}</loc></url>' for key in keys)
    (OUT / 'sitemap.xml').write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n',
        encoding='utf-8')
    (OUT / 'robots.txt').write_text(ROBOTS.format(base=BASE), encoding='utf-8')
    return keys


ROBOTS = '''# robots.txt for {base}
# Generated by scripts/build_site.py.
#
# Every page and every CSS, JS and image file is open to all search engines,
# because Google needs the CSS and JS to see the page the way a phone does.
# Pages that must stay out of search results (404, offline) carry
# <meta name="robots" content="noindex"> instead of a Disallow line here:
# a Disallow would stop Google from reading that noindex tag.
User-agent: *
Allow: /

Sitemap: {base}/sitemap.xml
'''


def build_redirects():
    """Permanent (301) redirects from old .html addresses to the clean URLs.

    Cloudflare's own html_handling answers /contact.html with a temporary 307. A
    _redirects rule runs before that, so search engines get a permanent 301 and
    move any old links' value to the clean address.
    """
    lines = ['# Generated by scripts/build_site.py. 301 = permanent.', '/index.html / 301', '/index / 301']
    for key, indexable in PAGES:
        if indexable and key != 'index':
            lines.append(f'/{key}.html {url(key)} 301')
    (OUT / '_redirects').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    build_home()
    build_products()
    for model in MODELS:
        build_product(model)
    build_service()
    build_filter_replacement()
    build_installation()
    build_guide()
    build_areas()
    build_telugu()
    build_about()
    build_contact()
    build_chimneys()
    build_privacy()
    build_not_found()
    build_offline()
    build_manifest()
    build_service_worker()
    keys = build_sitemap()
    build_redirects()
    print(f'Built {len(PAGES)} pages ({len(keys)} in the sitemap), manifest.webmanifest and sw.js')


if __name__ == '__main__':
    main()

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
    # OWNER TODO: add the villages and towns the shop visits for installation and repair.
    'area_served': ['Avancha'],
}

# Water purifier models. Spec values are shown only once they are filled in.
# OWNER TODO: fill in brand, purification type, tank size and a starting price.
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
    ('Home', 'index'),
    ('Water purifiers', 'products'),
    ('Chimneys', 'chimneys'),
    ('Service & repair', 'service'),
    ('About us', 'about'),
    ('Contact', 'contact'),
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


def faq():
    return ('<div class="faq-list">'
            '<details><summary>Which purifier should I choose?</summary><p>Tell us your water source, household size, and budget. We’ll discuss the available models and confirm their specifications before you decide.</p></details>'
            '<details><summary>Can I get the price before visiting?</summary><p>Yes. Use “Request price” on any product page to ask for the current price, stock, and installation details on WhatsApp.</p></details>'
            '<details><summary>Do you service existing purifiers?</summary><p>Contact us about filter replacement, leaks, low water flow, or other repair needs. Share the brand, model, and locality so we can confirm service availability and charges.</p></details>'
            '<details><summary>What warranty and installation are included?</summary><p>These depend on the model and quotation. Ask us to confirm warranty coverage, installation charges, and filter replacement costs before purchasing.</p></details>'
            '</div>')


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
        'areaServed': SHOP['area_served'],
        'knowsLanguage': ['en', 'te'],
        'contactPoint': [
            {'@type': 'ContactPoint', 'telephone': SHOP['phone'], 'contactType': 'sales',
             'availableLanguage': ['English', 'Telugu']},
            {'@type': 'ContactPoint', 'telephone': SHOP['phone2'], 'contactType': 'customer service',
             'availableLanguage': ['English', 'Telugu']},
        ],
    }
    if not SHOP['postal_code']:
        del data['address']['postalCode']
    if SHOP['google_business_url']:
        data['sameAs'] = [SHOP['google_business_url']]
    if SHOP['opening_hours']:
        data['openingHoursSpecification'] = [
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': days, 'opens': opens, 'closes': closes}
            for _label, days, opens, closes in SHOP['opening_hours']]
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


def layout(key, title, description, content, active='', extra_schema=(), indexable=True):
    page_title = f'{title} | {SHOP["name"]}'
    canonical = f'{BASE}{url(key)}'
    nav = ''.join(
        f'<a href="{url(target)}"' + (' aria-current="page"' if target == active else '') + f'>{esc(name)}</a>'
        for name, target in NAV)
    brand = f'<a class="brand" href="/" aria-label="{SHOP["name"]} home">' + logo_art(sizes='(max-width: 760px) 82px, 142px') + '</a>'
    footer_brand = (f'<a class="brand" href="/" aria-label="{SHOP["name"]} home">'
                    + logo_art(sizes='(max-width: 760px) 177px, 191px', lazy=True) + '</a>')
    schema = {'@context': 'https://schema.org', '@graph': [business_schema(), *extra_schema]}
    robots = '' if indexable else '<meta name="robots" content="noindex">'
    seo = (f'<link rel="canonical" href="{canonical}">'
           f'<meta property="og:url" content="{canonical}">') if indexable else ''
    hours = ''.join(f'<p class="footer-hours">{esc(label)}: {esc(times)}</p>' for label, times in hours_rows())
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#073e43">
<title>{esc(page_title)}</title>
<meta name="description" content="{esc(description)}">
{robots}{seo}
<meta property="og:site_name" content="{SHOP['name']}">
<meta property="og:locale" content="en_IN">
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
<a class="skip" href="#main">Skip to content</a><div class="topbar"><div class="container"><span>Local sales & service · Avancha, Telangana</span><a href="{CALL}">Call {SHOP['phone_display']}</a></div></div><header><div class="container header-inner">{brand}<nav id="main-nav" aria-label="Main navigation">{nav}</nav><a class="header-contact" href="{wa()}">WhatsApp <span aria-hidden="true">↗</span></a></div></header><main id="main">{content}</main>
<footer><div class="container footer-grid"><div>{footer_brand}<p>Water purifiers for village and town homes.<br>Call us to buy, change filters, or request a repair.</p><p lang="te">గ్రామాలు మరియు పట్టణాల్లోని ఇళ్లకు వాటర్ ప్యూరిఫైయర్ల అమ్మకాలు, ఫిల్టర్ మార్పు మరియు రిపేర్ సేవలు.</p></div><div><h2>Explore</h2><a href="{url('products')}">Water purifiers</a><a href="{url('chimneys')}">Kitchen chimneys</a><a href="{url('service')}">Service & repair</a><a href="{url('about')}">About SR Aqua</a></div><div><h2>Visit & contact</h2><p>{address_html()}</p>{hours}<a href="{CALL}">{SHOP['phone_display']}</a><a href="{CALL2}">{SHOP['phone2_display']}</a><a href="{url('contact')}">Shop details →</a><a href="{DIRECTIONS_URL}" target="_blank" rel="noopener noreferrer">Get directions ↗ · <span lang="te">దారి చూడండి</span></a></div></div><div class="footer-base"><div class="container footer-bottom"><span>© <span id="year">2026</span> {SHOP['name']}</span><a href="{url('privacy')}">Privacy</a><span>Proprietor: {SHOP['proprietor']}</span></div></div></footer>
<div class="mobile-contact"><a href="{CALL}">Call the shop</a><a href="{wa()}">Chat on WhatsApp ↗</a></div>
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
        '<h1>Clean water<br>for your home.<br><em>Help close by.</em></h1>'
        '<p class="lead">Need a water purifier for your home? See our models, ask the price, or call us for a filter change or repair in and around Avancha.</p>'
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
        f'<a href="{url("service")}?issue=Filter%20replacement"><span class="service-icon">01</span><span><strong>Filter replacement</strong><small>Ask about filters for your model</small></span><span aria-hidden="true">↗</span></a>'
        f'<a href="{url("service")}?issue=Water%20leakage"><span class="service-icon">02</span><span><strong>Repairs & troubleshooting</strong><small>Leaks, low flow, and other issues</small></span><span aria-hidden="true">↗</span></a>'
        f'<a href="{url("service")}"><span class="service-icon">03</span><span><strong>Routine maintenance</strong><small>Discuss care for your purifier</small></span><span aria-hidden="true">↗</span></a>'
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
        f'<section class="section container faq-section"><div>{eyebrow("BEFORE YOU CHOOSE")}<h2>A few helpful answers.</h2></div>{faq()}</section>')
    layout('index', 'Water purifiers & kitchen chimneys in Avancha, Thimmajipet',
           'Water purifier and kitchen chimney sales, filter change and repair in Avancha, Thimmajipet, Nagarkurnool. '
           f'Call or WhatsApp SR Aqua on {SHOP["phone_display"]} for prices, installation and service.',
           home, 'index', extra_schema=[website_schema()])


def build_products():
    products = intro('OUR COLLECTION', 'Choose your next water purifier.',
                     'Explore six models from our shop. Open a model to see its photo and request the details that matter for your home.',
                     'మా షాప్‌లోని ఆరు వాటర్ ప్యూరిఫైయర్ మోడళ్లు చూడండి. ధర కోసం వాట్సాప్ చేయండి.') + (
        '<section class="container catalogue"><div class="catalogue-toolbar"><p aria-live="polite"><span id="product-count">6</span> models</p>'
        '<label class="search-label"><span class="visually-hidden">Search purifier models</span>'
        '<input id="product-search" type="search" placeholder="Search by model or colour…"></label></div>'
        f'<div class="product-grid" id="product-grid">{"".join(card(m) for m in MODELS)}</div>'
        f'<p id="no-results" hidden>No models match your search. Try another name or <a href="{url("contact")}">ask us for help</a>.</p>'
        '<div class="info-note"><strong>Make an informed choice.</strong><p>Capacity, filtration configuration, warranty, and installation charges can vary by model. Request a current quotation before ordering.</p></div></section>'
        '<section class="container bottom-cta"><div><h2>Not sure where to start?</h2><p>Tell us your water source, household size, and budget.</p></div>'
        f'{button("Help me choose", url("contact"))}</section>')
    layout('products', 'Water purifier models in Avancha',
           'Browse Aqua ERA Silk, Postik P51, NewDrop Leo, Aqua Shine, Purala Supra, and Dolphin water purifiers at SR Aqua in Avancha. Ask for prices on WhatsApp.',
           products, 'products')


def build_product(model):
    slug, name, finish = model['slug'], model['name'], model['finish']
    specs = [(label_text, model['specs'][key]) for key, label_text in SPEC_LABELS if model['specs'].get(key)]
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
        f'<a class="text-link" href="{url("service")}?model={quote(name)}">Request service →</a></div></section>'
        f'<section class="section container"><div class="section-heading"><h2>Explore other models</h2><a class="text-link" href="{url("products")}">View collection →</a></div>'
        f'<div class="product-grid">{"".join(card(x) for x in others)}</div></section>'
        f'<dialog class="photo-dialog" aria-label="{esc(name)} enlarged photo"><button class="dialog-close" type="button" aria-label="Close photo">×</button>'
        f'<img alt="" width="750" height="1000"><p>{esc(name)}</p></dialog>')
    crumbs = breadcrumb_schema([('Home', '/'), ('Water purifiers', url('products')), (name, url(f'products/{slug}'))])
    layout(f'products/{slug}', f'{name} water purifier in Avancha',
           f'{name} water purifier ({finish.lower()} finish) at SR Aqua Water Purifiers, Avancha. '
           f'Ask for the price, specifications, warranty and installation on WhatsApp or call {SHOP["phone_display"]}.',
           content, 'products', extra_schema=[crumbs])


def build_service():
    service = intro('SERVICE & REPAIR', 'Let’s get your purifier working well.',
                    'Request help with filter replacement, water leakage, low flow, or another issue. We’ll confirm availability and charges before arranging service.',
                    'ఫిల్టర్ మార్పు, లీకేజ్, నీరు తక్కువగా రావడం వంటి సమస్యలకు మమ్మల్ని సంప్రదించండి.') + (
        '<section class="container form-layout"><div class="service-explainer"><h2>How to request service</h2><ol class="numbered-list">'
        '<li><strong>Tell us the issue</strong><p>Include your purifier model and locality if you know them.</p></li>'
        '<li><strong>Add a photo in WhatsApp</strong><p>A photo of the purifier and the problem can help us understand your request.</p></li>'
        '<li><strong>Confirm the visit</strong><p>Our team will discuss availability, charges, and any required parts.</p></li></ol>'
        f'<div class="call-card"><span>Prefer to speak with us?</span><a href="{CALL}">{SHOP["phone_display"]} ↗</a><p lang="te">సర్వీస్ కోసం మమ్మల్ని సంప్రదించండి</p></div></div>'
        f'{contact_form(True)}</section>'
        f'<section class="section container faq-section"><div>{eyebrow("SERVICE QUESTIONS")}<h2>Know what to expect.</h2></div>{faq()}</section>')
    layout('service', 'Water purifier service & repair in Avancha',
           'Request purifier filter replacement, repair, or maintenance from SR Aqua in Avancha, Thimmajipet. Confirm availability and charges on WhatsApp.',
           service, 'service')


def build_about():
    banner = ('<section class="container banner-figure"><figure>'
              '<img src="/assets/shop-banner-1200.webp" srcset="/assets/shop-banner-800.webp 800w, /assets/shop-banner-1200.webp 1200w" '
              'sizes="(max-width: 1240px) calc(100vw - 36px), 1200px" width="1200" height="375" loading="lazy" decoding="async" '
              'alt="SR Aqua Water Purifiers banner: all types of water purifiers and chimneys, sales and service. Proprietor Gangula Ravinder Reddy, '
              'cell 9397886776 and 9848687801, Avancha, Thimmajipet, Nagarkurnool.">'
              '<figcaption>Our shop banner: water purifiers and chimneys, sales and service.</figcaption></figure></section>')
    about = intro('ABOUT SR AQUA', 'A local shop you can call or visit.',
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
    layout('about', 'About our Avancha shop',
           f'Meet SR Aqua Water Purifiers and proprietor {SHOP["proprietor"]}. Water purifier and kitchen chimney sales and service in Avancha, Thimmajipet, Nagarkurnool.',
           about, 'about')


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
    contact = intro('VISIT & CONTACT', 'Talk to SR Aqua.', 'Ask about a model, get a quotation, or plan a visit to our shop.') + (
        f'<section class="container form-layout"><div class="shop-details"><h2>{SHOP["name"]}</h2><p lang="te">{SHOP["name_te"]}</p><dl>'
        f'<dt>Find us</dt><dd>{address_html()}<p lang="te">అవంచ గ్రామం, తిమ్మాజిపేట మండలం,<br>నాగర్‌కర్నూల్ జిల్లా, తెలంగాణ</p></dd>'
        f'<dt>Call or WhatsApp</dt><dd><a href="{CALL}">{SHOP["phone_display"]}</a></dd>'
        f'<dt>Additional contact</dt><dd><a href="{CALL2}">{SHOP["phone2_display"]}</a></dd>'
        f'<dt>Proprietor</dt><dd>{SHOP["proprietor"]}</dd>{hours}</dl>{hours_button}'
        f'<a class="area-map text-link" href="{DIRECTIONS_URL}" target="_blank" rel="noopener noreferrer">Get directions to our shop ↗<br><span lang="te">మా దుకాణానికి దారి చూడండి ↗</span></a>'
        f'<a class="area-map text-link" href="{MAP_URL}" target="_blank" rel="noopener noreferrer">See the shop on Google Maps ↗</a>'
        f'</div>{contact_form()}</section>')
    layout('contact', 'Contact & shop details',
           f'Call SR Aqua on {SHOP["phone"][3:]} or {SHOP["phone2"][3:]}. Shop in Avancha, Thimmajipet, Nagarkurnool. Enquire about products, service, and visiting hours.',
           contact, 'contact')


def build_chimneys():
    chimney_url = wa_text('Hello SR Aqua Water Purifiers! I am interested in a kitchen chimney. Please share available models, pricing, and installation details.')
    chimneys = intro('KITCHEN CHIMNEYS', 'Chimney sales & service.',
                     'Speak with our shop about a new kitchen chimney or service for your existing appliance.',
                     'కొత్త కిచెన్ చిమ్నీ లేదా చిమ్నీ రిపేర్ కోసం మమ్మల్ని సంప్రదించండి.') + (
        '<section class="container chimney-grid"><article><span class="large-number">01</span><h2>Looking for a new chimney?</h2>'
        '<p>Share your kitchen layout, preferred size, and budget. We’ll discuss available options and installation details.</p>'
        f'{button("Enquire about chimneys", chimney_url)}</article>'
        '<article><span class="large-number">02</span><h2>Need chimney service?</h2>'
        '<p>Tell us the brand, model, and issue. Add a photo on WhatsApp so we can discuss the next step.</p>'
        f'{button("Request chimney service", url("service") + "?issue=Kitchen%20chimney%20service%20%2F%20repair", True)}</article></section>'
        '<section class="container chimney-checklist"><h2>Helpful details to send us</h2><ul>'
        '<li>The width of your stove or hob, and how many burners it has</li>'
        '<li>A photo of the wall where the chimney will go</li>'
        '<li>For service: the chimney brand, model, and what is wrong</li></ul></section>'
        '<div class="container info-note"><p>Contact the shop for current models, specifications, prices, and service availability.</p></div>')
    layout('chimneys', 'Kitchen chimney sales & service in Avancha',
           'Ask SR Aqua in Avancha, Thimmajipet about kitchen chimney models, prices, installation, and repair services.',
           chimneys, 'chimneys')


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
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n', encoding='utf-8')
    return keys


def main():
    build_home()
    build_products()
    for model in MODELS:
        build_product(model)
    build_service()
    build_about()
    build_contact()
    build_chimneys()
    build_privacy()
    build_not_found()
    build_offline()
    build_manifest()
    build_service_worker()
    keys = build_sitemap()
    print(f'Built {len(PAGES)} pages ({len(keys)} in the sitemap), manifest.webmanifest and sw.js')


if __name__ == '__main__':
    main()

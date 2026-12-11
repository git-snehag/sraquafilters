"""Build the SR Aqua Water Purifiers website into dist/.

    python3 scripts/build_site.py && python3 scripts/check_site.py

Every shop fact lives in SHOP and MODELS below. The pages, the Google structured
data, the WhatsApp links, the web-app manifest, the offline page, the service
worker and the sitemap are all generated from them.

Edited by hand (not generated): dist/style.css, dist/app.js, dist/config.js,
dist/_headers, and the images in dist/assets/ (see scripts/make_images.py and
scripts/make_water_marks.py).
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
    # Confirmed by the owner's side, December 2026.
    'opening_hours': [('Monday to Saturday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'], '09:00', '20:00'),
                      ('Sunday', ['Sunday'], '10:00', '14:00')],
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

# Kitchen chimneys. OWNER TODO: the chimney brands the shop sells, for example ['Brand A', 'Brand B'].
# Until this is filled in, the chimney pages ask customers what is in stock instead of naming brands.
CHIMNEY_BRANDS = []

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
     'Yes. Tap “Ask price” on any model to ask for the current price, stock and installation details on WhatsApp, or call the shop.'),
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
# The chimney questions are split by page (buying here; installation, cleaning, repair and the buying guide
# further down). A question appears on one page only: check_site.py fails on a repeat.
FAQ_CHIMNEY = [
    ('Can I get a chimney price on WhatsApp?',
     'Yes. Send your stove’s width, a photo of the wall above it and your budget. '
     'We will reply with suitable chimneys, their prices and the installation details.'),
    ('Which chimney brands do you sell?',
     (f'We usually have {", ".join(CHIMNEY_BRANDS)}. ' if CHIMNEY_BRANDS else '')
     + 'Ask us what is in stock. We will tell you the models we can supply, with their price and warranty.'),
    ('Do you install, clean and repair chimneys?',
     'Yes. We sell, install, clean and repair kitchen chimneys. Tell us the brand, model and what you need, '
     'and we will confirm the charges before any visit.'),
]

CALL = f"tel:{SHOP['phone']}"
CALL2 = f"tel:{SHOP['phone2']}"
LAT_LNG = f"{SHOP['latitude']}%2C{SHOP['longitude']}"
MAP_URL = SHOP['google_business_url'] or f'https://www.google.com/maps/search/?api=1&query={LAT_LNG}'
DIRECTIONS_URL = f'https://www.google.com/maps/dir/?api=1&destination={LAT_LNG}'
SHARE_IMAGE = '/assets/sr-aqua-share-1200x630.jpg'
LOGO_SRC = '/assets/sr-aqua-logo-v19'
LOGO_MARK = '/assets/sr-aqua-mark-v1-100.webp'  # the droplet alone, for the page header
THEME_COLOR = '#ffffff'  # browser bar colour, matches the white page header
OFFLINE_PRECACHE_IMAGES = [LOGO_MARK]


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


TARGET_BLANK = 'target="_blank" rel="noopener noreferrer"'
# Lets a customer forward the shop's details to a friend or family group. wa.me
# with no number opens WhatsApp's own contact picker, so nothing is sent to the shop.
SHARE_WA = 'https://wa.me/?text=' + quote(
    f"{SHOP['name']}, {SHOP['village']}: water purifier and kitchen chimney sales, filter change and repair. "
    f"Call or WhatsApp {SHOP['phone_display']}. {BASE}/\n"
    f"{SHOP['name_te']}: వాటర్ ఫిల్టర్లు, చిమ్నీలు అమ్మకం, రిపేర్. కాల్ / వాట్సాప్ {SHOP['phone_display']}.")
CHIMNEY_WA = wa_text('Hello SR Aqua Water Purifiers! I am interested in a kitchen chimney. '
                     'Please share available models, pricing, and installation details.')
HOURS_WA = wa_text('Hello SR Aqua Water Purifiers! I would like to visit your shop. Please share your opening hours.')
TE_WA = wa_text('నమస్కారం ఎస్.ఆర్ ఆక్వా! నాకు వాటర్ ప్యూరిఫైయర్ గురించి వివరాలు కావాలి.')

# Line icons, drawn once per page and reused with <use href="#i-name">.
ICONS = {
    'phone': '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    'chat': '<path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8v.5z"/><path d="M8.5 10.5c.5 2 2.4 3.9 4.5 4.6l1.2-1.2 2 .8"/>',
    'pin': '<path d="M20 10c0 6.2-8 12-8 12s-8-5.8-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    'drop': '<path d="M12 2.7l5.7 5.6a8 8 0 1 1-11.3 0z"/><path d="M9 14a3 3 0 0 0 3 3"/>',
    'filter': '<rect x="7" y="4" width="10" height="17" rx="3"/><path d="M10 4V2h4v2M7 9h10M7 16h10"/>',
    'wrench': '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9l-3.8 3.8z"/>',
    'hood': '<path d="M10 2.5h4V9h-4zM6 9h12l3.5 6.5h-19zM8 19h8M12 19v2"/>',
    'home': '<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v10h13V10"/><path d="M10 20v-5h4v5"/>',
    'book': '<path d="M2 5h6a4 4 0 0 1 4 4v12a3 3 0 0 0-3-3H2z"/><path d="M22 5h-6a4 4 0 0 0-4 4v12a3 3 0 0 1 3-3h7z"/>',
    'map': '<path d="M1 6v16l7-4 8 4 7-4V2l-7 4-8-4-7 4z"/><path d="M8 2v16M16 6v16"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'clock': '<circle cx="12" cy="12" r="9.5"/><path d="M12 7v5l3.5 2"/>',
    'nav': '<path d="M3 11l19-9-9 19-2-8-8-2z"/>',
    'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
    'tag': '<path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8z"/><circle cx="7" cy="7" r="1.5"/>',
    'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'expand': '<path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/>',
}
SPRITE = ('<svg class="visually-hidden" width="0" height="0" aria-hidden="true" focusable="false"><defs>'
          + ''.join(f'<symbol id="i-{name}" viewBox="0 0 24 24">{paths}</symbol>' for name, paths in ICONS.items())
          + '</defs></svg>')

# The icon shown on a link card, by page.
LINK_ICONS = {'/water-filter-replacement': 'filter', '/service': 'wrench', '/water-purifier-installation': 'home',
              '/choose-water-purifier': 'book', '/chimneys': 'hood', '/service-areas': 'map', '/products': 'drop',
              '/contact': 'phone', '/about': 'user', '/kitchen-chimney-installation': 'home',
              '/kitchen-chimney-cleaning': 'filter', '/kitchen-chimney-repair': 'wrench', '/choose-kitchen-chimney': 'book'}

# Colour dot shown next to each model's finish (classes in style.css). A model without one shows no dot.
SWATCH = {'aqua-era-silk': 'champagne', 'postik-p51': 'blue', 'newdrop-leo': 'dark',
          'aqua-shine': 'copper', 'purala-supra': 'plum', 'dolphin': 'lavender'}

# The three purifiers standing in the home page's opening picture.
HERO_MODELS = ['aqua-era-silk', 'postik-p51', 'aqua-shine']


def ic(name, cls='icon'):
    return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="#i-{name}"/></svg>'


def arrow():
    return ic('arrow', 'icon arrow')


def btn(label, href, style='primary', icon='', extra=''):
    """A large button link. style: primary (teal), wa (WhatsApp green) or line (white with a border)."""
    return (f'<a class="btn btn-{style}" href="{esc(href)}"{" " + extra if extra else ""}>'
            f'{ic(icon) if icon else ""}{label}</a>')


def btn_row(*buttons):
    return '<div class="btn-row">' + ''.join(buttons) + '</div>'


def price_text(model):
    price = model['specs'].get('price_from')
    return f'From ₹{price:,}' if price else 'Price on request'


def product_img(slug, name, loading='lazy', sizes='(max-width: 600px) 46vw, 250px', priority=False):
    src = f'/assets/products/{slug}-clean'
    extra = ' fetchpriority="high"' if priority else ''
    return (f'<img src="{src}.webp" srcset="{src}-400.webp 400w, {src}.webp 750w" sizes="{sizes}" '
            f'alt="{esc(name)} water purifier" width="750" height="1000" loading="{loading}" decoding="async"{extra}>')


def swatch(model):
    name = SWATCH.get(model['slug'])
    return f'<span class="swatch sw-{name}" aria-hidden="true"></span>' if name else ''


def card(model, sizes='(max-width: 600px) 46vw, 250px'):
    slug, name = model['slug'], model['name']
    href = url(f'products/{slug}')
    return (f'<article class="card"><a class="photo" href="{href}">{product_img(slug, name, sizes=sizes)}</a>'
            f'<div class="body"><h3><a href="{href}">{esc(name)}</a></h3>'
            f'<p class="finish">{swatch(model)}{esc(model["finish"])}</p><p class="price">{price_text(model)}</p>'
            f'<a class="btn btn-wa" href="{esc(wa(name))}">{ic("chat")}Ask price<span class="visually-hidden"> of {esc(name)}</span></a>'
            f'<a class="details" href="{href}">See details<span class="visually-hidden"> of {esc(name)}</span></a></div></article>')


def section_head(heading, te='', more='', sub=''):
    te_html = f'<p class="te" lang="te">{te}</p>' if te else ''
    sub_html = f'<p class="sub">{sub}</p>' if sub else ''
    return f'<div class="section-head"><div><h2>{heading}</h2>{te_html}{sub_html}</div>{more}</div>'


def faq(items):
    return '<div class="faq">' + ''.join(
        f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in items) + '</div>'


def faq_section(heading, items, te=''):
    return f'<section class="section"><div class="wrap faq-grid">{section_head(heading, te)}{faq(items)}</div></section>'


def breadcrumbs(items):
    """Visible breadcrumb trail. items: [(name, path), ...], last item is the current page."""
    *parents, (current, _path) = items
    links = ''.join(f'<a href="{path}">{esc(name)}</a><span aria-hidden="true">/</span>' for name, path in parents)
    return f'<nav class="crumbs" aria-label="Breadcrumb">{links}<span aria-current="page">{esc(current)}</span></nav>'


def page_top(h1, lead='', te='', crumbs=None, chips=(), actions=''):
    """The pale water-coloured band that opens every inner page, with its one h1."""
    marks = ('<span class="bubble-zone" aria-hidden="true"><span class="bubbles"></span></span>'
             '<span class="corner" aria-hidden="true"></span>') if crumbs else ''
    lead_html = f'<p class="lead">{lead}</p>' if lead else ''
    te_html = f'<p class="te" lang="te">{te}</p>' if te else ''
    chip_html = ('<div class="chips">' + ''.join(f'<span class="chip">{ic(icon)}{esc(text)}</span>' for icon, text in chips)
                 + '</div>') if chips else ''
    return (f'<section class="page-top{"" if crumbs else " plain"}">{marks}<div class="wrap">'
            f'{breadcrumbs(crumbs) if crumbs else ""}<h1>{h1}</h1>{lead_html}{te_html}{chip_html}{actions}</div></section>')


def cross(name, href, note, icon=None):
    icon = icon or LINK_ICONS.get(href.split('?')[0], 'arrow')
    return (f'<a class="cross" href="{esc(href)}"><span class="ic">{ic(icon)}</span>'
            f'<span class="txt"><b>{esc(name)}</b><small>{esc(note)}</small></span>{arrow()}</a>')


def related(links, heading='Related pages', te='', band=False):
    """Link cards to related pages, for visitors and for internal linking."""
    cards = ''.join(cross(name, href, note) for name, href, note in links)
    return (f'<section class="section{" band-white" if band else ""}"><div class="wrap">{section_head(heading, te)}'
            f'<div class="cross-grid">{cards}</div></div></section>')


def side_card(whatsapp, note):
    """Call and WhatsApp card beside the reading text on wide screens (phones have the fixed bar instead)."""
    return (f'<aside class="side-card" aria-label="Contact the shop"><p class="side-title">Talk to the shop</p><p>{note}</p>'
            f'{btn("Call " + SHOP["phone_display"], CALL, "primary", "phone")}{btn("WhatsApp us", whatsapp, "wa", "chat")}'
            f'<p lang="te">కాల్ లేదా వాట్సాప్ చేయండి.</p></aside>')


def phone_rows():
    return (f'<div class="phone-rows"><a class="phone-row" href="{CALL}">{ic("phone")}<span>{SHOP["phone_display"]}'
            f'<small>Call and WhatsApp</small></span>{arrow()}</a>'
            f'<a class="phone-row" href="{CALL2}">{ic("phone")}<span>{SHOP["phone2_display"]}'
            f'<small>Second number</small></span>{arrow()}</a></div>')


BANNER_ALT = ('SR Aqua Water Purifiers banner: all types of water purifiers and chimneys, sales and service. '
              'Proprietor Gangula Ravinder Reddy, cell 9397886776 and 9848687801, Avancha, Thimmajipet, Nagarkurnool.')


def visit_block():
    """Shop banner, address, hours (or a call-first hint until hours are known) and directions."""
    rows = hours_rows()
    if rows:
        hours = '<ul class="hours-list">' + ''.join(
            f'<li><span>{esc(day)}</span> <span>{esc(times)}</span></li>' for day, times in rows) + '</ul>'
        ask = ''
    else:
        hours = (f'<p class="hint">{ic("clock")}<span>Please call before you visit to confirm the shop is open. '
                 'Look for this banner at the shop.</span></p>')
        ask = btn('Ask opening hours', HOURS_WA, 'line', 'clock')
    return (section_head('Visit our shop', 'మా షాప్‌కి రండి')
            + '<div class="visit"><img src="/assets/shop-banner-1200.webp" '
              'srcset="/assets/shop-banner-800.webp 800w, /assets/shop-banner-1200.webp 1200w" '
              f'sizes="(max-width: 900px) 100vw, 600px" width="1200" height="375" loading="lazy" decoding="async" alt="{esc(BANNER_ALT)}">'
            + f'<div class="in"><address class="addr">{address_html()}'
              '<span lang="te">అవంచ గ్రామం, తిమ్మాజిపేట మండలం, నాగర్‌కర్నూల్ జిల్లా, తెలంగాణ</span></address>'
            + f'{hours}<div class="visit-actions">{btn("Get directions", DIRECTIONS_URL, "primary", "nav", TARGET_BLANK)}{ask}</div>'
            + f'<p class="visit-links"><a href="{MAP_URL}" {TARGET_BLANK}>See the shop on Google Maps</a>'
              f'<a href="{url("service-areas")}">Areas we serve</a></p></div></div>')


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
        'description': ('Water purifier and kitchen chimney sales, installation, filter replacement, cleaning and repair '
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
    ('chimneys', 'Kitchen chimney sales', 'Kitchen chimney sales'),
    ('kitchen-chimney-installation', 'Kitchen chimney installation', 'Kitchen chimney installation'),
    ('kitchen-chimney-cleaning', 'Kitchen chimney cleaning and service', 'Kitchen chimney cleaning'),
    ('kitchen-chimney-repair', 'Kitchen chimney repair', 'Kitchen chimney repair'),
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


# Words used by the shared header, footer and the fixed Call / WhatsApp bar, by page language.
UI = {
    'en': {'skip': 'Skip to content', 'menu': 'Menu', 'call_now': 'Call now', 'whatsapp': 'WhatsApp',
           'other_lang': ('తెలుగు', url('te'), 'te'), 'home': url('index')},
    'te': {'skip': 'కంటెంట్‌కు వెళ్ళండి', 'menu': 'మెనూ', 'call_now': 'కాల్ చేయండి', 'whatsapp': 'వాట్సాప్',
           'other_lang': ('English', url('index'), 'en'), 'home': url('te')},
}


HOURS_TE = {'Monday to Saturday': 'సోమవారం నుండి శనివారం', 'Sunday': 'ఆదివారం'}


def footer_html(te=False, active=''):
    """The footer on every page: shop, links in three groups, phones, visit and hours. Telugu on the Telugu page."""
    def link(target, text, attrs=''):
        cur = ' aria-current="page"' if target == active else ''
        return f'<a href="{url(target)}"{cur}{attrs}>{esc(text)}</a>'

    def group(title, label, links):
        return f'<div><h2>{esc(title)}</h2><nav aria-label="{esc(label)}">{"".join(links)}</nav></div>'

    rows = hours_rows()
    if te:
        hours = ''.join(f'<p class="foot-hours"><span>{esc(HOURS_TE.get(lbl, lbl))}</span><b lang="en">{esc(t)}</b></p>' for lbl, t in rows)
        hours = f'<h2>పని వేళలు</h2>{hours}' if hours else ''
        pin = f' {SHOP["postal_code"]}' if SHOP['postal_code'] else ''
        return f'''<footer class="site-footer"><div class="wrap">
<div class="foot">
<div><p class="name">{SHOP['name_te']}</p><p lang="en">{SHOP['name']}</p>
<p>వాటర్ ప్యూరిఫైయర్లు, కిచెన్ చిమ్నీలు: అవంచ మరియు చుట్టుపక్కల గ్రామాల ఇళ్లకు అమ్మకం, ఇన్‌స్టాలేషన్, ఫిల్టర్ మార్పు, రిపేర్.</p>
<p>అన్ని రకముల వాటర్ ఫిల్టర్లు, చిమ్నీలు అమ్మబడును, రిపేర్ చేయబడును.</p></div>
<div class="foot-links">
{group('వాటర్ ప్యూరిఫైయర్లు', 'వాటర్ ప్యూరిఫైయర్లు', [link('products', 'అన్ని మోడల్స్'), link('service', 'రిపేర్ & ఆర్‌ఓ సర్వీస్'), link('water-filter-replacement', 'ఫిల్టర్ & మెంబ్రేన్ మార్పు'), link('water-purifier-installation', 'ఇన్‌స్టాలేషన్'), link('choose-water-purifier', 'ఆర్‌ఓ, యూవీ లేదా యూఎఫ్? గైడ్')])}
{group('కిచెన్ చిమ్నీలు', 'కిచెన్ చిమ్నీలు', [link('chimneys', 'చిమ్నీ షాప్'), link('kitchen-chimney-installation', 'ఇన్‌స్టాలేషన్'), link('kitchen-chimney-cleaning', 'క్లీనింగ్ & సర్వీస్'), link('kitchen-chimney-repair', 'రిపేర్'), link('choose-kitchen-chimney', 'కొనుగోలు గైడ్')])}
{group('ఎస్.ఆర్ ఆక్వా', 'ఎస్.ఆర్ ఆక్వా గురించి', [link('about', 'మా గురించి'), link('service-areas', 'మేము సేవలందించే ప్రాంతాలు'), link('contact', 'సంప్రదింపు & షాప్ వివరాలు'), link('index', 'Read in English', ' lang="en" hreflang="en"')])}
</div>
<div><h2>కాల్ లేదా వాట్సాప్</h2><nav aria-label="ఫోన్ నంబర్లు"><a href="{CALL}">{SHOP['phone_display']} <small>కాల్ & వాట్సాప్</small></a><a href="{CALL2}">{SHOP['phone2_display']} <small>రెండవ నంబర్</small></a><a href="{esc(TE_WA)}">వాట్సాప్‌లో మాట్లాడండి</a><a href="{SHARE_WA}">మా నంబర్‌ను స్నేహితులకు పంపండి</a></nav></div>
<div><h2>షాప్‌కి రండి</h2><p>అవంచ గ్రామం, తిమ్మాజిపేట మండలం<br>నాగర్‌కర్నూల్ జిల్లా, తెలంగాణ{pin}</p><nav aria-label="దారి"><a href="{DIRECTIONS_URL}" {TARGET_BLANK}>దారి చూడండి · <span lang="en">Get directions</span></a></nav>{hours}</div>
</div>
<div class="foot-base"><span>© <span id="year">2026</span> {SHOP['name_te']}</span><span>యజమాని: {SHOP['proprietor_te']}</span><a href="{url('privacy')}">ప్రైవసీ <span lang="en">(Privacy)</span></a></div>
</div></footer>'''
    hours = ''.join(f'<p class="foot-hours"><span>{esc(lbl)}</span><b>{esc(t)}</b></p>' for lbl, t in rows)
    hours = f'<h2>Opening hours</h2>{hours}' if hours else ''
    return f'''<footer class="site-footer" lang="en"><div class="wrap">
<div class="foot">
<div><p class="name">{SHOP['name']}</p><p lang="te">{SHOP['name_te']}</p>
<p>Water purifiers and kitchen chimneys: sales, installation, filter change and repair for homes in Avancha and nearby villages.</p>
<p lang="te">అన్ని రకముల వాటర్ ఫిల్టర్లు, చిమ్నీలు అమ్మబడును, రిపేర్ చేయబడును.</p></div>
<div class="foot-links">
{group('Water purifiers', 'Water purifiers', [link('products', 'All purifier models'), link('service', 'Repair & RO service'), link('water-filter-replacement', 'Filter & membrane change'), link('water-purifier-installation', 'Installation'), link('choose-water-purifier', 'RO, UV or UF? Guide')])}
{group('Kitchen chimneys', 'Kitchen chimneys', [link('chimneys', 'Chimney shop'), link('kitchen-chimney-installation', 'Installation'), link('kitchen-chimney-cleaning', 'Cleaning & service'), link('kitchen-chimney-repair', 'Repair'), link('choose-kitchen-chimney', 'Buying guide')])}
{group('SR Aqua', 'About SR Aqua', [link('about', 'About us'), link('service-areas', 'Areas we serve'), link('contact', 'Contact & shop details'), link('te', 'తెలుగులో చదవండి', ' lang="te" hreflang="te"')])}
</div>
<div><h2>Call or WhatsApp</h2><nav aria-label="Phone numbers"><a href="{CALL}">{SHOP['phone_display']} <small>call and WhatsApp</small></a><a href="{CALL2}">{SHOP['phone2_display']} <small>second number</small></a><a href="{wa()}">Chat on WhatsApp</a><a href="{SHARE_WA}">Send our number to a friend</a></nav></div>
<div><h2>Visit the shop</h2><p>{address_html()}</p><nav aria-label="Directions"><a href="{DIRECTIONS_URL}" {TARGET_BLANK}>Get directions · <span lang="te">దారి చూడండి</span></a></nav>{hours}</div>
</div>
<div class="foot-base"><span>© <span id="year">2026</span> {SHOP['name']}</span><span>Proprietor: {SHOP['proprietor']}</span><a href="{url('privacy')}">Privacy</a></div>
</div></footer>'''


def layout(key, title, description, content, active='', extra_schema=(), indexable=True, lang='en'):
    page_title = full_title(title)
    canonical = f'{BASE}{url(key)}'
    te = lang == 'te'
    ui = UI[lang]
    other_name, other_href, other_lang = ui['other_lang']

    def href(target):
        return ui['home'] if target == 'index' else url(target)

    def current(target):
        return ' aria-current="page"' if target == active else ''

    # Phones: a Menu button (every page, both languages). Wide screens: the same pages in a row.
    menu = ''.join(
        f'<a href="{href(target)}"{current(target)}>{esc(name_te)} <span lang="en">{esc(name)}</span></a>' if te else
        f'<a href="{href(target)}"{current(target)}>{esc(name)} <span lang="te">{esc(name_te)}</span></a>'
        for name, target, name_te in NAV)
    desk = ''.join(f'<a href="{href(target)}"{current(target)}>{esc(name_te if te else name)}</a>'
                   for name, target, name_te in NAV if target != 'index')
    whatsapp = TE_WA if te else wa()
    schema = {'@context': 'https://schema.org', '@graph': [business_schema(), *extra_schema]}
    robots = '' if indexable else '<meta name="robots" content="noindex">'
    seo = (f'<link rel="canonical" href="{canonical}">{hreflang_links(key)}'
           f'<meta property="og:url" content="{canonical}">') if indexable else ''
    page = f'''<!doctype html>
<html lang="{'te' if te else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="{THEME_COLOR}">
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
{SPRITE}
<a class="skip" href="#main">{ui['skip']}</a>
<header class="site-header"><div class="wrap header-row">
<a class="brand" href="{ui['home']}" lang="en"><img src="{LOGO_MARK}" alt="" width="100" height="140"><span><b>SR Aqua</b><small>Water Purifiers</small></span></a>
<nav class="desk-nav" aria-label="Main">{desk}</nav>
<a class="lang" href="{other_href}" lang="{other_lang}" hreflang="{other_lang}">{other_name}</a>
<a class="btn btn-primary header-call" href="{CALL}">{ic('phone')}{SHOP['phone_display']}</a>
<details class="menu"><summary>{ic('menu')}{ui['menu']}</summary><nav aria-label="Main">{menu}</nav></details>
</div></header>
<main id="main">{content}</main>
{footer_html(te, key)}
<nav class="actionbar" aria-label="{'త్వరిత సంప్రదింపు' if te else 'Quick contact'}"><a class="btn btn-primary" href="{CALL}">{ic('phone')}{ui['call_now']}</a><a class="btn btn-wa" href="{esc(whatsapp)}">{ic('chat')}{ui['whatsapp']}</a></nav>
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
    return f'<span class="label-line"><span class="label-text">{english}{opt}</span> <span class="te-l" lang="te">{telugu}</span></span>'


def options(choices, kind='', show_te=True, selected=None):
    """<option>s that show English and Telugu; data-te is the Telugu sent when the customer writes in Telugu."""
    data_kind = f' data-kind="{kind}"' if kind else ''
    return ''.join(f'<option value="{esc(value)}" data-te="{esc(te)}"{data_kind}{" selected" if value == selected else ""}>'
                   f'{esc(value)}{" · " + esc(te) if show_te and te != value else ""}</option>'
                   for value, te in choices)


def form_buttons():
    return ('<div class="form-buttons">'
            f'<button class="btn btn-wa" type="submit" name="language" value="en">{ic("chat")}Send on WhatsApp</button>'
            '<button class="btn btn-line" type="submit" name="language" value="te" lang="te">తెలుగులో వాట్సాప్ సందేశం పంపండి</button>'
            '</div>')


def contact_form(service=False, issue=None):
    """The service pages ask only about service (issue: the choice picked at first). The contact page has one
    list for buying and for service: picking a service choice turns the message into a service request (see dist/app.js)."""
    if service:
        choose = (f'<label>{label("Service required", "ఏ సర్వీస్ కావాలి?")}'
                  f'<select name="issue">{options(SERVICE_CHOICES, selected=issue)}</select></label>'
                  f'<label>{label("Purifier / appliance model", "బ్రాండ్ / మోడల్", True)}'
                  '<input name="model" maxlength="150" placeholder="Brand and model, if known"></label>')
        question, placeholder = label('Describe the issue', 'సమస్య ఏమిటి?', True), 'Tell us what is happening'
        heading = 'Tell us what needs attention'
    else:
        choose = (f'<label>{label("What do you need?", "మీకు ఏం కావాలి?")}<select name="interest">'
                  f'<optgroup label="{esc("Buying · కొనుగోలు")}">{options(ENQUIRY_CHOICES, "enquiry")}</optgroup>'
                  f'<optgroup label="{esc("Service & repair · సర్వీస్ & రిపేర్")}">{options(SERVICE_CHOICES, "repair")}</optgroup>'
                  '</select></label>')
        question, placeholder = label('Anything else?', 'ఇంకేమైనా అడగాలా?', True), 'Your water source, budget, or the problem'
        heading = 'Send us a message'
    return (f'<div class="form-card"><h2>{heading}</h2>'
            '<p class="form-intro">Fill in what you know. It opens WhatsApp with your message ready to send. '
            '<span lang="te">మీ సందేశం వాట్సాప్‌లో పంపండి.</span></p>'
            f'<form data-contact-form="{"repair" if service else "enquiry"}">'
            '<div class="two">'
            f'<label>{label("Your name", "మీ పేరు", True)}<input name="name" autocomplete="name" maxlength="100" placeholder="Your name"></label>'
            f'<label>{label("Village / locality", "గ్రామం / ప్రాంతం", True)}<input name="locality" autocomplete="address-level3" maxlength="150" placeholder="Your village or area"></label>'
            '</div>'
            f'{choose}'
            f'<label>{question}<textarea name="details" rows="3" maxlength="1200" placeholder="{placeholder}"></textarea></label>'
            f'{form_buttons()}'
            f'<p class="form-note">Opens a message for you to review and send. Your details are not submitted to this website. <a href="{url("privacy")}">Privacy</a></p>'
            '<p class="form-status" role="status"></p></form></div>')


# "Not sure which one?" on the purifiers page: two quick questions, sent to the shop on WhatsApp.
WATER_SOURCES = [('Borewell', 'బోరు నీరు'), ('Mission Bhagiratha / tap', 'మిషన్ భగీరథ / నల్లా నీరు'),
                 ('Tanker', 'ట్యాంకర్ నీరు'), ('Not sure', 'తెలియదు')]
HOUSEHOLD = [('1 to 3', '1 నుండి 3'), ('4 to 6', '4 నుండి 6'), ('7 or more', '7 లేదా ఎక్కువ')]


def helper_form():
    interest, interest_te = ENQUIRY_CHOICES[0]
    return ('<form class="helper" data-contact-form="enquiry"><h2>Not sure which one?</h2>'
            '<p class="form-intro">Tell us about your water and your home. We’ll suggest models and send prices on WhatsApp.</p>'
            f'<input type="hidden" name="interest" value="{esc(interest)}" data-te="{esc(interest_te)}">'
            f'<label>{label("Water source", "నీటి వనరు")}<select name="source">{options(WATER_SOURCES)}</select></label>'
            f'<label>{label("People at home", "ఇంట్లో ఎంతమంది")}<select name="people">{options(HOUSEHOLD, show_te=False)}</select></label>'
            f'<button class="btn btn-wa" type="submit" name="language" value="en">{ic("chat")}Get suggestions</button>'
            '<button class="btn btn-line" type="submit" name="language" value="te" lang="te">తెలుగులో పంపండి</button>'
            '<p class="form-status" role="status"></p></form>')


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def open_now(te=False):
    """Opening hours under the hero buttons. app.js swaps in 'Open now' or 'Closed now' using India time."""
    if not SHOP['opening_hours']:
        return ''
    day_index = {d: i for i, d in enumerate(['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'])}
    data = [[day_index[d], opens, closes] for _label, days, opens, closes in SHOP['opening_hours'] for d in days]
    text = ' · '.join(f'{label} {times}' for label, times in hours_rows())
    return (f'<p class="open-now" data-hours="{esc(json.dumps(data))}" data-lang="{"te" if te else "en"}"'
            f'{" lang=\"en\"" if te else ""}>{ic("clock")}<span>{esc(text)}</span></p>')


def hero(te=False):
    """The home page's opening: who and where, Call and WhatsApp, and three real purifiers from the shop."""
    shelf_models = [m for m in MODELS if m['slug'] in HERO_MODELS] or MODELS[:3]
    lang_en = ' lang="en"' if te else ''
    shelf = ''.join(
        f'<a href="{url("products/" + m["slug"])}"{lang_en}>'
        f'{product_img(m["slug"], m["name"], "eager", "(max-width: 900px) 30vw, 180px")}<span>{esc(m["name"])}</span></a>'
        for m in shelf_models)
    if te:
        place = 'అవంచ, తిమ్మాజిపేట, నాగర్‌కర్నూల్'
        h1 = 'వాటర్ ప్యూరిఫైయర్ అమ్మకాలు, ఆర్‌ఓ సర్వీస్ & రిపేర్.'
        lead = (f'{SHOP["name_te"]}: అవంచ గ్రామం, తిమ్మాజిపేట మండలం, నాగర్‌కర్నూల్ జిల్లా. కొత్త వాటర్ ప్యూరిఫైయర్, ఫిల్టర్ మార్పు, '
                'రిపేర్ మరియు కిచెన్ చిమ్నీల కోసం కాల్ లేదా వాట్సాప్ చేయండి.')
        second = ''
        call, chat, chat_note, whatsapp = 'కాల్ చేయండి', 'వాట్సాప్', 'ధర అడగండి', TE_WA
        points = ['వాట్సాప్‌లో ధర అడగండి', 'ఫిల్టర్ మార్పు & రిపేర్', 'ఇంటి వద్ద ఇన్‌స్టాలేషన్', 'తెలుగు & ఇంగ్లీష్'] 
    else:
        place = 'Avancha, Thimmajipet, Nagarkurnool'
        h1 = 'Water purifiers and kitchen chimneys in Avancha'
        lead = (f'Sales, installation, filter change and repair. Call or WhatsApp {SHOP["proprietor"]} '
                'at the shop.')
        points = ['Ask prices on WhatsApp', 'Filter change & RO repair', 'Installation at home', 'Telugu & English']
        second = '<p class="te" lang="te">అన్ని రకముల వాటర్ ఫిల్టర్లు, చిమ్నీలు అమ్మబడును, రిపేర్ చేయబడును.</p>'
        call, chat, chat_note, whatsapp = 'Call', 'WhatsApp', 'Ask a price', wa()
    return (f'<section class="hero"><span class="corner" aria-hidden="true"></span><div class="wrap hero-grid"><div class="hero-copy">'
            f'<p class="place">{ic("pin")}{place}</p><h1>{h1}</h1><p class="lead">{lead}</p>{second}'
            '<div class="hero-actions">'
            f'<a class="btn btn-primary btn-stack" href="{CALL}"><span>{ic("phone")}{call}</span><small>{SHOP["phone_display"]}</small></a>'
            f'<a class="btn btn-wa btn-stack" href="{esc(whatsapp)}"><span>{ic("chat")}{chat}</span><small>{chat_note}</small></a>'
            '</div>' + open_now(te)
            + '<ul class="hero-points">' + ''.join(f'<li>{ic("check")}<span>{esc(x)}</span></li>' for x in points) + '</ul>'
            '</div>'
            '<div class="shelf-zone"><span class="bubble-zone" aria-hidden="true"><span class="bubbles"></span></span>'
            f'<div class="shelf">{shelf}</div></div></div>'
            '<svg class="wave" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
            '<path d="M0 34C180 70 360 74 560 50S940 0 1140 12 1380 48 1440 40V80H0Z"/></svg></section>')


HOME_SERVICES = [
    ('Filter & RO membrane replacement', url('water-filter-replacement'), 'Sediment, carbon, membrane and UV parts'),
    ('Water purifier repair', url('service'), 'Leaks, low flow, no water and other issues'),
    ('Installation', url('water-purifier-installation'), 'New purifiers, and moving one to a new house'),
    ('RO, UV or UF?', url('choose-water-purifier'), 'Which purifier suits borewell or Mission Bhagiratha water'),
    ('Kitchen chimneys', url('chimneys'), 'Sales, installation, cleaning and repair'),
    ('Areas we serve', url('service-areas'), 'Avancha and the villages and towns nearby'),
]


def build_home():
    needs = [
        ('drop', 'New water purifier', 'కొత్త వాటర్ ప్యూరిఫైయర్', url('products'), 'See models', True),
        ('filter', 'Filter change', 'ఫిల్టర్ మార్పు', wa('Filter replacement', 'repair'), 'WhatsApp us', False),
        ('wrench', 'Purifier repair', 'ప్యూరిఫైయర్ రిపేర్', wa('Purifier repair', 'repair'), 'WhatsApp us', False),
        ('hood', 'Kitchen chimney', 'కిచెన్ చిమ్నీ', CHIMNEY_WA, 'WhatsApp us', False),
    ]
    need_tiles = ''.join(
        f'<a class="need" href="{esc(href)}"><span class="ic">{ic(icon)}</span><b>{name}</b><span lang="te">{te}</span>'
        f'<span class="go{" page" if is_page else ""}">{ic("arrow" if is_page else "chat")}{go}</span></a>'
        for icon, name, te, href, go, is_page in needs)
    more = f'<a class="more" href="{url("products")}">See all {len(MODELS)}{ic("arrow")}</a>'
    home = (
        hero()
        + f'<p class="wrap shelf-note">{len(MODELS)} purifier models in the shop. Prices on request.</p>'
        + f'<section class="section"><div class="wrap">{section_head("What do you need?", "మీకు ఏం కావాలి?")}'
          f'<div class="needs">{need_tiles}</div><div class="ripple-mark" aria-hidden="true"></div></div></section>'
        + f'<section class="section band-white"><div class="wrap">{section_head("Purifiers in our shop", "మా షాప్‌లోని వాటర్ ప్యూరిఫైయర్లు", more)}'
          '<div class="rail" role="region" tabindex="0" aria-label="Purifier models, scroll sideways">'
          f'{"".join(card(m, "(max-width: 600px) 50vw, 190px") for m in MODELS)}</div>'
          '<p class="small-note">Ask us for the current price, filtration specifications, warranty, and installation details for your chosen model.</p></div></section>'
        + f'<section class="section"><div class="wrap">{section_head("Service, repair and advice", "సర్వీస్, రిపేర్ & సలహా", sub="Already own a purifier? From a filter change to a leak or low water flow, tell us what needs attention.")}'
          f'<div class="cross-grid three">{"".join(cross(*link) for link in HOME_SERVICES)}</div></div></section>'
        + f'<section class="section band-white"><div class="wrap">{section_head("Our shop in Avancha", "అవంచలోని మా షాప్")}'
          '<div class="shop-grid"><div class="photos">'
          '<figure><img src="/assets/showroom-selection-600.webp" width="600" height="800" loading="lazy" decoding="async" '
          'alt="Water purifiers on display on the shelves of the SR Aqua shop"><figcaption>Purifiers on display at the shop</figcaption></figure>'
          '<figure><img src="/assets/filter-service-600.webp" width="600" height="800" loading="lazy" decoding="async" '
          'alt="An opened purifier showing its filters and membrane during service"><figcaption>Filter and repair work</figcaption></figure>'
          f'</div><div class="owner"><div><small>Proprietor</small><h3>{SHOP["proprietor"]}</h3><p lang="te">{SHOP["proprietor_te"]}</p></div>'
          '<p>Call to ask a price, book a filter change or report a problem with your purifier or chimney.</p>'
          f'{phone_rows()}</div></div></div></section>'
        + f'<section class="section"><div class="wrap">{visit_block()}</div></section>'
        + faq_section('Before you choose', FAQ_BUYING, 'కొనే ముందు తెలుసుకోండి'))
    layout('index', 'RO Water Purifiers & Chimneys in Avancha, Nagarkurnool',
           'Water purifier sales, RO repair, filter change and kitchen chimneys in Avancha, Thimmajipet, Nagarkurnool, Telangana. '
           f'Call or WhatsApp {SHOP["phone_display"]} for prices.',
           home, 'index', extra_schema=[website_schema(), faq_schema(FAQ_BUYING)])


def build_products():
    trail = [('Home', '/'), ('Water purifiers', url('products'))]
    top = page_top('Water purifiers for your home.',
                   f'{len(MODELS)} models in our Avancha shop. Tap <b>Ask price</b> on any model to get the current price, '
                   'specifications and installation details on WhatsApp.',
                   'మా షాప్‌లోని ఆరు వాటర్ ప్యూరిఫైయర్ మోడళ్లు చూడండి. ధర కోసం వాట్సాప్ చేయండి.', trail,
                   chips=[('tag', 'Price on request'), ('wrench', 'Installation and service'), ('pin', 'Avancha shop')])
    products = top + (
        '<section class="section"><div class="wrap products-layout"><div>'
        f'<div class="cards">{"".join(card(m) for m in MODELS)}</div>'
        '<div class="note-box"><b>Make an informed choice.</b> Capacity, filtration configuration (RO, UV, UF), warranty and installation '
        'charges vary by model. Request a current quotation before ordering. '
        f'Not sure which type your water needs? Read our <a href="{url("choose-water-purifier")}">guide to choosing RO, UV or UF</a>.</div></div>'
        f'<aside>{helper_form()}'
        f'{cross("Already have a purifier?", url("service"), "Filter change and repairs")}'
        f'{cross("Kitchen chimneys", url("chimneys"), "Sales and service")}</aside>'
        '</div><div class="wrap"><div class="ripple-mark" aria-hidden="true"></div></div></section>')
    layout('products', 'Home Water Purifiers for Sale in Avancha, Nagarkurnool',
           'See six home water purifiers at SR Aqua, Avancha: Aqua ERA Silk, Postik P51, NewDrop Leo, Aqua Shine, Purala Supra and Dolphin. Ask the price on WhatsApp.',
           products, 'products', extra_schema=[breadcrumb_schema(trail)])


def build_product(model):
    slug, name, finish = model['slug'], model['name'], model['finish']
    specs = [(label_text, f"₹{model['specs'][key]:,} onwards" if key == 'price_from' else model['specs'][key])
             for key, label_text in SPEC_LABELS if model['specs'].get(key)]
    spec_table = ('<table class="spec-table"><caption>Specifications</caption><tbody>'
                  + ''.join(f'<tr><th scope="row">{esc(k)}</th><td>{esc(v)}</td></tr>' for k, v in specs)
                  + '</tbody></table>') if specs else ''
    trail = [('Home', '/'), ('Water purifiers', url('products')), (name, url(f'products/{slug}'))]
    others = [m for m in MODELS if m is not model][:4]
    checks = ''.join(f'<li>{ic("check")}<span>{item}</span></li>' for item in (
        'Purification technology and tank capacity', 'Suitability for your water source',
        'Warranty coverage and replacement filters', 'Installation requirements and total cost'))
    more = f'<a class="more" href="{url("products")}">See all {len(MODELS)}{ic("arrow")}</a>'
    content = (
        '<section class="product-top"><div class="wrap">' + breadcrumbs(trail)
        + '<div class="product-detail"><div class="detail-photo">'
          '<span class="bubble-zone" aria-hidden="true"><span class="bubbles"></span></span>'
          f'<button class="photo-open" type="button" data-photo="/assets/products/{slug}-clean.webp" data-title="{esc(name)}" aria-label="Enlarge {esc(name)} photo">'
          f'{product_img(slug, name, "eager", "(max-width: 900px) 80vw, 400px", priority=True)}'
          f'<span class="zoom">{ic("expand")}Enlarge photo</span></button></div>'
        + f'<div class="detail-copy"><h1>{esc(name)}</h1><p class="finish">{swatch(model)}{esc(finish)} finish</p>'
          f'<p class="lead">{esc(model["description"])}</p>{spec_table}'
          f'<div class="price-box"><b>{price_text(model) if model["specs"].get("price_from") else "Request current price"}</b>'
          '<p>Get availability and a quotation directly from our shop.</p></div>'
          + btn_row(btn('Ask price on WhatsApp', wa(name), 'wa', 'chat'), btn('Call the shop', CALL, 'line', 'phone'))
        + '<p class="te" lang="te">ధర కోసం వాట్సాప్ లేదా కాల్ చేయండి.</p></div></div></div></section>'
        + '<section class="section"><div class="wrap split">'
          f'<div class="option-card"><h2>Before you buy, we’ll help you confirm</h2><ul class="checks">{checks}</ul>'
          '<p class="small-note">The photograph shows the model’s appearance. Please confirm the supplied configuration and included accessories with our shop.</p></div>'
          '<div class="cross-grid stack">'
        + cross('Need help choosing?', url('contact'), 'Share your water source and budget. We’ll discuss suitable options.', 'user')
        + cross('Already have this model?', f'{url("service")}?model={quote(name)}', 'Tell us about filter replacement or repair needs.')
        + cross('Filter replacement', url('water-filter-replacement'), 'Sediment, carbon, RO membrane, UV')
        + '</div></div></section>'
        + f'<section class="section band-white"><div class="wrap">{section_head("Explore other models", more=more)}'
          f'<div class="cards even">{"".join(card(x) for x in others)}</div></div></section>'
        + f'<dialog class="photo-dialog" aria-label="{esc(name)} enlarged photo"><button class="dialog-close" type="button" aria-label="Close photo">×</button>'
          f'<img alt="" width="750" height="1000"><p>{esc(name)}</p></dialog>')
    schema = [breadcrumb_schema(trail)] + ([product_schema(model)] if model['specs'].get('price_from') else [])
    layout(f'products/{slug}', f'{name} Water Purifier, Price on Request, Avancha',
           f'{name} water purifier ({finish.lower()} finish) at SR Aqua, Avancha, Nagarkurnool. '
           f'Ask price, specs and installation on WhatsApp or call {SHOP["phone_display"]}.',
           content, 'products', extra_schema=schema)


def build_about():
    trail = [('Home', '/'), ('About us', url('about'))]
    content = page_top('About SR Aqua Water Purifiers.',
                       'We sell water purifiers and kitchen chimneys. We also help with filter changes and repairs in Avancha, Thimmajipet, Nagarkurnool.',
                       crumbs=trail) + (
        '<section class="section"><div class="wrap about-grid"><div class="about-logo">'
        + logo_art('SR Aqua Water Purifiers — blue water droplet with SR initials and aqua waves', sizes='220px')
        + f'<p lang="te">{SHOP["name_te"]}</p></div><div class="about-copy"><h2>Simple help from your local shop.</h2>'
        '<p class="lead">If you need a new purifier or your old purifier is not working well, call us, send a WhatsApp message, or visit our shop.</p>'
        '<p>We will show you the available models and explain the price, filters, installation, and repair charges before you decide.</p>'
        f'<div class="owner"><div><small>Proprietor</small><h3>{SHOP["proprietor"]}</h3><p lang="te">{SHOP["proprietor_te"]}</p></div>'
        f'{phone_rows()}</div></div></div></section>'
        f'<section class="section band-white"><div class="wrap">{section_head("Our shop in Avancha", "అవంచలోని మా షాప్")}'
        '<div class="gallery"><div class="photos">'
        '<figure><img src="/assets/showroom-selection-600.webp" width="600" height="800" loading="lazy" decoding="async" '
        'alt="Water purifiers on display on the shelves of the SR Aqua shop"><figcaption>Purifiers on display at the shop</figcaption></figure>'
        '<figure><img src="/assets/filter-service-600.webp" width="600" height="800" loading="lazy" decoding="async" '
        'alt="An opened purifier showing its filters and membrane during service"><figcaption>Filter and repair work</figcaption></figure></div>'
        '<figure class="banner"><img src="/assets/shop-banner-1200.webp" srcset="/assets/shop-banner-800.webp 800w, /assets/shop-banner-1200.webp 1200w" '
        f'sizes="(max-width: 900px) calc(100vw - 32px), 600px" width="1200" height="375" loading="lazy" decoding="async" alt="{esc(BANNER_ALT)}">'
        '<figcaption>Our shop banner: water purifiers and chimneys, sales and service.</figcaption></figure></div></div></section>'
        f'<section class="section"><div class="wrap">{section_head("What can we help with?")}<div class="cross-grid three">'
        + cross('Water purifiers', url('products'), 'See the models and ask the current price.')
        + cross('Filter change & repair', url('service'), 'Tell us what problem your purifier has.')
        + cross('Kitchen chimneys', url('chimneys'), 'Ask about chimney sales and service.')
        + '</div></div></section>')
    layout('about', 'About Our Shop in Avancha, Thimmajipet',
           f'Meet SR Aqua Water Purifiers and proprietor {SHOP["proprietor"]}. Water purifier and kitchen chimney sales and service in Avancha, Thimmajipet, Nagarkurnool.',
           content, 'about', extra_schema=[breadcrumb_schema(trail)])


def build_contact():
    trail = [('Home', '/'), ('Contact', url('contact'))]
    content = page_top('Call, WhatsApp or visit SR Aqua.',
                       'Ask about a model, get a quotation, book a filter change or plan a visit to our shop.',
                       'మమ్మల్ని సంప్రదించండి', trail) + (
        '<section class="section"><div class="wrap contact-grid"><div class="contact-cards">'
        f'<a class="ccard call" href="{CALL}"><span class="ic">{ic("phone")}</span><span><small>Call the shop</small><b>{SHOP["phone_display"]}</b></span>{arrow()}</a>'
        f'<a class="ccard wa" href="{esc(wa())}"><span class="ic">{ic("chat")}</span><span><small>WhatsApp, same number</small><b>{SHOP["phone_display"]}</b></span>{arrow()}</a>'
        f'<a class="ccard call2" href="{CALL2}"><span class="ic">{ic("phone")}</span><span><small>Second number</small><b>{SHOP["phone2_display"]}</b></span>{arrow()}</a>'
        f'<p class="hint">{ic("user")}<span>Proprietor: <b>{SHOP["proprietor"]}</b> · <span lang="te">{SHOP["proprietor_te"]}</span></span></p>'
        f'</div>{contact_form()}</div></section>'
        f'<section class="section band-white"><div class="wrap">{visit_block()}</div></section>')
    layout('contact', 'Contact: Phone, WhatsApp & Directions',
           f'Call SR Aqua Water Purifiers on {SHOP["phone"][3:]} or {SHOP["phone2"][3:]}. Shop in Avancha, Thimmajipet, Nagarkurnool, Telangana. '
           'Ask about purifiers, RO service and chimneys.',
           content, 'contact', extra_schema=[breadcrumb_schema(trail)])


def service_page(key, h1, lead, lead_te, body, faq_items, title, description, crumb, active='service', parent=None):
    """A service page: page top with breadcrumbs, body, FAQ, with Breadcrumb, Service and FAQPage data.
    parent: (name, path) of the page above it in the breadcrumb trail, such as the kitchen chimneys page."""
    trail = [('Home', '/'), *([parent] if parent else []), (crumb, url(key))]
    content = page_top(h1, lead, lead_te, trail) + body
    schema = [breadcrumb_schema(trail), service_schema(key, description)]
    if faq_items:
        content += faq_section('Questions people ask', faq_items, 'తరచుగా అడిగే ప్రశ్నలు')
        schema.append(faq_schema(faq_items))
    layout(key, title, description, content, active, extra_schema=schema)


def prose(*blocks, side=''):
    """Reading text; with a Call / WhatsApp card beside it on wide screens."""
    return (f'<section class="section"><div class="wrap{" content-grid" if side else ""}">'
            f'<div class="prose">{"".join(blocks)}</div>{side}</div></section>')


def bullets(items):
    return '<ul>' + ''.join(f'<li><strong>{esc(a)}</strong> {esc(b)}</li>' for a, b in items) + '</ul>'


SERVICE_LINKS = [
    ('Filter & membrane replacement', '/water-filter-replacement', 'Sediment, carbon, RO membrane, UV'),
    ('Purifier repair', '/service', 'Low flow, leaks, noise, taste'),
    ('Installation', '/water-purifier-installation', 'New purifiers and house moves'),
    ('RO, UV or UF?', '/choose-water-purifier', 'Which purifier suits your water'),
    ('Kitchen chimneys', '/chimneys', 'Sales, installation, cleaning and repair'),
    ('Areas we serve', '/service-areas', 'Avancha and nearby towns'),
]
CHIMNEY_LINKS = [
    ('Kitchen chimneys', '/chimneys', 'Buy a chimney and ask the price'),
    ('Chimney cleaning & service', '/kitchen-chimney-cleaning', 'Filters, oil cup and a full service'),
    ('Chimney repair', '/kitchen-chimney-repair', 'Weak suction, noise, oil dripping'),
    ('Chimney installation', '/kitchen-chimney-installation', 'Height, duct and power point'),
    ('Choosing a chimney', '/choose-kitchen-chimney', 'Size, suction and filters'),
]


def links_except(path, links=SERVICE_LINKS):
    return [link for link in links if link[1] != path][:4]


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
    ('చిమ్నీ ఫిల్టర్లు ఎంత కాలానికి ఒకసారి కడగాలి?',
     'రోజూ వంట చేసే ఇళ్లలో మెష్ ఫిల్టర్లను సుమారు 2 వారాలకు ఒకసారి, బాఫిల్ ఫిల్టర్లను 3 నుండి 4 వారాలకు ఒకసారి కడగాలి. '
     'వేపుళ్లు ఎక్కువగా చేస్తే ఇంకా త్వరగా కడగాలి. పూర్తి సర్వీస్ కోసం మాకు కాల్ చేయండి.'),
]


def build_service():
    body = (
        '<section class="section"><div class="wrap contact-grid"><div><h2>How to request service</h2><ol class="steps">'
        '<li><b>Tell us the issue</b><p>Include your purifier brand, model and village if you know them.</p></li>'
        '<li><b>Add a photo in WhatsApp</b><p>A photo of the purifier and the problem helps us understand your request.</p></li>'
        '<li><b>Confirm the visit</b><p>We discuss availability, charges and any parts needed before the visit.</p></li></ol>'
        f'<div class="call-card"><p>Prefer to speak with us?</p>{phone_rows()}<p lang="te">సర్వీస్ కోసం మమ్మల్ని సంప్రదించండి</p></div></div>'
        f'{contact_form(True)}</div></section>'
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
                  'Ask us whether an annual maintenance plan (AMC) is available for your purifier.</p>'
                + f'<p>Kitchen chimney problem? See <a href="{url("kitchen-chimney-repair")}">kitchen chimney repair</a> '
                  f'or <a href="{url("kitchen-chimney-cleaning")}">chimney cleaning and service</a>.</p>',
                side=side_card(wa('Purifier repair', 'repair'), 'Send a photo of the problem on WhatsApp. We confirm charges before any visit.'))
        + related(links_except('/service'), band=True))
    service_page('service', 'Water purifier repair and RO service.',
                 'Is your purifier giving less water, leaking or tasting different? Tell us the problem. We confirm availability and charges '
                 'before arranging a visit in and around Avancha, Thimmajipet.',
                 'వాటర్ ప్యూరిఫైయర్ రిపేర్, ఆర్‌ఓ సర్వీస్, ఫిల్టర్ మార్పు కోసం మమ్మల్ని సంప్రదించండి. నీరు తక్కువగా రావడం, లీకేజ్, రుచిలో తేడా వంటి సమస్యలకు కాల్ చేయండి.',
                 body, FAQ_SERVICE, 'RO Water Purifier Repair & Service in Avancha',
                 'Water purifier and RO repair in Avancha, Thimmajipet, Nagarkurnool: low flow, leaks, noise, bad taste. '
                 f'Charges confirmed before the visit. Call {SHOP["phone_display"]}.', 'Service & repair')


def build_filter_replacement():
    filter_wa = wa('Filter replacement', 'repair')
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
              'We will confirm the right filters and the charge before we visit.</p>'
              + btn_row(btn('Request a filter change', url('service') + '?issue=Filter%20replacement', 'primary', 'filter'),
                        btn('WhatsApp a photo', filter_wa, 'wa', 'chat')),
              side=side_card(filter_wa, 'Send your purifier’s brand and model, or a photo of the filters.'))
        + related(links_except('/water-filter-replacement'), band=True))
    service_page('water-filter-replacement', 'Water filter and RO membrane replacement.',
                 'Purifiers need new filters from time to time to keep the water clean and the flow steady. Tell us your purifier’s brand '
                 'and model and we will confirm the right filters and the charge.',
                 'ఫిల్టర్ (క్యాండిల్), ఆర్‌ఓ మెంబ్రేన్, UV ల్యాంప్ మార్పు కోసం మీ ప్యూరిఫైయర్ బ్రాండ్, మోడల్ చెప్పండి.',
                 body, FAQ_FILTER, 'RO Filter & Membrane Replacement in Avancha',
                 'RO filter, candle, membrane and UV lamp replacement for home water purifiers in Avancha, Thimmajipet, Nagarkurnool. '
                 f'Call or WhatsApp {SHOP["phone_display"]}.', 'Filter replacement')


def build_installation():
    install_wa = wa_text('Hello SR Aqua Water Purifiers! I would like a water purifier installed. Please share the details and charges.')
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
              'We confirm installation charges and any extra fittings with your quotation.</p>'
              + btn_row(btn('Ask about installation', install_wa, 'wa', 'chat'), btn('See water purifiers', url('products'), 'line', 'drop')),
              side=side_card(install_wa, 'Send a photo of the wall where the purifier will go.'))
        + related(links_except('/water-purifier-installation'), band=True))
    service_page('water-purifier-installation', 'Water purifier installation.',
                 'Buying a purifier, or moving one to a new house? Here is what a good installation needs, and what to send us so we can confirm the charges.',
                 'కొత్త వాటర్ ప్యూరిఫైయర్ ఇన్‌స్టాలేషన్, ఇల్లు మారినప్పుడు తీసి మళ్లీ అమర్చడం గురించి మమ్మల్ని అడగండి.',
                 body, FAQ_INSTALL, 'Water Purifier Installation in Avancha',
                 'Water purifier installation in Avancha, Thimmajipet, Nagarkurnool: what your kitchen needs, moving house, and charges '
                 f'confirmed first. Call {SHOP["phone_display"]}.', 'Installation', active='products')


def build_guide():
    trail = [('Home', '/'), ('Buying guide', url('choose-water-purifier'))]
    content = page_top(
        'RO, UV or UF: which water purifier do you need?',
        'The right purifier depends on your water, not on the advert. Here is a simple way to decide, written for homes around Nagarkurnool and Mahabubnagar.',
        'బోర్ నీరు, మిషన్ భగీరథ నీరు: మీ నీటికి ఏ వాటర్ ప్యూరిఫైయర్ సరైనదో తెలుసుకోండి.', trail) + prose(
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
          f'Then see <a href="{url("products")}">our water purifier models</a>.</p>',
        side=side_card(wa(ENQUIRY_CHOICES[0][0]), 'Tell us your water source and family size. We will suggest suitable models.')) \
        + related(links_except('/choose-water-purifier'), band=True)
    content += faq_section('Questions people ask', FAQ_GUIDE, 'తరచుగా అడిగే ప్రశ్నలు')
    layout('choose-water-purifier', 'RO, UV or UF? Choosing a Water Purifier in Telangana',
           'Borewell or Mission Bhagiratha water? How to choose between RO, UV and UF purifiers, what TDS means, and what to ask before you buy. From SR Aqua, Avancha.',
           content, 'products', extra_schema=[breadcrumb_schema(trail), faq_schema(FAQ_GUIDE)])


def build_areas():
    trail = [('Home', '/'), ('Areas we serve', url('service-areas'))]
    village_wa = wa_text('Hello SR Aqua Water Purifiers! Can you visit my village? My village is: ')
    served = ''.join(f'<li><strong>{esc(p)}</strong> <span lang="te">{esc(PLACE_TE.get(p, ""))}</span></li>' for p in SHOP['area_served'])
    nearby = ''.join(f'<li><strong>{esc(name)}</strong> <span lang="te">{esc(te)}</span>, {esc(note)}</li>'
                     for name, te, note in NEARBY if name not in SHOP['area_served'])
    content = page_top(
        'Water purifier sales and service around Avancha.',
        f'SR Aqua is in Avancha village, Thimmajipet mandal, Nagarkurnool district, between Jadcherla and Nagarkurnool. '
        'Here is where we visit, and how to check whether we can come to you.',
        'మా షాప్ అవంచ గ్రామం, తిమ్మాజిపేట మండలం, నాగర్‌కర్నూల్ జిల్లాలో ఉంది. మేము మీ ఊరికి రాగలమో కాల్ చేసి తెలుసుకోండి.', trail) + prose(
        f'<h2>Our shop</h2><p>{address_html()}. <a href="{DIRECTIONS_URL}" {TARGET_BLANK}>Get directions ↗</a></p>'
        f'<h2>Places we visit</h2><ul>{served}</ul>'
        + (f'<h2>Nearby towns</h2><p>If you live in or around one of these towns, call us with your village and the problem. '
           f'We will tell you whether we can visit and what it will cost.</p><ul>{nearby}</ul>' if nearby else '')
        + f'<p>The same goes for kitchen chimney <a href="{url("kitchen-chimney-installation")}">installation</a>, '
          f'<a href="{url("kitchen-chimney-cleaning")}">cleaning</a> and <a href="{url("kitchen-chimney-repair")}">repair</a>.</p>'
        + f'<p>Call <a href="{CALL}">{SHOP["phone_display"]}</a> or <a href="{CALL2}">{SHOP["phone2_display"]}</a>, '
          f'or <a href="{village_wa}">send your village on WhatsApp</a>.</p>',
        side=side_card(village_wa, 'Send your village name. We will tell you whether we can visit.')) \
        + related(links_except('/service-areas'), 'Our services', band=True)
    layout('service-areas', 'Water Purifier Service Areas: Avancha, Nagarkurnool',
           'SR Aqua, Avancha (Thimmajipet mandal): water purifier sales and RO service near Jadcherla, Nagarkurnool, '
           'Mahabubnagar and Kalwakurthy. Call to check.',
           content, 'contact', extra_schema=[breadcrumb_schema(trail)])


def build_telugu():
    services = [
        ('వాటర్ ప్యూరిఫైయర్ అమ్మకాలు', 'మోడళ్లు చూసి ధర అడగండి', url('products')),
        ('ఆర్‌ఓ ఫిల్టర్ (క్యాండిల్) & మెంబ్రేన్ మార్పు', 'సెడిమెంట్, కార్బన్, మెంబ్రేన్, UV', url('water-filter-replacement')),
        ('ప్యూరిఫైయర్ రిపేర్', 'నీరు రాకపోవడం, లీకేజ్, రుచిలో తేడా', url('service')),
        ('ప్యూరిఫైయర్ ఇన్‌స్టాలేషన్', 'కొత్త ప్యూరిఫైయర్, ఇల్లు మారినప్పుడు', url('water-purifier-installation')),
        ('కిచెన్ చిమ్నీలు', 'అమ్మకాలు, ఏ చిమ్నీ కొనాలో సలహా', url('chimneys')),
        ('చిమ్నీ ఇన్‌స్టాలేషన్', 'ఎత్తు, డక్ట్ పైపు, పవర్ పాయింట్', url('kitchen-chimney-installation')),
        ('చిమ్నీ క్లీనింగ్ & సర్వీస్', 'ఫిల్టర్లు, ఆయిల్ కప్పు, పూర్తి సర్వీస్', url('kitchen-chimney-cleaning')),
        ('చిమ్నీ రిపేర్', 'పొగ లాగకపోవడం, శబ్దం, నూనె కారడం', url('kitchen-chimney-repair')),
    ]
    cards = ''.join(cross(name, href, f'{note} · English') for name, note, href in services)
    places = ', '.join(te for _name, te, _note in NEARBY)
    content = (
        hero(te=True)
        + f'<section class="section"><div class="wrap">{section_head("మా సేవలు")}<div class="cross-grid three">{cards}</div></div></section>'
        + prose('<h2>ఏ ప్యూరిఫైయర్ కొనాలి?</h2>'
                '<p>బోర్ నీటిలో సాధారణంగా TDS (కరిగిన లవణాలు) ఎక్కువగా ఉంటాయి, కాబట్టి ఆర్‌ఓ ప్యూరిఫైయర్ అవసరం అవుతుంది. '
                'మిషన్ భగీరథ నీరు ముందే శుద్ధి చేయబడుతుంది; దానికి UV లేదా UF సరిపోవచ్చు. మీ నీటికి ఏది సరైనదో మాతో మాట్లాడండి.</p>'
                '<h2>కిచెన్ చిమ్నీ</h2>'
                '<p>మేము కిచెన్ చిమ్నీలు అమ్ముతాము, ఇన్‌స్టాల్ చేస్తాము, క్లీనింగ్ మరియు రిపేర్ కూడా చేస్తాము. '
                'పొగ సరిగా బయటకు పోకపోయినా, శబ్దం పెరిగినా, నూనె కారుతున్నా కాల్ లేదా వాట్సాప్ చేయండి. '
                'కొత్త చిమ్నీ కోసం మీ స్టవ్ వెడల్పు, గోడ ఫోటో వాట్సాప్ చేయండి.</p>'
                f'<h2>మా షాప్</h2><p>అవంచ గ్రామం, తిమ్మాజిపేట మండలం, నాగర్‌కర్నూల్ జిల్లా, తెలంగాణ {SHOP["postal_code"] or ""}<br>'
                f'యజమాని: {SHOP["proprietor_te"]}<br>ఫోన్: <a href="{CALL}">{SHOP["phone_display"]}</a>, <a href="{CALL2}">{SHOP["phone2_display"]}</a><br>'
                f'<a href="{DIRECTIONS_URL}" {TARGET_BLANK}>దారి చూడండి ↗</a></p>'
                f'<h2>దగ్గరి ప్రాంతాలు</h2><p>{places} పరిసర గ్రామాల వారు: మేము మీ ఊరికి రాగలమో కాల్ చేసి తెలుసుకోండి.</p>')
        + faq_section('తరచుగా అడిగే ప్రశ్నలు', FAQ_TE))
    layout('te', 'వాటర్ ప్యూరిఫైయర్ అమ్మకాలు & ఆర్‌ఓ సర్వీస్, అవంచ',
           'అవంచ, తిమ్మాజిపేట, నాగర్‌కర్నూల్: వాటర్ ప్యూరిఫైయర్ అమ్మకాలు, ఆర్‌ఓ ఫిల్టర్ మార్పు, రిపేర్, కిచెన్ చిమ్నీలు. '
           f'కాల్ లేదా వాట్సాప్: {SHOP["phone_display"]}.',
           content, 'index', extra_schema=[faq_schema(FAQ_TE)], lang='te')


def build_chimneys():
    """The kitchen chimney hub: buying from the shop, with links to installation, cleaning, repair and the buying guide."""
    body = (
        '<section class="section"><div class="wrap split">'
        f'<article class="option-card"><span class="ic">{ic("hood")}</span><h2>Looking for a new chimney?</h2>'
        '<p>Share your stove size, kitchen layout and budget. We’ll suggest chimneys we can supply, with prices and installation details.</p>'
        f'{btn("Enquire about chimneys", CHIMNEY_WA, "wa", "chat")}</article>'
        f'<article class="option-card"><span class="ic">{ic("wrench")}</span><h2>Need chimney service?</h2>'
        '<p>Cleaning, repair or installation: tell us the brand, model and what you need. Add a photo on WhatsApp so we can discuss the next step.</p>'
        f'{btn("Request chimney service", url("kitchen-chimney-repair") + "#request", "line", "arrow")}</article>'
        '</div></section>'
        + f'<section class="section"><div class="wrap">{section_head("Chimney service and advice", "చిమ్నీ సర్వీస్ & సలహా")}'
          f'<div class="cross-grid">{"".join(cross(*link) for link in links_except("/chimneys", CHIMNEY_LINKS))}</div></div></section>'
        + prose('<h2>Choosing a kitchen chimney</h2>'
                + bullets([
                    ('Size:', 'at least as wide as your stove, usually 60 cm or 90 cm.'),
                    ('Suction', '(in m³/hr): enough for your kitchen and your cooking. Daily frying and tadka need more.'),
                    ('Filters:', 'baffle filters are washed every few weeks; filterless (auto-clean) chimneys collect oil in a cup that you empty.'),
                    ('Ducted or ductless:', 'a duct to the outside removes smoke and heat far better, but needs a wall opening or a window.'),
                ])
                + f'<p>Our <a href="{url("choose-kitchen-chimney")}">guide to choosing a kitchen chimney</a> explains each of these, '
                  'with a simple way to work out the suction your kitchen needs.</p>'
                + '<h2>Helpful details to send us</h2><ul>'
                '<li>The width of your stove or hob, and how many burners it has</li>'
                '<li>A photo of the wall where the chimney will go</li>'
                '<li>For service: the chimney brand, model and what is wrong</li></ul>',
                side=side_card(CHIMNEY_WA, 'Send your stove size and a photo of the wall, or the problem with your chimney.'))
        + related([('Water purifiers', url('products'), 'See the models and ask the price'),
                   ('Purifier repair', url('service'), 'Low flow, leaks, noise, taste'),
                   ('Areas we serve', url('service-areas'), 'Avancha and nearby towns'),
                   ('Contact & directions', url('contact'), 'Phone, WhatsApp and the shop address')],
                  'More from SR Aqua', band=True))
    service_page('chimneys', 'Kitchen chimney sales, installation, cleaning and repair.',
                 'We sell kitchen chimneys at our Avancha shop, and install, clean and repair them. '
                 'Prices on request: send your stove size and a photo of the wall on WhatsApp.',
                 'కొత్త కిచెన్ చిమ్నీ, ఇన్‌స్టాలేషన్, క్లీనింగ్ లేదా రిపేర్ కోసం మమ్మల్ని సంప్రదించండి.',
                 body, FAQ_CHIMNEY, 'Kitchen Chimney Shop in Avancha, Nagarkurnool',
                 'Buy a kitchen chimney in Avancha, Thimmajipet, Nagarkurnool. Ask prices on WhatsApp, see which size you need, '
                 'and get installation, cleaning and repair.', 'Kitchen chimneys', active='chimneys')


CHIMNEY_PARENT = ('Kitchen chimneys', url('chimneys'))

FAQ_CHIMNEY_INSTALL = [
    ('Is installation included when I buy a chimney from you?',
     'It depends on the model and the quotation. We confirm the installation charge, and any extra duct pipe or fittings your kitchen needs, before you buy.'),
    ('Can you install a chimney I bought online?',
     'Check the brand’s terms first. Many brands send their own installer, some keep the warranty only if their technician fits the chimney, '
     'and their terms often leave the wall opening and the power point to you. If the brand cannot install it, tell us the brand and model '
     'and we will tell you whether we can, and the charge.'),
]


def build_chimney_installation():
    install_wa = wa_text('Hello SR Aqua Water Purifiers! I would like a kitchen chimney installed. Please share the details and charges.')
    body = (
        prose('<h2>What a good installation needs</h2>'
              + bullets([
                  ('The right height:', 'about 65 to 75 cm (26 to 30 inches) above a gas stove. Lower, and heat can damage the chimney; '
                   'higher, and it catches less smoke. Your chimney’s manual gives the exact figure.'),
                  ('Centred over the stove,', 'and at least as wide as it, so smoke does not escape at the sides.'),
                  ('A short duct to the outside,', 'the full size of the chimney’s outlet (often 6 inches, 150 mm), ideally under about '
                   '3 metres (10 feet) long and with no more than two bends. Every extra metre and bend cuts suction.'),
                  ('A cover on the outside end', 'to keep out rain, wind and birds.'),
                  ('An earthed power socket', 'near the top of the chimney, high enough for the chimney’s cover to hide the cable, '
                   'and away from the stove’s flame.'),
              ])
              + '<h2>The wall opening</h2>'
              '<p>A ducted chimney needs a round opening of about 15 cm (6 inches) in an outside wall, usually high up near the ceiling '
              'or above a window. In a concrete (RCC) wall the opening needs a core-cutting machine, so tell us your wall type when you send the photo. '
              f'No outside wall near the stove? Read about <a href="{url("choose-kitchen-chimney")}">ducted and ductless chimneys</a>.</p>'
              '<h2>Before the work starts</h2>'
              '<p>Clear the counter and cover the stove, because drilling makes dust that can block the burners. '
              'If you rent your house, ask the owner before a wall is drilled.</p>'
              '<h2>Send us these details</h2>'
              '<p>The width of your stove and how many burners it has, a photo of the wall above it, where the nearest outside wall or window is, '
              'and the chimney model if you already have one. We confirm the installation charge and any extra duct pipe or fittings before the work.</p>'
              + btn_row(btn('Ask about installation', install_wa, 'wa', 'chat'),
                        btn('Choosing a chimney', url('choose-kitchen-chimney'), 'line', 'book')),
              side=side_card(install_wa, 'Send a photo of the wall above your stove, and the stove’s width.'))
        + related(links_except('/kitchen-chimney-installation', CHIMNEY_LINKS), band=True))
    service_page('kitchen-chimney-installation', 'Kitchen chimney installation.',
                 'Fitting a new chimney or replacing an old one? A chimney only pulls smoke well when its height and duct are right. '
                 'Here is what a good installation needs, and what to send us so we can confirm the charges.',
                 'కొత్త కిచెన్ చిమ్నీ ఇన్‌స్టాలేషన్ లేదా పాత చిమ్నీ స్థానంలో కొత్తది అమర్చడం గురించి మమ్మల్ని అడగండి. '
                 'స్టవ్ వెడల్పు, గోడ ఫోటో వాట్సాప్ చేయండి.',
                 body, FAQ_CHIMNEY_INSTALL, 'Kitchen Chimney Installation in Avancha',
                 'Kitchen chimney installation in Avancha, Thimmajipet, Nagarkurnool: the right height, duct and power point, '
                 f'with charges confirmed first. Call {SHOP["phone_display"]}.',
                 'Chimney installation', active='chimneys', parent=CHIMNEY_PARENT)


FAQ_CHIMNEY_CLEAN = [
    ('How often should chimney filters be cleaned?',
     'With daily Indian cooking, wash mesh filters about every two weeks and baffle filters every three to four weeks, sooner if you fry a lot. '
     'Filterless chimneys have no filters to wash, but their oil cup must be emptied before it fills.'),
    ('How often does a chimney need a full service?',
     'For most homes, every 6 to 12 months, and sooner with daily deep frying. Some brands ask for a yearly service at their own '
     'service centre to keep the warranty, so check yours.'),
    ('Does an auto-clean chimney still need cleaning?',
     'Yes. Auto-clean uses heat to loosen oil inside the chimney and drain it into the oil cup. You still empty the cup, wipe the hood '
     'and wash any filters, and the chimney still needs an occasional full service.'),
]


def build_chimney_cleaning():
    clean_wa = wa_text('Hello SR Aqua Water Purifiers! I would like my kitchen chimney cleaned and serviced. '
                       'Please share the charges and when you can visit.')
    body = (
        prose('<h2>Signs your chimney needs cleaning</h2>'
              + bullets([
                  ('Smoke stays in the kitchen', 'even on high speed.'),
                  ('Oil drips', 'from the filters or the edge of the hood.'),
                  ('It is louder than before,', 'or the fan sounds rough.'),
                  ('The hood and filters feel sticky,', 'or the filter-cleaning light is on.'),
              ])
              + '<h2>What you can do at home</h2>'
              + bullets([
                  ('Switch off at the wall socket first,', 'and never run the chimney with its filters out.'),
                  ('Soak the filters', 'in hot water with dishwashing liquid and two or three spoons of baking soda, scrub gently, rinse '
                   'and let them dry. Avoid wire brushes and caustic cleaners, which damage the metal.'),
                  ('Empty the oil cup', 'of an auto-clean or filterless chimney before it reaches the line.'),
                  ('Wipe the hood', 'with a soft cloth and mild soap. Never spray or pour water into the chimney: it can reach the wiring.'),
              ])
              + '<h2>What a full service usually covers</h2>'
              '<p>A full service goes further than washing filters. It usually means taking out the filters and oil cup for a thorough '
              'degreasing, cleaning inside the hood and the fan where it can be reached, checking the duct and its outside flap for oil '
              'and blockages, and testing every speed and the lights. The motor, wiring and control board are best left to a technician.</p>'
              '<p>Ask us what our service includes for your chimney, and the charge, before we come.</p>'
              '<h2>Send us these details</h2>'
              '<p>The chimney’s brand and model (on its label, bill or box), whether it has filters or is '
              'filterless, a photo, and your village. We confirm the charge before we visit.</p>'
              + btn_row(btn('Book a chimney cleaning', clean_wa, 'wa', 'chat'),
                        btn('Call ' + SHOP['phone_display'], CALL, 'line', 'phone')),
              side=side_card(clean_wa, 'Send your chimney’s brand and model, or a photo of the filters.'))
        + related(links_except('/kitchen-chimney-cleaning', CHIMNEY_LINKS), band=True))
    service_page('kitchen-chimney-cleaning', 'Kitchen chimney cleaning and service.',
                 'Oil from daily cooking slowly clogs a chimney’s filters, fan and duct, so it pulls less smoke and gets louder. '
                 'Here is what you can clean at home, and when to call us for a full service.',
                 'కిచెన్ చిమ్నీ క్లీనింగ్, సర్వీస్ కోసం కాల్ లేదా వాట్సాప్ చేయండి. '
                 'ఫిల్టర్లు ఎప్పుడు కడగాలి, పూర్తి సర్వీస్ ఎప్పుడు అవసరమో తెలుసుకోండి.',
                 body, FAQ_CHIMNEY_CLEAN, 'Kitchen Chimney Cleaning & Service in Avancha',
                 'Kitchen chimney cleaning and service in Avancha, Thimmajipet, Nagarkurnool: how often to wash filters, auto-clean care '
                 f'and a full service. Call {SHOP["phone_display"]}.',
                 'Chimney cleaning', active='chimneys', parent=CHIMNEY_PARENT)


FAQ_CHIMNEY_REPAIR = [
    ('Can you repair any brand of chimney?',
     'Tell us the brand and model, and send a photo or a short video on WhatsApp. We will tell you whether we can repair it, '
     'and what it may cost, before anyone visits.'),
    ('My chimney is under warranty. Should I call you?',
     'Call the brand’s service centre first. Many brands do not cover a chimney that someone else has opened or repaired. '
     'Once the warranty has ended, or if the brand cannot help, call us.'),
    ('Is it worth repairing an old chimney?',
     'Often, yes. Many problems come down to oily filters, a loose part, a lamp or a switch. If the motor or control board has failed, '
     'we tell you the repair cost first, so you can compare it with a new chimney before deciding.'),
]


def build_chimney_repair():
    repair_wa = wa('Kitchen chimney repair', 'repair')
    body = (
        '<section class="section" id="request"><div class="wrap contact-grid"><div><h2>How to request a repair</h2><ol class="steps">'
        '<li><b>Tell us the problem</b><p>Include the chimney’s brand, model and your village if you know them.</p></li>'
        '<li><b>Send a photo or a short video</b><p>A video of the noise or the weak suction helps us understand the fault.</p></li>'
        '<li><b>Confirm the visit</b><p>We discuss the visit charge and any parts needed before the visit.</p></li></ol>'
        f'<div class="call-card"><p>Prefer to speak with us?</p>{phone_rows()}<p lang="te">చిమ్నీ సర్వీస్ కోసం మమ్మల్ని సంప్రదించండి</p></div></div>'
        f'{contact_form(True, "Kitchen chimney service / repair")}</div></section>'
        + prose('<h2>Common chimney problems</h2>'
                '<p>What each problem often points to. We check before replacing any part.</p>'
                + bullets([
                    ('Weak suction, smoke stays in the kitchen.', 'Most often oily filters or a full oil cup. Otherwise a squashed or oily duct, '
                     'too many bends, a stuck flap at the outside end, or oil built up on the fan.'),
                    ('Loud noise, rattling or vibration.', 'A filter not sitting in its clips, loose screws, or a fan that is oily or out of balance.'),
                    ('The motor hums but the fan does not turn.', 'Often a failed capacitor or motor winding.'),
                    ('Oil dripping.', 'Filters full of oil, a full oil cup, or a chimney fitted too low over the stove.'),
                    ('It does not switch on.', 'A dead socket, plug or fuse, or a fault in the wiring or the control board.'),
                    ('Lights, buttons or touch panel not working.', 'A failed lamp, a worn switch or a control board fault. '
                     'Grease on a touch panel can also make it act oddly.'),
                    ('Auto-clean not working.', 'Usually the heating element or the control board.'),
                    ('Smoke escapes at the sides.', 'The chimney may be narrower than the stove, or not centred over it.'),
                ])
                + '<h2>Before you call</h2>'
                '<p>Switch off at the wall socket. Check the socket with another appliance. Wash the filters and empty the oil cup: '
                'many suction and dripping problems end there. If you smell burning, stop using the chimney and call us.</p>'
                + f'<p>Regular cleaning prevents many of these problems: see <a href="{url("kitchen-chimney-cleaning")}">chimney cleaning '
                  'and service</a>. Ask us whether an annual maintenance plan (AMC) is available for your chimney.</p>',
                side=side_card(repair_wa, 'Send a photo or a short video of the problem on WhatsApp. We confirm charges before any visit.'))
        + related(links_except('/kitchen-chimney-repair', CHIMNEY_LINKS), band=True))
    service_page('kitchen-chimney-repair', 'Kitchen chimney repair.',
                 'Weak suction, a loud motor, oil dripping or a chimney that will not switch on? Tell us the brand, model and problem. '
                 'We confirm the charges before arranging a visit in and around Avancha, Thimmajipet.',
                 'చిమ్నీ పొగను సరిగా లాగకపోవడం, ఎక్కువ శబ్దం, నూనె కారడం, ఆన్ కాకపోవడం వంటి సమస్యలకు మమ్మల్ని సంప్రదించండి.',
                 body, FAQ_CHIMNEY_REPAIR, 'Kitchen Chimney Repair in Avancha',
                 'Kitchen chimney repair in Avancha, Thimmajipet, Nagarkurnool: weak suction, noise, oil dripping, auto-clean faults. '
                 f'Charges confirmed first. Call {SHOP["phone_display"]}.',
                 'Chimney repair', active='chimneys', parent=CHIMNEY_PARENT)


FAQ_CHIMNEY_GUIDE = [
    ('Is a filterless chimney better than one with baffle filters?',
     'Neither is better for every kitchen. A baffle filter chimney is simple and sturdy, but its filters need washing every few weeks. '
     'A filterless chimney has no filters to wash, but its oil cup needs emptying and it still needs an occasional full service. '
     'Ask us which suits your cooking.'),
    ('Is a ductless chimney good for Indian cooking?',
     'Only when no duct is possible. With daily frying its charcoal filter clogs quickly, and it removes smoke and smell less well than '
     'a chimney ducted to the outside. The charcoal filter also has to be replaced every 3 to 6 months.'),
]


def build_chimney_guide():
    trail = [('Home', '/'), CHIMNEY_PARENT, ('Buying guide', url('choose-kitchen-chimney'))]
    content = page_top(
        'Which kitchen chimney do you need?',
        'Choose by your stove, your kitchen and how you cook, not by the biggest number on the box. '
        'Here is a simple way to decide, for homes that cook with plenty of oil, frying and tadka.',
        'మీ స్టవ్‌కు, వంటగదికి ఏ కిచెన్ చిమ్నీ సరిపోతుందో తెలుసుకోండి: సైజు, సక్షన్, ఫిల్టర్ రకం.', trail) + prose(
        '<h2>1. Size: match your stove</h2>'
        '<p>The chimney should be at least as wide as your stove, so smoke does not escape at the sides. As a guide: 60 cm for a 2-burner stove, '
        'or a 3-burner stove with the burners close together; 75 or 90 cm for a wider 3-burner stove; 90 cm for a 4-burner stove.</p>'
        '<h2>2. Suction: enough for your kitchen</h2>'
        '<p>Suction is given in m³/hr. A simple check: multiply your kitchen’s length, width and height in metres, then multiply by 10 to 15, '
        'the number of times an hour the air should be changed during heavy cooking. A 3 × 3 × 3 m kitchen comes to about 270 to 400 m³/hr.</p>'
        '<p>The figure on the box is measured without a duct, so a fitted chimney pulls less, especially with a long duct or several bends. '
        'That is why chimneys rated about 1,000 to 1,200 m³/hr are a common choice for a typical Indian kitchen with daily frying. '
        'Bigger is not always better: a very powerful chimney in a small kitchen is loud, and a loud chimney tends to get switched off.</p>'
        '<h2>3. Filters</h2>'
        + bullets([
            ('Baffle filters:', 'curved metal plates that make the oily air change direction, so the oil drops out. '
             'Sturdy and good with Indian cooking. Washed every few weeks.'),
            ('Filterless (auto-clean):', 'no filters to wash. The fan throws oil into a removable oil cup, and auto-clean uses heat '
             'to loosen oil inside. You empty the cup.'),
            ('Mesh (cassette) filters:', 'layers of aluminium mesh that clog quickly with frying, so they need washing often.'),
            ('Charcoal (carbon) filters:', 'used only in ductless chimneys, to absorb smell. They are replaced, not washed.'),
        ])
        + '<h2>4. Ducted or ductless</h2>'
        '<p>A ducted chimney sends smoke, oil and heat outside through a pipe. A ductless chimney passes the air through a charcoal filter '
        'and returns it to the kitchen. Ducted is the better choice wherever an outside wall or window is close to the stove.</p>'
        '<h2>Before you buy, also ask about</h2>'
        + bullets([
            ('Installation:', 'where the duct will go out, a power socket near the top of the chimney, and any extra duct pipe.'),
            ('Two warranties:', 'many brands cover the motor for longer than the rest of the chimney. '
             'Some also ask for a yearly service at their own service centre.'),
            ('Noise:', 'compare the noise figure (dB) if the box gives one.'),
            ('Controls:', 'buttons are simple; touch and hand-wave controls look neat but need to be kept free of grease.'),
            ('Service nearby.', 'Filters, oil cups and motors all need attention over the years.'),
        ])
        + f'<p>See <a href="{url("kitchen-chimney-installation")}">what a good chimney installation needs</a>. '
          f'Then send us your stove’s width, a photo of the wall and how you cook, or see <a href="{url("chimneys")}">kitchen chimneys at our shop</a>.</p>',
        side=side_card(CHIMNEY_WA, 'Send your stove’s width and a photo of the wall. We will suggest chimneys and prices.')) \
        + related(links_except('/choose-kitchen-chimney', CHIMNEY_LINKS), band=True)
    content += faq_section('Questions people ask', FAQ_CHIMNEY_GUIDE, 'తరచుగా అడిగే ప్రశ్నలు')
    layout('choose-kitchen-chimney', 'Choosing a Kitchen Chimney: Size, Suction, Filters',
           'How to choose a kitchen chimney for Indian cooking: the right size, how much suction, baffle or filterless, '
           'ducted or ductless. From SR Aqua, Avancha.',
           content, 'chimneys', extra_schema=[breadcrumb_schema(trail), faq_schema(FAQ_CHIMNEY_GUIDE)])


def build_privacy():
    content = page_top('Privacy at SR Aqua.', 'How enquiry details are handled on this website.') + prose(
        '<h2>Enquiry forms</h2><p>The forms on this site prepare a WhatsApp message on your device. They do not send or store your name, locality, model, or message on a website database. You choose whether to send the message in WhatsApp.</p>'
        '<h2>WhatsApp and phone calls</h2><p>If you send a message or call us, the information you share is received by SR Aqua Water Purifiers to respond to your product or service enquiry. WhatsApp and other external services operate under their own privacy policies.</p>'
        '<h2>Website delivery</h2><p>The website does not add advertising trackers or analytics scripts. The hosting provider may process technical connection information to deliver and protect the website. Your browser may keep a copy of the offline page so it can still show the shop’s phone number when there is no internet.</p>'
        f'<h2>Questions</h2><p>For questions about information you have shared with our shop, call <a href="{CALL}">{SHOP["phone_display"]}</a>.</p>')
    layout('privacy', 'Privacy', 'Information about enquiry forms and contacting SR Aqua Water Purifiers through WhatsApp.', content)


def build_not_found():
    content = page_top('This page isn’t here.', 'The link may be old or mistyped. Try one of these pages, or call the shop.',
                       'ఈ పేజీ దొరకలేదు. క్రింది పేజీలు చూడండి లేదా షాప్‌కు కాల్ చేయండి.',
                       actions=btn_row(btn('Call ' + SHOP['phone_display'], CALL, 'primary', 'phone'),
                                       btn('Chat on WhatsApp', wa(), 'wa', 'chat'))) + (
        '<section class="section"><div class="wrap"><div class="cross-grid">'
        + cross('Water purifiers', url('products'), 'See the models and ask the price')
        + cross('Kitchen chimneys', url('chimneys'), 'Sales, installation and repair')
        + cross('Service & repair', url('service'), 'Filter change, leaks, low water flow')
        + cross('Contact & directions', url('contact'), 'Phone, WhatsApp and the shop address')
        + '</div></div></section>')
    layout('404', 'Page not found', 'This page could not be found on the SR Aqua Water Purifiers website.', content, indexable=False)


def build_offline():
    content = page_top('You’re offline.', 'Check your mobile data or Wi-Fi and try again. You can still call the shop.',
                       'ఇంటర్నెట్ లేదు. మీరు షాప్‌కు కాల్ చేయవచ్చు.',
                       actions=btn_row(btn('Call ' + SHOP['phone_display'], CALL, 'primary', 'phone'),
                                       btn('Call ' + SHOP['phone2_display'], CALL2, 'line', 'phone')))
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
        'theme_color': THEME_COLOR,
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
    build_chimney_installation()
    build_chimney_cleaning()
    build_chimney_repair()
    build_chimney_guide()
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

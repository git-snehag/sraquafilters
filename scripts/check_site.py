"""Checks the built site in dist/. Run after scripts/build_site.py:

    python3 scripts/check_site.py

Fails (exit code 1) on broken internal links or images, .html links (the host
redirects those), missing page metadata, invalid structured data, an FAQ
question used on more than one page, oversized images, stale ?v= hashes, wrong
WhatsApp numbers or an incomplete sitemap.
"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / 'dist'
BASE = 'https://sraquafilters.com'
WHATSAPP = '919397886776'
MAX_IMAGE_KB = 300
NOT_INDEXED = {'404.html', 'offline.html'}
errors = []


def resolve(path):
    """Return the file Cloudflare serves for a clean URL path, or None."""
    path = path.split('?')[0].split('#')[0]
    if path in ('', '/'):
        return ROOT / 'index.html'
    target = ROOT / path.lstrip('/')
    if target.is_file():
        return target
    html_file = ROOT / (path.strip('/') + '.html')
    if html_file.is_file():
        return html_file
    return None


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.ids, self.anchors, self.h1 = path, set(), [], 0
        self.json, self.json_text, self.schemas = False, '', []
        self.lang = self.description = self.canonical = self.noindex = self.manifest = self.touch_icon = False
        self.viewport = ''
        self.hreflang, self.summaries, self.in_summary = {}, [], False
        self.details = []  # class of each open <details>, to tell the header menu from questions

    def error(self, message):
        errors.append(f'{self.path.relative_to(ROOT)}: {message}')

    def check_url(self, value, attr):
        u = urlparse(value)
        if u.scheme in ('tel', 'mailto'):
            return
        if u.scheme or u.netloc:
            if u.netloc == 'wa.me':
                if u.path in ('', '/'):
                    # Share link: opens the customer's contact picker; it must carry the site address.
                    if 'sraquafilters.com' not in parse_qs(u.query).get('text', [''])[0]:
                        self.error(f'WhatsApp share link without the site address: {value}')
                elif u.path != f'/{WHATSAPP}':
                    self.error(f'WhatsApp link to wrong number: {value}')
                if not parse_qs(u.query).get('text', [''])[0]:
                    self.error(f'WhatsApp link without a message: {value}')
            return
        if not u.path:
            if u.fragment:
                self.anchors.append(u.fragment)
            return
        if u.path.endswith('.html'):
            self.error(f'link uses .html (Cloudflare redirects it): {attr}={value}')
        target = resolve(u.path)
        if target is None:
            self.error(f'broken {attr}: {value}')
            return
        if target.suffix in ('.webp', '.png', '.jpg', '.jpeg') and target.stat().st_size > MAX_IMAGE_KB * 1024:
            self.error(f'image over {MAX_IMAGE_KB} KB: {value} ({target.stat().st_size // 1024} KB)')
        version = parse_qs(u.query).get('v', [None])[0]
        if version and target.suffix in ('.css', '.js'):
            expected = hashlib.sha256(target.read_bytes()).hexdigest()[:10]
            if version != expected:
                self.error(f'stale version hash for {u.path}: run scripts/build_site.py')

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang = bool(a.get('lang'))
        if tag == 'h1':
            self.h1 += 1
        if 'id' in a:
            if a['id'] in self.ids:
                self.error(f'duplicate id {a["id"]}')
            self.ids.add(a['id'])
        if tag == 'meta' and a.get('name') == 'description':
            self.description = bool(a.get('content'))
        if tag == 'meta' and a.get('name') == 'viewport':
            self.viewport = a.get('content', '')
        if tag == 'meta' and a.get('name') == 'robots' and 'noindex' in a.get('content', ''):
            self.noindex = True
        if tag == 'meta' and a.get('property') in ('og:url', 'og:image'):
            if not a.get('content', '').startswith(BASE + '/'):
                self.error(f'{a.get("property")} must be an absolute {BASE} URL')
            if a.get('content', '').endswith('.html'):
                self.error(f'{a.get("property")} uses .html')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href', '')
        if tag == 'link' and a.get('rel') == 'alternate' and a.get('hreflang'):
            self.hreflang[a['hreflang']] = a.get('href', '')
        if tag == 'details':
            self.details.append(a.get('class') or '')
        # Questions are <details><summary>; the header menu's "Menu" button is not one of them.
        if tag == 'summary' and 'menu' not in (self.details[-1] if self.details else '').split():
            self.in_summary, self.summary_text = True, ''
        if tag == 'link' and a.get('rel') == 'manifest':
            self.manifest = True
        if tag == 'link' and a.get('rel') == 'apple-touch-icon':
            self.touch_icon = True
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self.json, self.json_text = True, ''
        if tag == 'img':
            if not all(k in a for k in ('alt', 'width', 'height')):
                self.error(f'image missing alt, width or height: {a.get("src")}')
            for candidate in a.get('srcset', '').split(','):
                if candidate.strip():
                    self.check_url(candidate.strip().split()[0], 'srcset')
        if tag == 'option' and not a.get('data-te'):
            self.error(f'form option without Telugu text (data-te): {a.get("value")}')
        for attr in ('src', 'href', 'data-photo'):
            if a.get(attr):
                self.check_url(a[attr], attr)

    def handle_data(self, data):
        if self.json:
            self.json_text += data
        if self.in_summary:
            self.summary_text += data

    def handle_endtag(self, tag):
        if tag == 'details' and self.details:
            self.details.pop()
        if tag == 'summary' and self.in_summary:
            self.summaries.append(self.summary_text.strip())
            self.in_summary = False
        if tag == 'script' and self.json:
            try:
                self.schemas.append(json.loads(self.json_text))
            except json.JSONDecodeError as exc:
                self.error(f'invalid JSON-LD: {exc}')
            self.json = False


def check_schema(page):
    graph = [item for data in page.schemas for item in data.get('@graph', [data])]
    shops = [item for item in graph if item.get('@type') == 'Store']
    if len(shops) != 1:
        page.error('expected one Store in the structured data')
        return
    shop = shops[0]
    for key in ('name', 'telephone', 'address', 'geo', 'url', 'image'):
        if not shop.get(key):
            page.error(f'Store structured data is missing {key}')
    if shop.get('telephone') != f'+{WHATSAPP}':
        page.error('Store telephone does not match the WhatsApp number')
    for item in graph:
        kind = item.get('@type')
        if kind == 'FAQPage':
            questions = [q.get('name') for q in item.get('mainEntity', [])]
            if questions != page.summaries:
                page.error('FAQPage data does not match the questions shown on the page')
        if kind == 'Service' and item.get('provider', {}).get('@id') != shop.get('@id'):
            page.error('Service data must name the shop as provider')
        if kind == 'BreadcrumbList':
            for crumb in item.get('itemListElement', []):
                if not str(crumb.get('item', '')).startswith(BASE + '/'):
                    page.error('breadcrumb item must be an absolute site URL')
        if kind == 'Product' and not item.get('offers'):
            page.error('Product data without offers is rejected by Google; leave it out until there is a price')


def faq_questions(page):
    return [q.get('name') for data in page.schemas for item in data.get('@graph', [data])
            if item.get('@type') == 'FAQPage' for q in item.get('mainEntity', [])]


def main():
    pages = sorted(ROOT.rglob('*.html'))
    indexable = []
    asked = {}  # FAQ question -> the page that answers it. Each question belongs on one page only.
    for path in pages:
        page = Page(path)
        page.feed(path.read_text(encoding='utf-8'))
        rel = str(path.relative_to(ROOT))
        for question in faq_questions(page):
            if question in asked:
                page.error(f'FAQ question also on {asked[question]}: {question}')
            asked.setdefault(question, rel)
        if page.h1 != 1:
            page.error(f'expected one h1, found {page.h1}')
        if not (page.lang and page.description and page.manifest and page.touch_icon):
            page.error('missing lang, description, manifest or apple-touch-icon')
        if 'width=device-width' not in page.viewport:
            page.error('missing mobile viewport')
        for fragment in page.anchors:
            if fragment not in page.ids:
                page.error(f'missing anchor #{fragment}')
        check_schema(page)
        if rel in NOT_INDEXED:
            if not page.noindex:
                page.error('should be noindex')
            continue
        if page.noindex:
            page.error('indexable page is marked noindex')
        expected = BASE + ('/' if rel == 'index.html' else '/' + rel[:-len('.html')])
        if page.canonical != expected:
            page.error(f'canonical should be {expected}, found {page.canonical or "none"}')
        indexable.append(expected)

    # hreflang pairs must point at each other and at real, indexable pages.
    alternates = {}
    for path in pages:
        page = Page(path)
        page.feed(path.read_text(encoding='utf-8'))
        if page.hreflang:
            alternates[page.canonical] = page.hreflang
    for canonical, links in alternates.items():
        if canonical not in links.values():
            errors.append(f'{canonical}: hreflang links must include the page itself')
        for lang, href in links.items():
            if href not in indexable:
                errors.append(f'{canonical}: hreflang {lang} points at a missing page {href}')
            elif alternates.get(href) != links:
                errors.append(f'{canonical}: hreflang {lang} page {href} does not link back the same way')

    robots = (ROOT / 'robots.txt').read_text(encoding='utf-8')
    if f'Sitemap: {BASE}/sitemap.xml' not in robots or any(
            line.strip().lower() == 'disallow: /' for line in robots.splitlines()):
        errors.append('robots.txt must list the sitemap and must not block the site')

    redirects = (ROOT / '_redirects').read_text(encoding='utf-8')
    for clean in indexable:
        path = clean[len(BASE):]
        if path != '/' and f'{path}.html {path} 301' not in redirects:
            errors.append(f'_redirects has no 301 from {path}.html')

    sitemap = ET.parse(ROOT / 'sitemap.xml')
    locs = sorted(el.text for el in sitemap.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'))
    if locs != sorted(indexable):
        errors.append(f'sitemap.xml does not match the indexable pages: {sorted(set(locs) ^ set(indexable))}')

    manifest = json.loads((ROOT / 'manifest.webmanifest').read_text(encoding='utf-8'))
    sizes = {icon['sizes'] for icon in manifest.get('icons', [])}
    if not {'192x192', '512x512'} <= sizes or not manifest.get('start_url') or manifest.get('display') not in ('standalone', 'minimal-ui'):
        errors.append('manifest.webmanifest is not installable (needs 192 and 512 icons, start_url and display)')
    for icon in manifest.get('icons', []):
        if not resolve(icon['src']):
            errors.append(f'manifest icon missing: {icon["src"]}')
    if not (ROOT / 'sw.js').is_file() or not (ROOT / '404.html').is_file():
        errors.append('sw.js or 404.html is missing')

    if errors:
        print('FAIL\n' + '\n'.join(errors))
        sys.exit(1)
    print(f'PASS: {len(pages)} pages ({len(indexable)} indexable); links, images, metadata, structured data, '
          'sitemap, manifest and WhatsApp numbers.')


if __name__ == '__main__':
    main()

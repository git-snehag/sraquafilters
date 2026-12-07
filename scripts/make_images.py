"""Create the resized WebP files that the pages use, from the masters in source-assets/.

Run after replacing a master image: python3 scripts/make_images.py
Needs Pillow (pip install Pillow). The Cloudflare build does not run this script;
commit the generated files in dist/assets/.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'source-assets'
OUT = ROOT / 'dist' / 'assets'
PRODUCTS = ['aqua-era-silk', 'postik-p51', 'newdrop-leo', 'aqua-shine', 'purala-supra', 'dolphin']


def save_webp(image, path, width, quality=80):
    height = round(image.height * width / image.width)
    resized = image.resize((width, height), Image.LANCZOS)
    resized.save(path, 'WEBP', quality=quality, method=6)
    print(f'{path.relative_to(ROOT)}  {width}x{height}  {path.stat().st_size // 1024} KB')


def main():
    logo = Image.open(SRC / 'sr-aqua-solid-navy-text-base-v19.png').convert('RGBA')
    for width in (240, 400, 720):
        save_webp(logo, OUT / f'sr-aqua-logo-v19-{width}.webp', width, quality=85)

    # The droplet alone (no wordmark) for the compact page header.
    top = logo.crop((0, 0, logo.width, 945))
    left, upper, right, lower = top.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    mark = logo.crop((left - 8, upper - 8, right + 8, lower + 8))
    save_webp(mark, OUT / 'sr-aqua-mark-v1-100.webp', 100, quality=85)

    # Real photos from the shop, used on the home page.
    for name in ('showroom-selection', 'filter-service'):
        photo = Image.open(SRC / 'products' / f'{name}.jpg').convert('RGB')
        save_webp(photo, OUT / f'{name}-600.webp', 600, quality=78)

    for slug in PRODUCTS:
        master = Image.open(SRC / 'products' / f'{slug}-clean.png').convert('RGB')
        save_webp(master, OUT / 'products' / f'{slug}-clean-400.webp', 400, quality=80)

    banner = Image.open(SRC / 'shop-banner.jpg').convert('RGB')
    for width in (800, 1200):
        save_webp(banner, OUT / f'shop-banner-{width}.webp', width, quality=80)


if __name__ == '__main__':
    main()

"""Create the water-drop SVGs that decorate the pages, in dist/assets/.

    python3 scripts/make_water_marks.py

The drops are clear aqua with a white shine and no grey rims, so nothing reads as
an oil or grease spot. dist/style.css places them around product photos and in
empty corners, never behind text or the Call / WhatsApp buttons.

The assets are cached for a week (see dist/_headers). If you change a drawing,
bump VERSION so browsers fetch the new file, and update the names in style.css.
"""
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist' / 'assets'
VERSION = 'v1'
TILE_W, TILE_H = 240, 480  # the rising layer repeats this tile

GRADIENT = ('<linearGradient id="dg" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#e6fafa"/><stop offset=".55" stop-color="#a9e4e5"/>'
            '<stop offset="1" stop-color="#6cc8cc"/></linearGradient>')
DROP = 'M0 -10C3 -5.6 6.6 -1.6 6.6 2.6A6.6 6.6 0 0 1 -6.6 2.6C-6.6 -1.6 -3 -5.6 0 -10Z'


def svg(width, height, body, view=None):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="{view or f"0 0 {width} {height}"}"><defs>{GRADIENT}</defs>{body}</svg>\n')


def drop(x, y, scale, rotate=0, opacity=.85, stroke=.7):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rotate:.0f}) scale({scale:.2f})" opacity="{opacity}">'
            f'<path d="{DROP}" fill="url(#dg)" stroke="#4fbec3" stroke-opacity=".55" stroke-width="{stroke / scale:.2f}"/>'
            '<path d="M-3.6 2A3.9 3.9 0 0 0 -1.4 5.8" fill="none" stroke="#fff" stroke-width="1.4" stroke-linecap="round"/>'
            '<circle cx="-2.6" cy="-1.6" r=".9" fill="#fff"/></g>')


def scatter(count, sizes, pad, seed, gap):
    """Place drops on the tile without overlaps (fixed seed, so the drawing never changes by itself)."""
    rnd = random.Random(seed)
    items, tries = [], 0
    while len(items) < count and tries < 8000:
        tries += 1
        r = rnd.choice(sizes)
        x, y = rnd.uniform(r + pad, TILE_W - r - pad), rnd.uniform(r + pad, TILE_H - r - pad)
        if all((x - a) ** 2 + (y - b) ** 2 > (r + c + gap) ** 2 for a, b, c in items):
            items.append((x, y, r))
    return items


def main():
    tilt = random.Random(23)
    tile = ''.join(drop(x, y, r / 9, tilt.uniform(-12, 12)) for x, y, r in scatter(11, [8, 10, 13, 16, 20], 14, 23, 22))
    corner = drop(50, 28, 2.2, 8, .95) + drop(22, 38, 1.4, -10, .9) + drop(33, 12, .9, 4, .9)
    rings = ''.join(f'<ellipse cx="260" cy="330" rx="{rx}" ry="{rx * .3:.1f}" fill="none" stroke="#2aa9b0" '
                    f'stroke-opacity="{opacity}" stroke-width="2"/>'
                    for rx, opacity in [(34, .5), (74, .38), (122, .27), (178, .17), (240, .1)])
    falling = ('<g transform="translate(260 212) scale(5.4)">'
               f'<path d="{DROP}" fill="url(#dg)" stroke="#4fbec3" stroke-opacity=".6" stroke-width=".3"/>'
               '<path d="M-3.6 2A3.9 3.9 0 0 0 -1.4 5.8" fill="none" stroke="#fff" stroke-width="1.1" stroke-linecap="round"/>'
               '<circle cx="-2.6" cy="-1.6" r=".8" fill="#fff"/></g>')
    files = {
        f'water-drops-{VERSION}.svg': svg(TILE_W, TILE_H, tile),  # rising layer around product photos
        f'water-drops-corner-{VERSION}.svg': svg(72, 56, corner),  # small cluster in an empty corner
        f'water-ripple-{VERSION}.svg': svg(500, 270, rings + falling, view='10 140 500 270'),  # section divider
    }
    for name, text in files.items():
        (OUT / name).write_text(text, encoding='utf-8')
        print(f'dist/assets/{name}  {len(text.encode()) // 1024 + 1} KB')


if __name__ == '__main__':
    main()

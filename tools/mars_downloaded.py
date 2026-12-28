"""Five more aliens for Mars_Ruins, from sprites other OpenXcom modders made (called by tftd_import.py).

The sprites are their authors' work, so they are not in this repository: download them (SOURCES below) into one
folder, in any layout, and give it with --sprites. This makes, inside the mod's ignored folders:
  - Resources/Aliens/*_SHEET.png: the unit sprites (the Sentinel's green turned into the ruins' rust)
  - Resources/Aliens/*_BIG.png, *_FLOOR.png: the corpses; the Pharaoh, who has none, lies in his cape
  - Resources/Aliens/*_CPAL.png, *_INV.png: the Ufopaedia and inventory pictures
  - SOUND/MARS_PHARAOH_DEATH.wav, MARS_MINOTAUR_AGGRO.wav
"""
import os
import sys

SOURCES = """  Pharaoh, Minotaur, Scorpoid: The X-Com Files by Solarius Scorch and its contributors, CC BY-NC
    https://github.com/SolariusScorch/XComFiles
  Mars Crawler: X-Mars / Mars-com by Nord
    https://openxcom.org/forum/index.php?topic=12255.0 , https://mod.io/g/openxcom/m/mars-com
  Sentinel: The Martian, arms by Duke_Falcon and Robin
    https://openxcom.org/forum/index.php?topic=9337.0"""

# name: (unit sheet, inventory corpse, floor corpse(s), figure for the Ufopaedia, ready-made autopsy picture)
ALIENS = {
    'PHARAOH': ('PHARAOH.png', None, None, 'inventory_PHARAOH.png', None),
    'MINOTAUR': ('MINOTAUR.png', 'bigob_MINOTAUR.png', 'floorob_MINOTAUR.png', 'inventory_MINOTAUR.png', 'ufopedia_MINOTAUR_AUTOPSY.png'),
    'SCORPOID': ('SCORPOID.png', 'bigob_SCORPOID.png', 'floorob_SCORPOID.png', 'inventory_SCORPOID.png', None),
    'SENTINEL': ('Unit_Sentinel.png', 'BigOb_Sentinel.png', 'FloorOb_Sentinel.png', None, None),
    'MARS_CRAWLER': ('crawler_sheet.png', None, 'floorobs_crawler.png', 'up_crawler.png', 'up_crawler.png'),
}
SOUND_FILES = {'PHARAOH_DEATH': 'PharaohDeath.wav', 'MINOTAUR_AGGRO': 'Minotaur_aggro.wav'}
SIZES = {'PHARAOH': (512, 720), 'MINOTAUR': (512, 680), 'SCORPOID': (512, 680), 'SENTINEL': (512, 280), 'MARS_CRAWLER': (256, 840)}
HAS_INVENTORY = ('PHARAOH', 'SCORPOID')
RUST_BANDS = (1, 5, 6, 10)   # UFO's browns, oranges and sandstone, as in tftd_import.py


def find_all(folder):
    """The files wanted, wherever they lie in the folder."""
    wanted = {f for a in ALIENS.values() for f in a if f} | set(SOUND_FILES.values())
    found = {}
    for root, dirs, files in os.walk(folder):
        dirs.sort()
        for f in files:
            if f in wanted:
                found.setdefault(f, os.path.join(root, f))
    missing = sorted(wanted - set(found))
    if missing:
        sys.exit('Mars_Ruins: %s not found under %s.\nDownload the sprites and give their folder with --sprites:\n%s'
                 % (', '.join(missing), os.path.abspath(folder), SOURCES))
    return found


def rust(pal):
    """Colour map: greens become rust of the same brightness, in bands that shade well at night."""
    out = list(range(256))
    pool = [b * 16 + i for b in RUST_BANDS for i in range(16) if b * 16 + i]
    for i, (r, g, b) in enumerate(pal[:240]):
        if i and g > r * 1.15 and g > b * 1.15:
            lum = 0.3 * r + 0.59 * g + 0.11 * b
            want = (min(255, lum * 1.7 + 12), lum * 0.85, lum * 0.4)
            out[i] = min(pool, key=lambda c: sum((x - y) ** 2 for x, y in zip(want, pal[c])))
    return out


def run(t, folder, mod, pal, save_picture, back):
    """save_picture(RGB image, file name without _CPAL.png); back: the Ufopaedia's own background."""
    from PIL import Image, ImageDraw
    src = find_all(folder)
    out = os.path.join(mod, 'Resources', 'Aliens')
    flat = [v for c in pal for v in c]
    same, rusty = list(range(256)), rust(pal)

    def indexed(name, mapping=same):
        im = Image.open(src[name])
        if im.mode != 'P':
            sys.exit(name + ' is not a palette picture')
        clear = im.info.get('transparency')
        clear = {i for i, a in enumerate(clear) if a < 128} if isinstance(clear, bytes) else set()
        own = im.getpalette() + [0] * 768
        final = list(mapping)
        for c in range(240, 256):       # greys only OXCE has there: the nearest of UFO's own greys
            final[c] = min(range(1, 16), key=lambda i: sum((own[3 * c + k] - pal[i][k]) ** 2 for k in range(3)))
        im = Image.frombytes('P', im.size, bytes(final[c] if c and c not in clear else 0 for c in im.tobytes()))
        im.putpalette(flat)
        return im

    def save(im, name):
        im.save(os.path.join(out, name + '.png'), transparency=0)

    def rgba(im):
        a = im.convert('RGBA')
        a.putalpha(Image.frombytes('L', im.size, bytes(255 if c else 0 for c in im.tobytes())))
        return a

    def cut(im):
        return im.crop(im.getchannel('A').getbbox())

    def to_battle(im, size):
        """An RGBA figure as a sprite in the battlescape palette, centred at the bottom."""
        im.thumbnail(size, Image.Resampling.LANCZOS)
        res = Image.new('P', size, 0)
        res.putpalette(flat)
        x0, y0 = (size[0] - im.width) // 2, size[1] - im.height
        for y in range(im.height):
            for x in range(im.width):
                *c, a = im.getpixel((x, y))
                if a > 127:
                    res.putpixel((x0 + x, y0 + y), min(range(1, 240), key=lambda i: sum((p - q) ** 2 for p, q in zip(c, pal[i]))))
        return res

    def double(im):
        """Twice the size with smooth diagonals (EPX)."""
        w, h = im.size
        px, res = im.load(), Image.new('RGBA', (2 * w, 2 * h))
        for y in range(h):
            for x in range(w):
                p = px[x, y]
                a = px[x, y - 1] if y else p
                b = px[x + 1, y] if x < w - 1 else p
                c = px[x - 1, y] if x else p
                d = px[x, y + 1] if y < h - 1 else p
                res.putpixel((2 * x, 2 * y), a if c == a and c != d and a != b else p)
                res.putpixel((2 * x + 1, 2 * y), b if a == b and a != c and b != d else p)
                res.putpixel((2 * x, 2 * y + 1), c if d == c and d != b and c != a else p)
                res.putpixel((2 * x + 1, 2 * y + 1), d if b == d and b != a and d != c else p)
        return res

    X0, Y0, X1, Y1 = 27, 34, 161, 200    # where the page has its picture; the text is on the right

    def article(figure, tray):
        """The figure on the left of the page: on a dusty evening, or on a steel tray for an autopsy."""
        panel = Image.new('RGB', (X1 - X0, Y1 - Y0))
        d = ImageDraw.Draw(panel)
        w, h = panel.size
        for y in range(h):
            k = y / (h - 1)
            a, b = ((150, 146, 150), (92, 90, 98)) if tray else ((34, 14, 12), (214, 132, 66))
            d.line([(0, y), (w, y)], fill=tuple(int(p + (q - p) * k) for p, q in zip(a, b)))
        half = figure.width // 2
        if tray:
            d.rectangle((3, 3, w - 4, h - 4), outline=(196, 194, 200))
            d.rectangle((6, 6, w - 7, h - 7), outline=(70, 68, 76))
            for x in range(19, w - 10, 24):
                for y in range(18, h - 10, 24):
                    d.line([(x, y), (x + 1, y)], fill=(60, 58, 66))
            y = (h - figure.height) // 2
        else:
            d.ellipse((-35, h - 35, w + 35, h + 40), fill=(120, 58, 30))
            d.ellipse((w // 2 - half, h - 24, w // 2 + half, h - 10), fill=(74, 34, 20))
            y = h - 16 - figure.height
        panel.paste(figure.convert('RGB'), (w // 2 - half, y), figure.getchannel('A'))
        return page(panel)

    def page(panel):
        im = back.convert('RGB')
        im.paste(panel, (X0, Y0))
        return im

    for name, (sheet, big, floor, figure, autopsy) in ALIENS.items():
        mapping = rusty if name == 'SENTINEL' else same
        units = indexed(sheet, mapping)
        if units.size != SIZES[name]:
            sys.exit('%s: %dx%d, expected %dx%d' % ((sheet,) + units.size + SIZES[name]))
        save(units, name + '_SHEET')

        def frame(n):
            x, y = n % (units.width // 32) * 32, n // (units.width // 32) * 40
            return units.crop((x, y, x + 32, y + 40))
        if name == 'SENTINEL':          # facing the reader; its arms are part of the body
            figure = cut(double(double(rgba(frame(16 + 3)))))
        else:
            figure = Image.open(src[figure]).convert('RGBA')
            if name == 'MARS_CRAWLER':  # without the notes of the autopsy picture
                figure.putdata([(r, g, b, 0 if g > r and g > b + 40 else a) for r, g, b, a in figure.getdata()])
            if name in HAS_INVENTORY:
                save(indexed(ALIENS[name][3]), name + '_INV')
            figure = cut(figure)
        if name == 'PHARAOH':           # no corpse of his own: the figure of the inventory, and it fallen over
            save(to_battle(figure.copy(), (32, 46)).crop((0, -2, 32, 46)), 'PHARAOH_BIG')
            fallen = Image.new('P', (32, 40), 0)
            fallen.putpalette(flat)
            body = frame(264).crop(rgba(frame(264)).getbbox()).rotate(90, expand=True)
            fallen.paste(body, ((32 - body.width) // 2, 39 - body.height))
            save(fallen, 'PHARAOH_FLOOR')
        elif name == 'MARS_CRAWLER':
            strip = indexed(floor)
            for i in range(4):
                save(strip.crop((32 * i, 0, 32 * i + 32, 40)), 'MARS_CRAWLER_FLOOR%d' % (i + 1))
        else:
            save(indexed(big, mapping), name + '_BIG')
            save(indexed(floor, mapping), name + '_FLOOR')
        save_picture(article(figure, False), name)
        if name == 'MINOTAUR':
            body = Image.open(src[autopsy]).convert('RGBA')
            body = cut(body).convert('RGB')
            body = body.resize((body.width * (Y1 - Y0) // body.height, Y1 - Y0), Image.Resampling.LANCZOS)
            left = (body.width - (X1 - X0)) * 2 // 3     # the trunk and one arm
            save_picture(page(body.crop((left, 0, left + X1 - X0, Y1 - Y0))), name + '_AUTOPSY')
        else:
            body = figure.rotate(180) if name == 'SCORPOID' else figure
            if name == 'SENTINEL':
                body = cut(double(double(rgba(indexed(floor, mapping)))))
            elif name == 'MARS_CRAWLER':
                body = cut(Image.open(src[autopsy]).convert('RGBA'))
            save_picture(article(body, True), name + '_AUTOPSY')
    for name, f in SOUND_FILES.items():
        t.write(os.path.join(mod, 'SOUND', 'MARS_%s.wav' % name), t.read(src[f]))
    print('Mars_Ruins: %d aliens from other mods. Credits:\n%s' % (len(ALIENS), SOURCES))

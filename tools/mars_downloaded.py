"""Eight more aliens for Mars_Ruins, from sprites other OpenXcom modders made (called by tftd_import.py).

The sprites are their authors' work, so they are not in this repository: download them (SOURCES below) into one
folder, in any layout, and give it with --sprites. This makes, inside the mod's ignored folders:
  - Resources/Aliens/*_SHEET.png: the unit sprites (the Sentinel's green and the Grasper's pink turned into rust and dusty red)
  - Resources/Aliens/*_BIG.png, *_FLOOR.png: the corpses; the Calcium Man and the Ethereal Regent have none and get
    one from their other pictures
  - Resources/Aliens/*_CPAL.png, *_INV.png: the Ufopaedia and inventory pictures
"""
import os
import sys

SOURCES = """  Scorpoid, Ethereal Legate and Grand Master (Brain_322, Finnik): The X-Com Files by Solarius Scorch and its contributors, CC BY-NC
    https://github.com/SolariusScorch/XComFiles
  Mars Crawler: X-Mars / Mars-com by Nord
    https://openxcom.org/forum/index.php?topic=12255.0 , https://mod.io/g/openxcom/m/mars-com
  Sentinel: The Martian, arms by Duke_Falcon and Robin
    https://openxcom.org/forum/index.php?topic=9337.0
  Grasper: The Martian; Calcium Man: Gifty, converted by The Martian; Ethereal Regent ("ethereal-leader-1" and "2"):
  Jackstraw2323, from War of Shadows, posted by The Martian
    https://openxcom.org/forum/index.php?topic=4960.0"""

# name: (unit sheet, inventory corpse, floor corpse(s), figure for the Ufopaedia, ready-made autopsy picture)
ALIENS = {
    'REGENT': ('54471_ethereal-leader-1.png', None, None, '54473_ethereal-leader-2.png', None),
    'SCORPOID': ('SCORPOID.png', 'bigob_SCORPOID.png', 'floorob_SCORPOID.png', 'inventory_SCORPOID.png', None),
    'SENTINEL': ('Unit_Sentinel.png', 'BigOb_Sentinel.png', 'FloorOb_Sentinel.png', None, None),
    'MARS_CRAWLER': ('crawler_sheet.png', None, 'floorobs_crawler.png', 'up_crawler.png', 'up_crawler.png'),
    'GRASPER': ('Unit_Grasper.png', 'BigOb_Grasper.png', 'FloorOb_Grasper.png', 'Inventory_Grasper.png', None),
    'CALCIUM_MAN': ('54466_Calcium_Man_16Rows.png', None, None, None, None),
    'GRAND_MASTER': ('ETHEREAL_GRAND_MASTER.png', 'bigob_ETHEREAL_GRAND_MASTER.png', 'floorob_ETHEREAL_GRAND_MASTER.png',
                     'inventory_ETHEREAL_GRAND_MASTER.png', None),
    'LEGATE': ('ETHEREAL_LEGATE.png', 'bigob_ETHEREAL_LEGATE.png', 'floorob_ETHEREAL_LEGATE.png', 'inventory_ETHEREAL_LEGATE.png', None),
}
SOUND_FILES = {}
SIZES = {'REGENT_ROBED': (256, 480), 'REGENT': (256, 400), 'SCORPOID': (512, 680), 'SENTINEL': (512, 280), 'MARS_CRAWLER': (256, 840),
         'GRASPER': (256, 200), 'CALCIUM_MAN': (512, 680), 'GRAND_MASTER': (512, 200), 'LEGATE': (512, 200)}
HAS_INVENTORY = ('SCORPOID', 'GRAND_MASTER', 'LEGATE')
# The Regent has two lives: robed, ending as the being in the robe stands up, and that being. Pictures of each death:
# (a third sheet, a crystal it becomes in the end, is not used)
REGENT_DEATHS = (18, 8)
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


def dusty_red(pal):
    """Colour map for the Grasper: its pink flesh in UFO's darker reds, its tentacles and blood brown."""
    out = list(range(256))
    for i, (r, g, b) in enumerate(pal[:240]):
        if i:
            flesh = r >= max(g, b)
            out[i] = 2 * 16 + min(15, (i & 15) + 4) if flesh else 5 * 16 + max(8, i & 15)
    return out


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
    same = list(range(256))
    # the Legate's body on the floor is still golden: as white as its robe
    white = [5 * 16 + (c & 15) if c >> 4 == 9 else c for c in same]
    colours = {'SENTINEL': rust(pal), 'GRASPER': dusty_red(pal), 'LEGATE': white,
               'REGENT': [0 if c >> 4 in (3, 4) else c for c in same]}     # traces of the green background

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
        mapping = colours.get(name, same)
        units = indexed(sheet, mapping)
        if name == 'REGENT':
            robed, units = units, indexed(figure, mapping).crop((0, 0) + SIZES[name])
            if robed.size != SIZES['REGENT_ROBED']:
                sys.exit(sheet + ' has another size')
            save(robed, 'REGENT_ROBED_SHEET')
        if units.size != SIZES[name]:
            sys.exit('%s: %dx%d, expected %dx%d' % ((sheet,) + units.size + SIZES[name]))
        save(units, name + '_SHEET')

        def frame(n):
            x, y = n % (units.width // 32) * 32, n // (units.width // 32) * 40
            return units.crop((x, y, x + 32, y + 40))
        if name == 'REGENT':
            figure = cut(double(double(rgba(robed.crop((96, 0, 128, 40))))))
        elif name == 'SENTINEL':        # facing the reader; its arms are part of the body
            figure = cut(double(double(rgba(frame(16 + 3)))))
        elif name == 'CALCIUM_MAN':     # legs, right arm, body, left arm
            figure = rgba(frame(16 + 3))
            for part in (8 + 3, 32 + 3, 0 + 3):
                figure.alpha_composite(rgba(frame(part)))
            figure = cut(double(double(figure)))
        else:
            figure = Image.open(src[figure]).convert('RGBA') if name == 'MARS_CRAWLER' else rgba(indexed(figure, mapping))
            if name == 'MARS_CRAWLER':  # without the notes of the autopsy picture
                figure.putdata([(r, g, b, 0 if g > r and g > b + 40 else a) for r, g, b, a in figure.getdata()])
            if name in HAS_INVENTORY:
                save(indexed(ALIENS[name][3]), name + '_INV')
            figure = cut(figure)
        if name == 'REGENT':            # its body lies as it died, the ring of light around its head gone out
            dead = frame(72 + REGENT_DEATHS[1] - 1)
            dead = Image.frombytes('P', dead.size, bytes(0 if c >> 4 in (8, 13) else c for c in dead.tobytes()))
            dead.putpalette(flat)
            body = dead.crop(rgba(dead).getbbox())
            save(to_battle(cut(double(rgba(dead))), (32, 46)).crop((0, -2, 32, 46)), name + '_BIG')
            body = body.rotate(90, expand=True)
            fallen = Image.new('P', (32, 40), 0)
            fallen.putpalette(flat)
            fallen.paste(body, ((32 - body.width) // 2, 39 - body.height))
            save(fallen, name + '_FLOOR')
        elif big is None and floor is None:   # no corpse of its own: the figure standing, and fallen over
            save(to_battle(figure.copy(), (32, 46)).crop((0, -2, 32, 46)), name + '_BIG')
            fallen = Image.new('P', (32, 40), 0)
            fallen.putpalette(flat)
            body = frame(264).crop(rgba(frame(264)).getbbox()).rotate(90, expand=True)
            fallen.paste(body, ((32 - body.width) // 2, 39 - body.height))
            save(fallen, name + '_FLOOR')
        elif name == 'MARS_CRAWLER':
            strip = indexed(floor)
            for i in range(4):
                save(strip.crop((32 * i, 0, 32 * i + 32, 40)), 'MARS_CRAWLER_FLOOR%d' % (i + 1))
        else:
            save(indexed(big, mapping), name + '_BIG')
            save(indexed(floor, mapping), name + '_FLOOR')
        if name == 'LEGATE':            # no pages of its own
            continue
        save_picture(article(figure, False), name)
        if name in ('CALCIUM_MAN', 'GRAND_MASTER'):     # met only in the last mission: no autopsies
            continue
        body = figure.rotate(180) if name == 'SCORPOID' else figure
        if name == 'REGENT':
            body = cut(double(double(rgba(frame(3)))))
        elif name == 'SENTINEL':
            body = cut(double(double(rgba(indexed(floor, mapping)))))
        elif name == 'GRASPER':
            body = cut(double(double(rgba(indexed(big, mapping)))))
            body.thumbnail((116, 150), Image.Resampling.LANCZOS)
        elif name == 'MARS_CRAWLER':
            body = cut(Image.open(src[autopsy]).convert('RGBA'))
        save_picture(article(body, True), name + '_AUTOPSY')
    for name, f in SOUND_FILES.items():
        t.write(os.path.join(mod, 'SOUND', 'MARS_%s.wav' % name), t.read(src[f]))
    print('Mars_Ruins: %d aliens from other mods. Credits:\n%s' % (len(ALIENS), SOURCES))

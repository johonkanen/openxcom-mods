"""The old colony's guardians for Mars_Ruins, from your own copy of Terror from the Deep (called by tftd_import.py).

TFTD's Aquatoid, Tasoth and Triscene in the rust and sandstone of the ruins, its Tentaculat and Bio-Drone close to
their own colours, as files for the mod:
  - UNITS/MR_*.PCK/TAB: the unit sprites
  - Resources/Aliens/*_BIG.png, *_FLOOR.png: the corpses (inventory and floor)
  - Resources/Aliens/*_CPAL.png: the Ufopaedia pictures, the sea in them turned to dust and amber
  - SOUND/MARS_*.wav: their voices and steps
All of it is derived from TFTD's files, so none of it is in this repository.
"""
import os
import sys

import mars_downloaded

HERE = os.path.dirname(os.path.abspath(__file__))
PEDIA_BACKGROUND = os.path.join(HERE, '..', '..', 'OXCE', 'bin', 'standard', 'xcom1', 'Resources', 'Extended', 'Pedia',
                                'PAL_UFOPAEDIA', 'background-ufo.png')
# name: (TFTD sprite sheet, ruin colours, inventory corpse, floor corpses, Ufopaedia picture, autopsy picture)
ALIENS = {
    'AQUATOID': ('AQUA', True, 46, (42,), 'UP006', 'UP007'),
    'TASOTH': ('TASOTHS', True, 48, (44,), 'UP012', 'UP053'),
    'TRISCENE': ('TRISCEN', True, None, (52, 55, 54, 53), 'UP017', 'UP029'),
    'TENTACULAT': ('TENTAC', False, 53, (49,), 'UP015', 'UP016'),
    'BIODRONE': ('BIODRON', False, 51, (47,), 'UP070', 'UP071'),
}
# mod sound: TFTD battlescape sound (BATTLE.CAT in OXCE's xcom2 rules); numbered in this order from SOUND_BASE
SOUND_BASE = 200
SOUNDS = [('AQUATOID_DEATH', 50), ('TASOTH_DEATH', 54), ('TRISCENE_DEATH', 58), ('TRISCENE_MOVE', 62),
          ('TENTACULAT_DEATH', 52), ('TENTACULAT_MOVE', 64), ('BIODRONE_DEATH', 57), ('BIODRONE_MOVE', 66),
          ('TRISCENE_BITE', 44), ('TENTACULAT_TOUCH', 42), ('BIODRONE_FIRE', 36), ('SCORPOID_DEATH', 53)]  # TFTD's Lobsterman


def sample_entry(index):
    """TFTD BATTLE.CAT index -> SAMPLE.CAT entry (xcom2 vars.rul: 49-96, then 99-117)."""
    return 49 + index if index < 48 else 99 + index - 48


def all_sounds():
    return [n for n, _ in SOUNDS] + list(mars_downloaded.SOUND_FILES)


def sound(name):
    return SOUND_BASE + all_sounds().index(name)


def decode_bdy(data):
    """A 320x200 BDY picture: runs that end at the edge of a row."""
    px = bytearray(320 * 200)
    x = y = p = 0
    while p < len(data) and y < 200:
        n = data[p]
        p += 1
        if n >= 129:
            run = bytes([data[p]]) * (257 - n)
            p += 1
        else:
            run = data[p:p + n + 1]
            p += n + 1
        row = y
        for v in run:
            if y != row or y >= 200:
                break
            px[y * 320 + x] = v
            x += 1
            if x == 320:
                x, y = 0, y + 1
    return px


def warm(c, whole):
    """Sea colours as rust and amber; whole: the creature too, else only what is blue or green."""
    r, g, b = c
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    rust = (min(255, lum * 1.25 + 6), lum * 0.68, lum * 0.36)
    k = min(1.0, max(0.0, (max(g, b) - r) / 40)) if not whole else max(0.6, min(1.0, 0.6 + (max(g, b) - r) / 60))
    return tuple(int(k * w + (1 - k) * o) for w, o in zip(rust, c))


def run(t, tftd, ufo, mod, mappings, tftd_pal, ufo_pal, downloaded):
    """t: the tftd_import module; mappings: palette maps by tint (None, 'mars'); downloaded: see mars_downloaded.py."""
    try:
        from PIL import Image
    except ImportError:
        sys.exit('Mars_Ruins needs Pillow for its alien pictures (pip install pillow)')
    out = os.path.join(mod, 'Resources', 'Aliens')
    os.makedirs(out, exist_ok=True)
    flat = [v for c in ufo_pal for v in c]

    def frames(name, height):
        return t.decode_pck(t.read(t.need(tftd, 'UNITS', name + '.PCK')), t.read(t.need(tftd, 'UNITS', name + '.TAB')), 32, height)

    def sprite(frame, height, mapping, name):
        im = Image.frombytes('P', (32, height), bytes(mapping[c] if c else 0 for c in frame))
        im.putpalette(flat)
        im.save(os.path.join(out, name + '.png'), transparency=0)

    big, floor = frames('BIGOBS', 48), frames('FLOOROB', 40)
    pals = t.read(t.need(tftd, 'GEODATA', 'PALETTES.DAT'))
    pedia = [tuple(min(255, 4 * v) for v in pals[774 + 3 * i:777 + 3 * i]) for i in range(256)]
    pals = t.read(t.need(ufo, 'GEODATA', 'PALETTES.DAT'))
    ufo_pedia = [tuple(min(255, 4 * v) for v in pals[3 * 774 + 3 * i:3 * 774 + 3 * i + 3]) for i in range(256)]
    back = Image.open(PEDIA_BACKGROUND).convert('RGB') if os.path.exists(PEDIA_BACKGROUND) else Image.new('RGB', (320, 200))

    def picture(src, whole, name):
        """The picture over UFO's own article background. Colours 208-255 stay UFO's, for the text, buttons and cursor."""
        im = back.copy()
        colours = [warm(c, whole) for c in pedia]
        px = im.load()
        for i, c in enumerate(decode_bdy(t.read(t.need(tftd, 'GEOGRAPH', src + '.BDY')))):
            if c:
                px[i % 320, i // 320] = colours[c]
        save_picture(im, name)

    def save_picture(im, name):
        q = im.quantize(207, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        pal = (q.getpalette() + [0] * 768)[:207 * 3]
        final = Image.frombytes('P', q.size, bytes(c + 1 for c in q.tobytes()))
        final.putpalette([0, 0, 0] + pal + [v for c in ufo_pedia[208:] for v in c])
        final.save(os.path.join(out, name + '_CPAL.png'))

    for name, (sheet, ruin, big_corpse, floor_corpses, live, autopsy) in ALIENS.items():
        mapping = mappings['mars' if ruin else None]
        t.write(os.path.join(mod, 'UNITS', 'MR_' + sheet + '.PCK'), t.remap_pck(t.read(t.need(tftd, 'UNITS', sheet + '.PCK')), mapping))
        t.write(os.path.join(mod, 'UNITS', 'MR_' + sheet + '.TAB'), t.read(t.need(tftd, 'UNITS', sheet + '.TAB')))
        if big_corpse is not None:
            sprite(big[big_corpse], 48, mapping, name + '_BIG')
        for i, f in enumerate(floor_corpses):
            sprite(floor[f], 40, mapping, name + '_FLOOR' + (str(i + 1) if len(floor_corpses) > 1 else ''))
        picture(live, ruin, name)
        picture(autopsy, ruin, name + '_AUTOPSY')
    cat = t.read(t.need(tftd, 'SOUND', 'SAMPLE.CAT'))
    entries = t.cat_entries(cat)
    for name, index in SOUNDS:
        t.write(os.path.join(mod, 'SOUND', 'MARS_%s.wav' % name), t.tftd_wav(cat, entries[sample_entry(index)]))
    print('Mars_Ruins: %d aliens, %d sounds' % (len(ALIENS), len(SOUNDS)))
    mars_downloaded.run(t, downloaded, mod, ufo_pal, save_picture, back)

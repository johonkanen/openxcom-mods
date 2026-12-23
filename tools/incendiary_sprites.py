#!/usr/bin/env python3
"""Make the orange incendiary sprites for Incendiary_Grenade from your own copy of UFO.

    python3 tools/incendiary_sprites.py --ufo <your UFO folder>

Recolours UFO's HE grenade (inventory, floor and in-hand sprites) blaster bomb, alien grenade
and stun bomb (inventory and floor) from their grey / pale ramps to the battlescape palette's orange ramp, and writes 8-bit PNGs with UFO's
battlescape palette to Incendiary_Grenade/Resources/. The PNGs are derived from UFO's graphics, so they are
not in this repository (see .gitignore).
"""
import argparse
import os
import struct
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit('needs Pillow (pip install pillow)')

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Incendiary_Grenade', 'Resources')

GREY_TO_ORANGE = {i: 17 + (i - 5) for i in range(5, 13)}      # grenade greys b0..34 -> ecb400..7c2400
PALE_TO_ORANGE = {80 + k: 16 + k for k in range(14)}          # blaster bomb f8f8f8..34201c -> fcd000..380000
ALIEN_TO_ORANGE = {**{80 + k: 14 + k for k in range(4, 14)}, **{104 + k: 17 + k for k in range(6)}}  # alien grenade
STUN_TO_ORANGE = {181 + k: 16 + k for k in range(10)}         # stun bomb


def battle_palette(ufo):
    pal = open(os.path.join(ufo, 'GEODATA', 'PALETTES.DAT'), 'rb').read()
    return bytes(min(255, c * 4) for c in pal[4 * 774:4 * 774 + 768])


def frames(ufo, name, w, h):
    pck = open(os.path.join(ufo, 'UNITS', name + '.PCK'), 'rb').read()
    tab = open(os.path.join(ufo, 'UNITS', name + '.TAB'), 'rb').read()
    offs = [struct.unpack('<H', tab[i:i + 2])[0] for i in range(0, len(tab), 2)] + [len(pck)]
    out = []
    for a, b in zip(offs, offs[1:]):
        px = bytearray(w * h)
        d = pck[a:b]
        pos, i = d[0] * w, 1
        while i < len(d) and d[i] != 0xFF:
            if d[i] == 0xFE:
                pos += d[i + 1]
                i += 2
                continue
            if pos < len(px):
                px[pos] = d[i]
            pos += 1
            i += 1
        out.append(px)
    return out


def save(px, w, h, recolour, pal, name):
    px = bytes(recolour.get(c, c) for c in px)
    im = Image.frombytes('P', (w, h), px)
    im.putpalette(pal)
    im.save(os.path.join(OUT, name), transparency=0)
    print('wrote Resources/' + name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--ufo', required=True, help='UFO game folder (with GEODATA and UNITS)')
    a = ap.parse_args()
    pal = battle_palette(a.ufo)
    big = frames(a.ufo, 'BIGOBS', 32, 48)
    flo = frames(a.ufo, 'FLOOROB', 32, 40)
    hand = frames(a.ufo, 'HANDOB', 32, 40)
    os.makedirs(OUT, exist_ok=True)
    save(big[19], 32, 48, GREY_TO_ORANGE, pal, 'INC_GRENADE_BIG.png')
    save(flo[19], 32, 40, GREY_TO_ORANGE, pal, 'INC_GRENADE_FLOOR.png')
    for d in range(8):                      # in-hand grenade, one frame per facing (UFO's HANDOB 120-127)
        save(hand[120 + d], 32, 40, GREY_TO_ORANGE, pal, 'INC_GRENADE_HAND_%d.png' % d)
    save(big[36], 32, 48, PALE_TO_ORANGE, pal, 'INC_BLASTER_BOMB_BIG.png')
    save(flo[35], 32, 40, PALE_TO_ORANGE, pal, 'INC_BLASTER_BOMB_FLOOR.png')
    save(big[39], 32, 48, ALIEN_TO_ORANGE, pal, 'INC_ALIEN_GRENADE_BIG.png')
    save(flo[38], 32, 40, ALIEN_TO_ORANGE, pal, 'INC_ALIEN_GRENADE_FLOOR.png')
    save(big[38], 32, 48, STUN_TO_ORANGE, pal, 'INC_SMALL_BOMB_BIG.png')
    save(flo[37], 32, 40, STUN_TO_ORANGE, pal, 'INC_SMALL_BOMB_FLOOR.png')


if __name__ == '__main__':
    main()

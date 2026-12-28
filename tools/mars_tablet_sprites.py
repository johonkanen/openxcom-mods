#!/usr/bin/env python3
"""Draws the Martian Glyph Tablet and the Martian Keystone (inventory and floor sprites) into Mars_Ruins/Sprites. Own pixel art, no game files:
only the palette indices of UFO's battlescape palette are used (80-95 stone, 160-175 sand,
128-143 blue crystal, 224-239 metal)."""
import os
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Mars_Ruins', 'Sprites')
# the preview palette of the PNG; the game uses the indices only
RAMP = {80: ((248, 248, 248), (40, 24, 20)), 160: ((184, 160, 88), (12, 0, 0)),
        128: ((168, 208, 240), (0, 8, 48)), 224: ((236, 236, 248), (36, 28, 60))}

TABLET = '''
...ssssssssssssssssssss...
..shhhhhhhhhhhhhhhhhhhhk..
.shmmmmmmmmmmmmmmmmmmmmdk.
.shmmmmmmmggggggmmmmmmmdk.
.shmmmmmggmmmmmmggmmmmmdk.
.shmmmmgmmmmmmmmmmgmmmmdk.
.shmmmmgmggmmmmggmgmmmmdk.
.shmmmmgmgggmmgggmgmmmmdk.
.shmmmmmgmggmmggmgmmmmmdk.
.shmmmmmgmmmmmmmmgmmmmmdk.
.shmmmmmmgmmggmmgmmmmmmdk.
.shmmmmmmmgmmmmgmmmmmmmdk.
.shmmmmmmmmggggmmmmmmmmdk.
.shmmmmmmmmmmmmmmmmmmmmdk.
.shmgggmgmmgmgggmgmgmggdk.
.shmgmmmgmgmmmgmmgmgmmmdk.
.shmgggmggmmmggmmgggmggdk.
.shmmmmmmmmmmmmmmmmmmmmdk.
.shmgmgmmgggmgmmggmmgmgdk.
.shmgggmmgmmmgmmgmgmgmgdk.
.shmmmgmmgggmggmggmmggmdk.
.shmmmmmmmmmmmmmmmmmmmdk..
.shmmmmmmmmmmmmmmmmmddk...
..sdddddddddddddddddkk....
...kkkkkkkkkkkkkkkkk......
'''.strip('\n').split('\n')
FLOOR = '''
..sssssss..
.shmgmgmmk.
shmgmggmdk.
shmmgmmddk.
.kddddddk..
..kkkkkk...
'''.strip('\n').split('\n')
# a crystal in a lattice of old metal
KEYSTONE = '''
...........MM...........
..........MLLM..........
.........MLwwDM.........
........MLwccDDM........
.......MLwcccbDDM.......
......MLwcccbbbDDM......
.....MLMMccbbbMMDDM.....
....MLwcMMbbMMbbDDDM....
...MLwcccbMMbbbbbDDDM...
..MLwcccbMLDMbbbbeDDDM..
.MLwcccbMLwcDMbbeeeDDDM.
MLMMccbMLwwccDMbeeeMMDDM
MDMMcbbMDwccbKMbeeeMMDKM
.MDbbbbbMDcbKMbbeeeeDKM.
..MDbbbbbMDKMbbeeeeDKM..
...MDbbbbbMMbeeeeeDKM...
....MDbbbMMeeMMeeDKM....
.....MDMMbeeeeeMMKM.....
......MDbbeeeeeDKM......
.......MDbeeeeDKM.......
........MDeeeDKM........
.........MDeDKM.........
..........MDKM..........
...........MM...........
'''.strip('\n').split('\n')
KEYSTONE_FLOOR = '''
....MM....
..MLwcDM..
.MLwMMbDM.
MLcMwbMeDM
.MDbMMeKM.
..MDbeKM..
....MM....
'''.strip('\n').split('\n')
INK = {'s': 82, 'h': 84, 'm': 87, 'd': 90, 'g': 171, 'k': 94,
       'M': 234, 'L': 225, 'D': 231, 'K': 236, 'w': 128, 'c': 130, 'b': 133, 'e': 137}


def palette():
    p = [0] * 768
    for base, (a, b) in RAMP.items():
        for i in range(16):
            p[(base + i) * 3:(base + i) * 3 + 3] = [round(a[c] + (b[c] - a[c]) * i / 15) for c in range(3)]
    return p


def save(name, size, art, x0, y0):
    im = Image.new('P', size, 0)
    im.putpalette(palette())
    for y, row in enumerate(art):
        for x, c in enumerate(row):
            if c in INK:
                im.putpixel((x0 + x, y0 + y), INK[c])
    im.save(os.path.join(OUT, name), transparency=0)


os.makedirs(OUT, exist_ok=True)
save('TABLET_BIG.png', (32, 48), TABLET, 3, 3)
save('TABLET_FLOOR.png', (32, 40), FLOOR, 11, 28)
save('KEYSTONE_BIG.png', (32, 48), KEYSTONE, 4, 4)
save('KEYSTONE_FLOOR.png', (32, 40), KEYSTONE_FLOOR, 11, 27)
print('wrote ' + os.path.normpath(OUT))

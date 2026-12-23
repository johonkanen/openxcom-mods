"""Mars_Ruins: turns TFTD's sunken cities into dry, half-buried ruins, millennia old. Used by tftd_import.py.

The idea: an alien colony whose stonework Earth's pyramids were copied from. Outside, weathered stone, casing
courses, obelisks and seated statues; the faces on them are the greys', and under the pyramid's stone is alloy.

  - Ground: every sand pixel (floors, slopes, drifts against walls) gets the grain of UFO's own Mars floor and
    keeps only the soft shading of TFTD's sand, not its ripples. The grain tiles across the map, so there are no
    seams between floors, slopes and drifts.
  - Bubbles are blank. Coral and weeds are UFO's Mars rocks, with those rocks' hit shapes and minimap pictures.
  - Stone goes to stone-coloured bands, whole band to whole band, so night shading stays right.
  - Chests, jars, sea gods and seaweed stalks are statues, a half-buried head and obelisks, drawn here.
  - Dust lies on the floors and against the foot of whatever stands on the ground.

UFO's and TFTD's pictures are read from the player's own files; only the drawings in this file are in git.
"""
import struct

W, H = 32, 40
MCD_SIZE = 62
LOFT, SCANG, BLOCK_LEVEL, P_LEVEL, FOOTSTEP, ARMOR = 8, 20, 48, 49, 52, 42

GROUND_BAND = 1       # UFO's Mars ground
GROUND_SHADE = 2      # a little darker than UFO's: rust rather than beach
TAN, SANDSTONE, ALLOY = 10, 5, 14
SAND_SRC = 2          # TFTD's band for sand
# TFTD band -> (UFO band, extra shade) per terrain set; a band not named keeps the tint's own mapping
STONE = {
    'SAND': {},
    'ROCKS': {b: (GROUND_BAND, 2) for b in (2, 4, 7, 11, 13)},
    'WEEDS': {},
    'MU': {12: (TAN, 1), 3: (TAN, 0), 4: (TAN, 0), 7: (TAN, 0), 10: (TAN, 0)},
    'ATLANTIS': {3: (SANDSTONE, 1), 13: (SANDSTONE, 1), 12: (SANDSTONE, 1), 8: (GROUND_BAND, 2), 10: (SANDSTONE, 1)},
    'PYRAMID': {6: (ALLOY, 0), 12: (ALLOY, 0), 8: (ALLOY, 4), 1: (ALLOY, 4), 4: (ALLOY, 0), 2: (ALLOY, 3)},
    'CRYPT1': {8: (TAN, 2), 2: (TAN, 2)},
    'CRYPT2': {8: (TAN, 2), 2: (TAN, 2), 14: (TAN, 2), 1: (TAN, 2), 10: (TAN, 2)},
    'CRYPT3': {3: (ALLOY, 0), 14: (ALLOY, 0), 2: (ALLOY, 0), 12: (ALLOY, 0), 8: (ALLOY, 1), 1: (ALLOY, 0), 10: (ALLOY, 1), 11: (ALLOY, 1)},
    'CRYPT4': {8: (TAN, 2), 2: (TAN, 2)},
}
# sets whose sand-coloured pixels are ground (in the crypt that band is stone)
GROUND_SETS = ('SAND', 'MU', 'ATLANTIS')
# set: {object: UFO MARS object drawn (and shaped) instead}
ROCKS = {'WEEDS': {3: 21, 4: 21, 5: 20, 6: 20, 7: 20, 8: 19, 9: 19},
         'ROCKS': {11: 6, 12: 6, 13: 5, 14: 5}}
CRATERS = {16: 8}                      # SAND floors that take a whole UFO Mars floor (blast hole)
LIT_SLOPES = (0, 5, 9)                 # SAND slopes that face the light
PEBBLES = {15: 5, 19: 8}               # SAND floors with some stones on them
BUBBLES = {'UFOBITS': (4,), 'CRYPT4': (5, 6)}
# flat floors: share of dust on them
DUSTY = {'MU': {0: .16, 1: .22, 2: .34, 3: .34, 39: .10, 57: .12, 58: .12, 59: .12},
         'ATLANTIS': {42: .22, 43: .22, 0: .12, 1: .12, 2: .12, 3: .12},
         'PYRAMID': {15: .10, 16: .22},
         'CRYPT1': {1: .16, 42: .16}}
# things that stand on the ground (hardly ever higher up in the map blocks): dust against their foot
FOOT = {'MU': (5, 12, 53), 'ATLANTIS': tuple(range(12)) + (13, 14, 17, 18, 19, 20, 24, 46, 65, 69, 70, 71)}
CASING = range(1, 12)                  # PYRAMID: the smooth outer slopes; 1-5 are 7-11 with sand at the foot
FOOTSTEPS = {0: 2, 1: 2, 2: 2, 3: 6, 4: 2, 5: 6, 6: 6}   # TFTD footstep type -> UFO's (2 stone, 6 Mars ground)


def noise(x, y, seed=0):
    """A fixed pseudo-random number in 0..1 for a pixel."""
    n = (x * 374761393 + y * 668265263 + seed * 974634777) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65536


def in_floor(x, y):
    """Is this pixel on the tile's floor diamond?"""
    return 0 <= x < W and 24 <= y < H and abs(x - 15.5) <= 2 * min(y - 23, 40 - y)


def to_floor(x, y):
    """The floor pixel a pixel falls on when the floor is repeated over the whole screen."""
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if (dx + dy) % 2 == 0:
                fx, fy = x + 16 * dx, y + 8 * dy
                if in_floor(fx, fy):
                    return fx, fy
    return 16, 32


FLOOR_AT = [to_floor(i % W, i // W) for i in range(W * H)]


def luminance(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


# ---------------------------------------------------------------- drawings (0 = light ... F = dark, . = nothing)

def symmetric(rows, darker=2):
    """Left halves -> whole rows; the right half is in shade."""
    return [r + ''.join(c if c == '.' else '%X' % min(15, int(c, 16) + darker) for c in reversed(r)) for r in rows]


HEAD = symmetric([   # a grey in a pharaoh's striped headcloth
    '......43', '....4322', '...43211', '..432111', '.4531111', '.2531111', '43511111', '25511111',
    '435BB111', '254DEB11', '4355EED2', '25453CE3', '43524222', '25.53222', '43..5323', '2....533', '......64'], 1)
BODY = symmetric([   # arms crossed, seated on a block throne
    '...43324', '..432223', '.4322255', '.4325522', '.4352233', '.4533224', '.6544333', '.4443335',
    '64433326', '43332226', '43333226', '43333226', '43333336', '54444446', '.6655555', '...66666', '.....777'])
RELIEF = [           # the same face for carving into a wall: big skull, slanted eyes, sun disc above
    '....1111....', '....1111....', '............', '...222222...', '.2211111122.', '221111111122', '211111111112', '2EE111111EE2',
    '2EEEE11EEEE2', '.2EEE11EEE2.', '.21EE11EE12.', '..21111112..', '..22144122..', '...221122...', '....2222....']


def draw(px, art, x0, y0, band, shade=0):
    for y, row in enumerate(art):
        for x, c in enumerate(row):
            if c != '.' and 0 <= x0 + x < W and 0 <= y0 + y < H:
                px[(y0 + y) * W + x0 + x] = band * 16 + min(15, int(c, 16) + shade)


def statue(band):
    px = [0] * (W * H)
    draw(px, BODY, 8, 22, band, 2)
    draw(px, HEAD, 8, 6, band, 2)
    return weather(px, 1)


def buried_head(band):
    px = [0] * (W * H)
    draw(px, HEAD, 8, 19, band, 1)
    return weather(px, 2)


def obelisk(band, top):
    """A slim four-sided needle with a pointed cap and a column of signs; top = first row."""
    px = [0] * (W * H)
    broken = top > 10
    for y in range(top, 36):
        half = 6 if y > 26 else 5 if y > 14 else 4
        if not broken:
            half = min(half, y - top + 1)
        for x in range(16 - half, 16 + half):
            d = abs(x - 15.5)
            if y > 35 - d / 2 or (broken and y < top + noise(x, 0, 7) * 6):
                continue
            left = x < 16
            c = 3 if left else 8
            if not broken and y < top + 5:
                c -= 2                                      # the cap
            elif y % 4 and abs(x - (13 if left else 18)) <= 1 and noise(x, y, 3) < .5:
                c += 3                                      # signs
            px[y * W + x] = band * 16 + c
    return weather(px, 3)


def weather(px, seed):
    return [p if not p else (p & 0xF0) | max(0, min(15, (p & 15) + (1 if noise(i % W, i // W, seed) > .8 else -1 if noise(i % W, i // W, seed) < .12 else 0)))
            for i, p in enumerate(px)]


def carve(px, x0, y0, slope, dark):
    """Cut the grey's face into an upright side of a block, in a sunken panel; x0, y0 = the middle of the panel,
    slope +1: left side of a block, -1: right side."""
    out = list(px)
    w, h = len(RELIEF[0]), len(RELIEF)
    for x in range(-1, w + 1):
        for y in range(-1, h + 1):
            sx = x0 - w // 2 + x
            sy = y0 - h // 2 + y + ((sx - x0) * slope >> 1)
            i = sy * W + sx
            if not (0 <= sx < W and 0 <= sy < H and px[i]):
                continue
            c = int(RELIEF[y][x], 16) if 0 <= y < h and 0 <= x < w and RELIEF[y][x] != '.' else 5
            if y == -1 or x == (-1 if slope > 0 else w):
                c = 7                                       # the panel's shaded rim
            out[i] = (px[i] & 0xF0) | min(15, c + dark)
    return out


def block(px, x0, y0, size, height, band):
    """A fallen block of stone; x0, y0 = its bottom corner, size = half its width in pixels."""
    for x in range(x0 - size, x0 + size):
        d = abs(x + .5 - x0)
        bottom, top = y0 - d / 2, y0 - height - d / 2
        back = y0 - height - size + d / 2
        for y in range(int(back), int(bottom) + 1):
            if 0 <= x < W and 0 <= y < H:
                c = 3 if y <= top else 6 if x < x0 else 9
                px[y * W + x] = band * 16 + c


def rubble():
    """Casing blocks fallen from the pyramid, half sunk in the dust."""
    px = [0] * (W * H)
    block(px, 19, 30, 4, 3, TAN)
    block(px, 9, 34, 6, 5, TAN)
    block(px, 23, 37, 5, 3, TAN)
    return weather(px, 5)


# ---------------------------------------------------------------- the work

class Artist:
    def __init__(self, tftd_pal, ufo_pal, tint_mapping, sand_frames, mars_mcd, mars_frames):
        self.src, self.dst, self.tint = tftd_pal, ufo_pal, tint_mapping
        self.mars_mcd, self.mars = mars_mcd, mars_frames
        floor = [p for p in mars_frames[0] if p]
        mean = sum(p & 15 for p in floor) / len(floor)
        self.ground_mean = mean
        # UFO's floor has light edges, which draw a grid on the map, so only its inner pixels are used, shuffled
        inside = [mars_frames[0][y * W + x] for y in range(H) for x in range(W)
                  if all(in_floor(x + a, y + b) for a, b in ((-5, 0), (5, 0), (0, -3), (0, 3)))]
        self.grain = [inside[int(noise(x, y, 11) * len(inside))] for x, y in FLOOR_AT]
        flat = [p for p in sand_frames[15] if p]            # SAND 13, the plain floor
        self.flat = sum(luminance(tftd_pal[p]) for p in flat) / len(flat)

    def mapping(self, name):
        """TFTD colour -> UFO colour for one terrain set (also used for its minimap pictures)."""
        m = list(self.tint)
        rules = dict(STONE.get(name, {}))
        if name in GROUND_SETS or name in ('ROCKS', 'WEEDS'):
            rules.setdefault(SAND_SRC, (GROUND_BAND, GROUND_SHADE))
        for band, (to, extra) in rules.items():
            best = min(range(-8, 9), key=lambda s: sum(
                abs(luminance(self.src[band * 16 + k]) - luminance(self.dst[to * 16 + max(0, min(15, k + s))])) for k in range(2, 13)))
            for k in range(16):
                m[band * 16 + k] = to * 16 + max(0, min(15, k + best + extra))
        m[0] = 0
        return m

    def ground(self, i, delta=0.0):
        g = self.grain[i]
        return GROUND_BAND * 16 + max(0, min(9, (g & 15) + GROUND_SHADE + round(delta)))   # 9: night still has room

    def sand(self, raw, out, soft=14, lit=0):
        """Ground pixels of a frame: UFO's grain plus the soft part of TFTD's shading (a median: it drops
        the ripples and keeps a dune's lit and shaded sides apart)."""
        for i, p in enumerate(raw):
            if p >> 4 != SAND_SRC and not (self.all_sand and p):
                continue
            x, y = i % W, i // W
            near = [raw[b * W + a] for b in range(max(0, y - 6), min(H, y + 7)) for a in range(max(0, x - 9), min(W, x + 10))]
            near = sorted(luminance(self.src[q]) for q in near if q and (q >> 4 == SAND_SRC or self.all_sand))
            shade = (self.flat - near[len(near) // 2]) / soft
            out[i] = self.ground(i, shade if shade > 1 else -lit)

    def dust(self, out, share, seed):
        for i, p in enumerate(out):
            if p:
                x, y = i % W, i // W
                clump = noise(x // 3, y // 2, seed) * .35 + noise(x, y, seed + 1) * .65
                if clump < share + .12:
                    out[i] = self.ground(i, 1)

    def foot(self, out, seed):
        """Dust piled against the two front edges of a block."""
        for x in range(W):
            col = [y for y in range(H) if out[y * W + x]]
            if not col or col[-1] < 30:
                continue
            high = 2 + 2.5 * noise(x // 4, 0, seed) + 1.5 * noise(x, 1, seed)
            for y in range(max(0, col[-1] - int(high)), col[-1] + 1):
                if out[y * W + x]:
                    out[y * W + x] = self.ground(y * W + x, 1 if x < 16 else 3)

    def casing(self, raw, out, k):
        """The pyramid's smooth outer slopes: courses of stone blocks, worn, some missing."""
        flat = max(set(p for p in raw if p), key=raw.count)
        others = [p for p in set(raw) if p and p != flat and raw.count(p) > 40 and p >> 4 == flat >> 4]
        faces = {flat} | set(sorted(others, key=raw.count)[-1:])
        light = min(faces, key=lambda p: -luminance(self.src[p]))
        for i, p in enumerate(raw):
            if p not in faces:
                continue
            x, y = i % W, i // W
            left = (p == light) if len(faces) > 1 else k in (1, 2, 7, 8)
            v = y - (x >> 1) + 80 if left else y + (x >> 1) + 64
            course, row = divmod(v, 5)
            u = (x + 4 * (course & 1)) % 8
            block = noise((x + 4 * (course & 1)) // 8, course, k)
            c = (3 if left else 6) + (1 if block > .6 else 0)
            if row == 0:
                c -= 1
            if row == 4 or u == 0:
                c += 2
            elif block < .10:
                c += 3                                      # casing stone gone
            out[i] = TAN * 16 + min(15, c)

    def convert(self, name, raw_frames, mcd):
        """All frames of a set and its MCD (already renumbered to the merged tables)."""
        mapping = self.mapping(name)
        mcd = bytearray(mcd)
        self.all_sand = name == 'SAND'
        frames = []
        flats = {mcd[k * MCD_SIZE] for k in range(13, 20) if k != 17} if name == 'SAND' else ()
        lit = {mcd[k * MCD_SIZE] for k in LIT_SLOPES} if name == 'SAND' else ()
        for n, raw in enumerate(raw_frames):
            out = [mapping[p] for p in raw]
            if name in GROUND_SETS:
                self.sand(raw, out, 40 if n in flats else 14, n in lit)   # level floors: hardly any shade, or tiles show
            frames.append(out)
        sprite = lambda k: mcd[k * MCD_SIZE]
        if name == 'CRYPT3':                                # two pieces of the sarcophagus: stone like CRYPT2's
            stone = self.mapping('CRYPT2')
            for f in {f for k in (8, 9) for f in mcd[k * MCD_SIZE:k * MCD_SIZE + 8]}:
                frames[f] = [stone[p] for p in raw_frames[f]]
        def mars(k):
            return [p if not p or p >> 4 != GROUND_BAND else 16 * GROUND_BAND + min(15, (p & 15) + GROUND_SHADE)
                    for p in self.mars[self.mars_mcd[k * MCD_SIZE]]]

        if name == 'SAND':
            f = frames[sprite(8)]                           # raised ground: a level top right up to its edge
            for i in range(W * H):
                if in_floor(i % W, i // W + 8):
                    f[i] = self.ground(i)
            for k, m in CRATERS.items():
                frames[sprite(k)] = mars(m)
            for k, n in PEBBLES.items():
                f = frames[sprite(k)]
                for j in range(n):
                    x, y = int(5 + 22 * noise(j, k, 21)), int(27 + 10 * noise(j, k, 22))
                    if in_floor(x - 2, y) and in_floor(x + 2, y + 1):
                        for a, c in ((0, 2), (1, 4)) + (((2, 6),) if j % 3 == 0 else ()):
                            f[y * W + x + a] = GROUND_BAND * 16 + c + 1
                            f[(y + 1) * W + x + a] = GROUND_BAND * 16 + 10
        if name == 'PYRAMID':
            for k in CASING:
                self.casing(raw_frames[sprite(k)], frames[sprite(k)], k)
                if k < 6:
                    clean = raw_frames[sprite(k + 6)]
                    for i, p in enumerate(raw_frames[sprite(k)]):
                        if p != clean[i] and p:
                            frames[sprite(k)][i] = self.ground(i, 1)
        for k in BUBBLES.get(name, ()):
            for f in mcd[k * MCD_SIZE:k * MCD_SIZE + 8]:
                frames[f] = [0] * (W * H)
        for k, share in DUSTY.get(name, {}).items():
            self.dust(frames[sprite(k)], share, k)
        for k in FOOT.get(name, ()):
            self.foot(frames[sprite(k)], k)

        for k, m in ROCKS.get(name, {}).items():
            rec, src = k * MCD_SIZE, self.mars_mcd[m * MCD_SIZE:(m + 1) * MCD_SIZE]
            frames[sprite(k)] = mars(m)
            lift = mcd[rec + P_LEVEL]                       # the copies that lie on slopes are drawn higher up
            layers = [0] * (lift // 2) + list(src[LOFT:LOFT + 12])
            mcd[rec + LOFT:rec + LOFT + 12] = bytes(layers[:12])
            mcd[rec + SCANG:rec + SCANG + 2] = src[SCANG:SCANG + 2]
            level = struct.unpack_from('b', src, BLOCK_LEVEL)[0]
            struct.pack_into('b', mcd, rec + BLOCK_LEVEL, level - lift)
            mcd[rec + ARMOR] = src[ARMOR]

        def put(k, px, layers, armor):
            frames[sprite(k)] = px
            rec = k * MCD_SIZE
            mcd[rec + LOFT:rec + LOFT + 12] = bytes((layers + [0] * 12)[:12])
            mcd[rec + ARMOR] = max(armor, mcd[rec + ARMOR])

        # UFO's voxel shapes 1-5 are discs, 3 to 11 voxels wide; a layer is 2 voxels high
        if name == 'MU':
            for k in (13, 14, 15):
                px = buried_head(TAN)
                self.foot(px, k)
                put(k, px, [4] * 6 + [3, 2], 40)
            for k, top in ((16, 17), (17, 1)):
                px = obelisk(TAN, top)
                self.foot(px, k)
                put(k, px, [3] * 4 + [2] * (3 if top > 10 else 8), 40)
        if name == 'WEEDS':
            for k in (0, 1, 2):
                lift = mcd[k * MCD_SIZE + P_LEVEL]
                px = rubble()
                put(k, px, [0] * (lift // 2) + [5] * 3, 40)
                struct.pack_into('b', mcd, k * MCD_SIZE + BLOCK_LEVEL, -4 - lift)
                mcd[k * MCD_SIZE + SCANG:k * MCD_SIZE + SCANG + 2] = self.mars_mcd[13 * MCD_SIZE + SCANG:13 * MCD_SIZE + SCANG + 2]
        if name == 'ATLANTIS':
            for k in (30, 66, 68):
                px = statue(SANDSTONE)
                if k == 30:
                    self.foot(px, k)
                put(k, px, [5] * 7 + [3] * 5, 50)
            f = frames[sprite(71)]
            frames[sprite(71)] = carve(carve(f, 8, 21, 1, 2), 23, 21, -1, 4)
        if name == 'CRYPT1':
            frames[sprite(43)] = carve(frames[sprite(43)], 10, 18, -1, 2)
            frames[sprite(44)] = carve(frames[sprite(44)], 21, 18, 1, 1)

        for rec in range(0, len(mcd), MCD_SIZE):
            mcd[rec + FOOTSTEP] = FOOTSTEPS[mcd[rec + FOOTSTEP]]
        return frames, bytes(mcd)


def encode_pck(frames):
    """Frames -> PCK and TAB (2-byte offsets)."""
    data, tab = bytearray(), bytearray()
    for px in frames:
        if len(data) > 0xFFFF:
            raise ValueError('PCK too big for a 2-byte TAB')
        tab += struct.pack('<H', len(data))
        top = next((y for y in range(H) if any(px[y * W:(y + 1) * W])), 0)
        data.append(top)
        skip = 0
        for p in px[top * W:]:
            if not p:
                skip += 1
                continue
            while skip:
                n = min(skip, 255)
                data += bytes((0xFE, n))
                skip -= n
            data.append(p)
        data.append(0xFF)
    return bytes(data), bytes(tab)

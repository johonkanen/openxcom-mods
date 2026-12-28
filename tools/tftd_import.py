#!/usr/bin/env python3
"""Copy the Terror from the Deep terror maps into the TFTD_Terror_Sites mod, from your own copy of TFTD.

    python3 tools/tftd_import.py --tftd <TFTD data folder> --ufo <UFO data folder>

Fills every mod in MODS below that is in this repository: TFTD_Terror_Sites (terror maps, plain recolour) and
Mars_Ruins (ruins, repainted as dry, half-buried Martian ones by tools/mars_ruins_art.py; its terrain sets carry
an MR_ prefix, so they are files of their own next to the TFTD_Terror_Sites ones, and they use UFO's sounds).

<TFTD data folder> holds TFTD's TERRAIN, MAPS, ROUTES, GEODATA and UFOGRAPH folders (Steam: the TFD folder
inside "X-COM Terror from the Deep"); <UFO data folder> the same for UFO: Enemy Unknown. Nothing from TFTD
goes into git: the mod's .gitignore keeps the copied folders out.

What it does, for every terrain set and map block the mod's rules name:
  - MAPS/*.MAP and ROUTES/*.RMP: copied as they are.
  - TERRAIN/*.PCK: recoloured from TFTD's battlescape palette (UFOGRAPH/D0.LBM) to UFO's (GEODATA/PALETTES.DAT,
    palette 4). Night shading moves a colour along its 16-colour band, so whole TFTD bands are matched to UFO
    bands (same shading steps), falling back to the nearest colour where a band has no good match.
  - TERRAIN/*.MCD: copied, with the voxel shape (LOFT) and minimap (ScanG) numbers renumbered into merged
    tables: TERRAIN/LOFTEMPS.DAT and GEODATA/SCANG.DAT = UFO's own entries, unchanged, plus the TFTD entries
    these maps use. UFO terrain keeps working as before.
  - SOUND/TFTD_*.wav: TFTD's footstep and door sounds, from SOUND/SAMPLE.CAT; the terrains play them through the
    rules' walkOffset, doorSound and slidingDoorSound (UFO terrain keeps UFO's sounds).
  - The cargo ship's and the cruise ship's floors, in both parts of each mission, can be broken open
    (open_ship_floors below): in TFTD their last damaged stage is an indestructible plate, so nothing ever makes a hole in them.
  - BLANKS is UFO's own (it must have the same number of entries as TFTD's, or the maps would shift).
  - LOFTEMPS.DAT and SCANG.DAT are one merged table for all the mods, written identically into each, so the
    mods can be loaded together in any order.
"""
import argparse
import os
import re
import struct
import sys

MCD_SIZE = 62
LOFT_OFFSET, SCANG_OFFSET = 8, 20
SCANG_BASE = 35           # the engine draws minimap frame ScanG + 35
LOFT_SIZE = 32            # 16 rows of 16 bits
SCANG_FRAME = 16          # 4x4 pixels
FOOTSTEP_OFFSET = 52      # MCD footstep type: sounds 2*type and 2*type+1 from the walkOffset sound
# TFTD's battlescape sounds (BATTLE.CAT in OXCE's xcom2 rules) are SAMPLE.CAT entries 49-96 then 99-117
TFTD_BATTLE_SAMPLE = 49
TFTD_DOOR, TFTD_SLIDING_DOOR = 47, 46   # xcom2 doorSound and slidingDoorSound
FOOTSTEP_TYPES = 7        # the mod's rules reserve sounds for footstep types 0-6, then the two doors
# mod folder: (prefix of its terrain set names in front of the TFTD name, palette tint)
MODS = {'TFTD_Terror_Sites': ('', None), 'Mars_Ruins': ('MR_', 'mars')}


def find(root, *parts):
    """Case-insensitive path lookup (the DOS-era files come in any case)."""
    path = root
    for part in parts:
        try:
            names = os.listdir(path)
        except FileNotFoundError:
            return None
        match = next((n for n in names if n.lower() == part.lower()), None)
        if match is None:
            return None
        path = os.path.join(path, match)
    return path


def need(root, *parts):
    p = find(root, *parts)
    if p is None:
        sys.exit("missing: " + os.path.join(root, *parts))
    return p


def read(path):
    with open(path, 'rb') as f:
        return f.read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)


# ---------------------------------------------------------------- sounds

def cat_entries(data):
    first = struct.unpack_from('<I', data, 0)[0]
    return [struct.unpack_from('<II', data, i * 8) for i in range(first // 8)]


def tftd_wav(data, entry):
    """One TFTD SAMPLE.CAT sound as an 11025 Hz 8-bit WAV, the way OXCE reads it (name skipped, 5-byte header,
    signed samples)."""
    off, size = entry
    raw = data[off:off + size]
    raw = raw[1 + raw[0]:]
    samples = bytes((b + 128) & 0xFF for b in raw[5:len(raw) - 1])
    fmt = struct.pack('<4sIHHIIHH', b'fmt ', 16, 1, 1, 11025, 11025, 1, 8)
    return b'RIFF' + struct.pack('<I', 4 + len(fmt) + 8 + len(samples)) + b'WAVE' + fmt + b'data' + struct.pack('<I', len(samples)) + samples


def sound_files():
    """Mod file name -> TFTD BATTLE.CAT index, in the order the rules number them."""
    files = []
    for t in range(FOOTSTEP_TYPES):
        files += [('SOUND/TFTD_STEP_%d_A.wav' % t, 2 * t), ('SOUND/TFTD_STEP_%d_B.wav' % t, 2 * t + 1)]
    return files + [('SOUND/TFTD_DOOR.wav', TFTD_DOOR), ('SOUND/TFTD_SLIDING_DOOR.wav', TFTD_SLIDING_DOOR)]


# ---------------------------------------------------------------- palettes

def ufo_battlescape_palette(ufo):
    """UFO battlescape palette: GEODATA/PALETTES.DAT, palette 4, 6-bit VGA values."""
    data = read(need(ufo, 'GEODATA', 'PALETTES.DAT'))
    off = 4 * (768 + 6)
    return [tuple(min(255, v * 4) for v in data[off + i * 3: off + i * 3 + 3]) for i in range(256)]


def lbm_palette(path):
    """The CMAP chunk of an IFF ILBM picture (TFTD keeps its battlescape palette in UFOGRAPH/D0.LBM)."""
    data = read(path)
    if data[:4] != b'FORM':
        sys.exit(path + ': not an IFF file')
    pos = 12
    while pos + 8 <= len(data):
        cid, size = data[pos:pos + 4], struct.unpack('>I', data[pos + 4:pos + 8])[0]
        if cid == b'CMAP':
            cmap = data[pos + 8:pos + 8 + size]
            return [tuple(cmap[i * 3:i * 3 + 3]) for i in range(256)]
        pos += 8 + size + (size & 1)
    sys.exit(path + ': no CMAP chunk')


def tint_mars(pal):
    """TFTD's sea blues and greens as Martian rust and sandstone: each colour keeps its brightness and takes a
    warm hue (mostly), so the shading bands still match UFO bands of the same steps."""
    out = []
    for r, g, b in pal:
        lum = 0.3 * r + 0.59 * g + 0.11 * b
        warm = (min(255, lum * 1.3 + 8), lum * 0.62, lum * 0.3)
        out.append(tuple(int(0.9 * w + 0.1 * o) for w, o in zip(warm, (r, g, b))))
    return out


TINTS = {None: lambda pal: pal, 'mars': tint_mars}
# UFO bands a tint may use (whole bands, so night shading stays right): Mars gets the browns, oranges and the
# pinkish sandstone band only (UFO's own Mars ground is 90% band 1)
TINT_BANDS = {None: range(15), 'mars': (1, 5, 6, 10)}


def dist(a, b):
    """'Redmean' colour distance (squared), cheap and closer to the eye than plain RGB."""
    rm = (a[0] + b[0]) / 2
    dr, dg, db = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return (2 + rm / 256) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256) * db * db


def shade(i, s):
    """The engine darkens colour i by s steps along its 16-colour band (index 15 of a band is the darkest)."""
    return (i & 0xF0) | min(15, (i & 0x0F) + s)


def colour_map(src, dst, bands=range(15)):
    """Index map src palette -> dst palette that keeps 16-colour shading bands together, so the colours stay
    right from day (shade 0) to night (shade 15): a TFTD band is matched to the UFO band and offset whose
    colours AND darker shades are closest. Never maps to 0 (transparent), 254/255 (PCK control codes) or the
    240+ greys OXCE overwrites."""
    usable = [j for j in range(1, 240) if j // 16 in bands]
    nearest = {i: min(usable, key=lambda j: dist(src[i], dst[j])) for i in range(1, 256)}
    shades = (0, 0, 2, 4, 6, 8, 11, 15)  # daylight counted twice: it matters most
    mapping = [0] * 256
    report = []
    for band in range(16):
        best = None
        for ub in bands:  # UFO bands 0-14 (15 holds the greys)
            for shift in range(-8, 9):
                err = 0
                for k in range(16):
                    i = band * 16 + k
                    if i == 0:
                        continue
                    j = ub * 16 + max(0, min(15, k + shift))
                    if j == 0:
                        err += 10 ** 7
                        continue
                    for s in shades:
                        err += dist(src[shade(i, s)], dst[shade(j, s)])
                if best is None or err < best[0]:
                    best = (err, ub, shift)
        _, ub, shift = best
        fallbacks = 0
        for k in range(16):
            i = band * 16 + k
            if i == 0:
                continue
            j = ub * 16 + max(0, min(15, k + shift))
            n = nearest[i]
            if j == 0 or dist(src[i], dst[j]) > 4 * dist(src[i], dst[n]) + 2000:
                j = n
                fallbacks += 1
            mapping[i] = j
        report.append((band, ub, shift, fallbacks))
    return mapping, report


def night_error(src, dst, mapping):
    """Mean colour error at shade 0 (day) and shade 10 (night) over all colours."""
    day = sum(dist(src[i], dst[mapping[i]]) for i in range(1, 256)) / 255
    night = sum(dist(src[shade(i, 10)], dst[shade(mapping[i], 10)]) for i in range(1, 256)) / 255
    return day, night


def decode_pck(data, tab, width=32, height=40):
    """Frames of a PCK as lists of palette indices (0 = transparent)."""
    offsets = [struct.unpack_from('<H', tab, i)[0] for i in range(0, len(tab) - 1, 2)]
    if len(tab) >= 8 and struct.unpack_from('<I', tab, 4)[0] < len(data) and offsets[1:2] == [0]:
        offsets = [struct.unpack_from('<I', tab, i)[0] for i in range(0, len(tab) - 3, 4)]
    frames = []
    for off in offsets:
        px = [0] * (width * height)
        pos, p = off, data[off] * width
        pos += 1
        while pos < len(data) and data[pos] != 0xFF:
            if data[pos] == 0xFE:
                p += data[pos + 1]
                pos += 2
            else:
                if p < len(px):
                    px[p] = data[pos]
                p += 1
                pos += 1
        frames.append(px)
    return frames


def preview(path, sheets, src, dst, mapping):
    """PNG: per terrain set, rows of sprites in TFTD colours (top) and recoloured to UFO (below), at day,
    shade 6 and shade 11. Needs Pillow."""
    from PIL import Image
    cols, w, h = 16, 32, 40
    rows = []
    for name, frames in sheets:
        frames = frames[:cols * 2]
        for s in (0, 6, 11):
            for pal, remap in ((src, False), (dst, True)):
                img = Image.new('RGB', (cols * w, ((len(frames) + cols - 1) // cols) * h), (255, 0, 255))
                for f, px in enumerate(frames):
                    for y in range(h):
                        for x in range(w):
                            c = px[y * w + x]
                            if c:
                                img.putpixel(((f % cols) * w + x, (f // cols) * h + y), pal[shade(mapping[c] if remap else c, s)])
                rows.append(img)
    out = Image.new('RGB', (cols * w, sum(r.height for r in rows)), (255, 0, 255))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    out.save(path)


# ---------------------------------------------------------------- files

def remap_pck(data, mapping):
    """Recolour a PCK (frames: one byte of blank rows, then pixels, 0xFE n = n blank pixels, 0xFF = end)."""
    out = bytearray(data)
    pos, n = 0, len(out)
    while pos < n:
        pos += 1  # blank rows at the top of the frame
        while pos < n:
            b = out[pos]
            if b == 0xFF:
                pos += 1
                break
            if b == 0xFE:
                pos += 2
                continue
            out[pos] = mapping[b]
            pos += 1
    return bytes(out)


class Table:
    """UFO's entries first (unchanged numbers), then each new TFTD entry once."""
    def __init__(self, data, size):
        self.entries = [data[i:i + size] for i in range(0, len(data) - len(data) % size, size)]
        self.ufo_count = len(self.entries)
        self.index = {}
        for i, e in enumerate(self.entries):
            self.index.setdefault(e, i)

    def add(self, entry):
        if entry not in self.index:
            self.index[entry] = len(self.entries)
            self.entries.append(entry)
        return self.index[entry]

    def data(self):
        return b''.join(self.entries)


def remap_mcd(data, name, tftd_lofts, lofts, tftd_scang, scang, mapping):
    out = bytearray(data)
    for rec in range(len(out) // MCD_SIZE):
        base = rec * MCD_SIZE
        for layer in range(12):
            old = out[base + LOFT_OFFSET + layer]
            if old >= len(tftd_lofts):
                sys.exit('%s object %d: LOFT %d is past the end of TFTD LOFTEMPS' % (name, rec, old))
            new = lofts.add(tftd_lofts[old])
            if new > 255:
                sys.exit('merged LOFTEMPS has more than 256 entries: an MCD cannot point past 255')
            out[base + LOFT_OFFSET + layer] = new
        old = struct.unpack_from('<H', out, base + SCANG_OFFSET)[0]
        if old:
            frame = old + SCANG_BASE
            if frame >= len(tftd_scang):
                sys.exit('%s object %d: ScanG %d is past the end of TFTD SCANG' % (name, rec, old))
            pixels = bytes(mapping[p] for p in tftd_scang[frame])
            struct.pack_into('<H', out, base + SCANG_OFFSET, scang.add(pixels) - SCANG_BASE)
    return bytes(out)


# The ships' floors that can be broken open. Per terrain set: the least armour of the plates, and for each floor plate
# the damaged plate it turns into and the entries of the breakable copies of the two. The copies are entries no map
# uses (CARGO1), or new ones added at the end of the set (the cruise ship's sets are full).
SHIP_PLATES = {
    'CARGO1': (0, ((55, 56, 98, 99), (46, 47, 30, 31), (48, 49, 32, 33))),   # deck, cabins, walkways
    # wooden deck, carpets, gratings: TFTD's armour 10-40 would let one blast open half a deck
    'LINERA': (40, ((49, 51, 99, 100), (62, 63, 101, 102), (53, 54, 103, 104), (87, 88, 105, 106), (67, 88, 107, 108), (24, 19, 109, 110))),
    'LINERD': (40, ((8, 9, 23, 24), (0, 1, 25, 26))),   # not 2: the lift, which the game never destroys
}
DAMAGED_ARMOUR = 40       # of the damaged copies: a high explosive pack (88, 80 a tile away) goes through both
# The two parts of each ship: terrain, map blocks and the row each starts at, and one tile (column, row, level) in
# every space it is safe to fall into, because one can walk out of it (FireTest's way_out checks compare that with the
# game's own pathfinding)
SHIP_PARTS = [
    ('CARGO', (('CARGO00', 0),), ((5, 30, 0), (1, 21, 1), (2, 30, 1))),
    ('CARGO', (('CARGO01', 0), ('CARGO02', 50)), (
        (0, 1, 0), (3, 3, 1), (0, 9, 1), (12, 24, 1), (7, 32, 1), (9, 50, 1), (16, 3, 1), (18, 40, 1), (23, 32, 1), (0, 6, 2), (6, 8, 2))),
    ('LINERT', (('LINERT01', 0), ('LINERT00', 50)), ((1, 2, 0), (1, 0, 1), (4, 21, 2))),
    ('LINERB', (('LINERB02', 0), ('LINERB03', 50)), (
        (5, 6, 0), (6, 45, 0), (5, 6, 1), (10, 24, 1), (12, 24, 1), (17, 24, 1), (19, 24, 1), (21, 41, 1), (2, 2, 2))),
]
# Where the transport stands in part one (columns, rows): the space between it and the ship's walls is boxed in
LANDING_MAPS, LANDING_ZONE = ('CARGO00', 'LINERT01'), (range(10, 20), range(0, 20))
OUTSIDE = (None, 'SEA', 'CARGO3')   # floors of the sea around the ships
SOLID = 255               # MCD walking cost of what cannot be entered
MCD_TU_WALK, MCD_ARMOUR, MCD_DIE, MCD_ALT, MCD_LEVEL, MCD_DOORS = 39, 42, 44, 46, 48, (30, 35)
MAX_STEP = 8              # the highest step the game lets a unit take


def open_ship_floors(mod, terrains, blanks):
    """Make the ships' floors breakable where there is room below: plate -> damaged plate -> hole.
    Only tiles above a space one can walk out of change. The rest keeps TFTD's unbreakable plates: over the sea,
    the hull, cargo and pillars, and sealed spaces. The copies are entries of their own because the same plates
    are also the floor of the lowest level, where a hole would show scorched earth."""
    path = lambda folder, name: os.path.join(mod, folder, name)
    mcds = {s: blanks if s == 'BLANKS' else read(path('TERRAIN', s + '.MCD')) for sets, _ in terrains.values() for s in sets}
    split = lambda mcd: [mcd[i:i + MCD_SIZE] for i in range(0, len(mcd), MCD_SIZE)]
    old_sizes = {s: len(mcd) // MCD_SIZE for s, mcd in mcds.items()}
    maps = {b: bytearray(read(path('MAPS', b + '.MAP'))) for t in {part[0] for part in SHIP_PARTS} for b in terrains[t][1]}

    def offsets(sets, sizes):
        """Terrain set -> the map number of its first entry, and the first number past them all."""
        first, n = {}, 0
        for s in sets:
            first[s] = n
            n += sizes[s]
        return first, n

    for s, (least_armour, plates) in SHIP_PLATES.items():
        recs = split(mcds[s])
        in_use = {i for r in recs for i in (r[MCD_DIE], r[MCD_ALT])}
        for sets, blocks in terrains.values():
            if s in sets:
                base = offsets(sets, old_sizes)[0][s]
                in_use |= {i - base for b in blocks if b in maps for i in maps[b][3:] if 0 <= i - base < len(recs)}
        copies = {c for plate in plates for c in plate[2:]}
        if copies & in_use:
            sys.exit('%s entries %s are in use: pick others' % (s, sorted(copies & in_use)))
        recs += [bytes(MCD_SIZE)] * (max(copies) + 1 - len(recs))
        for plate, damaged, plate_copy, damaged_copy in plates:
            rec = bytearray(recs[plate])
            rec[MCD_DIE], rec[MCD_ARMOUR] = damaged_copy, max(rec[MCD_ARMOUR], least_armour)
            recs[plate_copy] = bytes(rec)
            rec = bytearray(recs[damaged])
            rec[MCD_DIE], rec[MCD_ARMOUR] = 0, DAMAGED_ARMOUR
            # a torn grating has no shape in TFTD: shots would pass through it and never break it
            rec[LOFT_OFFSET:LOFT_OFFSET + 12] = recs[plate][LOFT_OFFSET:LOFT_OFFSET + 12]
            recs[damaged_copy] = bytes(rec)
        mcds[s] = b''.join(recs)
        write(path('TERRAIN', s + '.MCD'), mcds[s])
    sizes = {s: len(mcd) // MCD_SIZE for s, mcd in mcds.items()}

    # sets that grew push the numbers of the ones after them
    for t in {part[0] for part in SHIP_PARTS}:
        sets, blocks = terrains[t]
        (old, old_end), (new, new_end) = offsets(sets, old_sizes), offsets(sets, sizes)
        if new_end > 255:
            sys.exit('%s: %d entries, a map can only point to 255' % (t, new_end))
        number = {old[s] + i: new[s] + i for s in sets for i in range(old_sizes[s])}
        for b in blocks:
            for i in range(3, len(maps[b])):
                # LINERT01 has six numbers past the end (TFTD's own mistake), which the game reads as nothing: keep them there
                maps[b][i] = number.get(maps[b][i], 255)

    for t, part_blocks, seeds in SHIP_PARTS:
        sets = terrains[t][0]
        first, _ = offsets(sets, sizes)
        records = [(s, r) for s in sets for r in split(mcds[s])]
        # MAP: rows, columns, levels, then floor, west wall, north wall and object of each tile, top level first
        where = {}   # tile -> (map, offset)
        for b, row in part_blocks:
            rows, cols, levels = maps[b][:3]
            for z in range(levels):
                for y in range(rows):
                    for x in range(cols):
                        where[x, y + row, z] = (b, 3 + 4 * ((levels - 1 - z) * rows * cols + y * cols + x))

        def part(tile, p):
            b, i = where[tile]
            i = maps[b][i + p]
            return records[i] if 0 < i < len(records) else (None, None)

        def walkable(tile):
            obj = part(tile, 3)[1]
            return part(tile, 0)[0] not in OUTSIDE and (obj is None or obj[MCD_TU_WALK] != SOLID)

        def wall(tile, p):
            rec = part(tile, p)[1]
            return rec is not None and rec[MCD_TU_WALK] == SOLID and not any(rec[d] for d in MCD_DOORS)

        def height(tile):
            """How high one stands in the tile (stairs, crates), 0-24."""
            levels = [struct.unpack_from('b', rec, MCD_LEVEL)[0] for rec in (part(tile, 0)[1], part(tile, 3)[1]) if rec]
            return -min(levels + [0])

        safe = set(seeds)
        if not all(tile in where and walkable(tile) for tile in seeds):
            sys.exit('%s: these are not the maps SHIP_PARTS was made for' % part_blocks[0][0])
        todo = list(seeds)
        while todo:
            tile = x, y, z = todo.pop()
            for n, edge, p in (((x + 1, y, z), (x + 1, y, z), 1), ((x - 1, y, z), tile, 1), ((x, y + 1, z), (x, y + 1, z), 2), ((x, y - 1, z), tile, 2)):
                if n in where and n not in safe and walkable(n) and not wall(edge, p) and abs(height(n) - height(tile)) <= MAX_STEP:
                    safe.add(n)
                    todo.append(n)
        copies = {first[s] + p[0]: first[s] + p[2] for s in sets if s in SHIP_PLATES for p in SHIP_PLATES[s][1]}
        opened, kept = [], 0
        for (x, y, z), (b, i) in where.items():
            if z == 0 or maps[b][i] not in copies:
                continue
            below = z - 1
            while below > 0 and part((x, y, below), 0)[0] is None:
                below -= 1   # nothing there: one falls on to the next level
            boxed_in = part_blocks[0][0] in LANDING_MAPS and below > 0 and x in LANDING_ZONE[0] and y in LANDING_ZONE[1]
            if (x, y, below) in safe and not boxed_in:
                opened.append((b, i))
            else:
                kept += 1
        for b, i in opened:
            maps[b][i] = copies[maps[b][i]]
        print('%s: %d floor tiles can be broken open, %d stay (nowhere safe to fall)' % ('+'.join(b for b, _ in part_blocks), len(opened), kept))
    for b in maps:
        write(path('MAPS', b + '.MAP'), bytes(maps[b]))


def terrain_lists(rul):
    """Terrain name -> (its terrain sets, its map blocks)."""
    text = read(rul).decode('utf-8')
    terrains = re.search(r'^terrains:\n(.*?)(?=^\S)', text, re.S | re.M).group(1)
    out = {}
    for t in re.split(r'^  - name: ', terrains, flags=re.M)[1:]:
        sets = re.search(r'    mapDataSets:\n((?:      - .*\n)+)', t).group(1)
        out[t.split()[0]] = (re.findall(r'      - (\S+)', sets), re.findall(r'      - name: (\S+)', t))
    return out


def mod_lists(rul):
    """Terrain sets and map blocks named in the mod's terrains (no YAML library needed)."""
    text = read(rul).decode('utf-8')
    terrains = re.search(r'^terrains:\n(.*?)(?=^\S)', text, re.S | re.M).group(1)
    sets = []
    for m in re.finditer(r'    mapDataSets:\n((?:      - .*\n)+)', terrains):
        for s in re.findall(r'      - (\S+)', m.group(1)):
            if s not in sets:
                sets.append(s)
    blocks = re.findall(r'      - name: (\S+)', terrains)
    return sets, blocks


def mars_globe_textures(ufo, mod):
    """The Mars map's globe textures (Mars_Ruins, exodus): UFO's own globe textures (GEOGRAPH/TEXTURE.DAT, 13
    textures x 3 zoom levels of 32x32) with their pattern kept and recoloured into the Mars bands, as 8-bit PNGs
    (palette indices are what OXCE reads; the PNG palette is the geoscape palette with the Mars band, for viewing).
    Frame = texture + zoom level x 7, like UFO's (texture + zoom level x 13)."""
    import zlib
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mars_globe
    data = read(need(ufo, 'GEOGRAPH', 'TEXTURE.DAT'))
    pal_data = read(need(ufo, 'GEODATA', 'PALETTES.DAT'))
    pal = [tuple(min(255, v * 4) for v in pal_data[i * 3:i * 3 + 3]) for i in range(256)]
    for i, c in enumerate(mars_globe.MARS_COLORS):
        pal[mars_globe.MARS_BAND * 16 + i] = c
    n = len(mars_globe.TEXTURE_SOURCES)

    def png(path, pixels):
        raw = b''.join(b'\x00' + bytes(pixels[y * 32:(y + 1) * 32]) for y in range(32))
        def chunk(t, d):
            return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
        write(path, b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 32, 32, 8, 3, 0, 0, 0))
              + chunk(b'PLTE', b''.join(bytes(c) for c in pal)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))

    for level in range(3):
        for tex, (src, band, offset) in enumerate(mars_globe.TEXTURE_SOURCES):
            frame = data[(src + level * 13) * 1024:(src + level * 13 + 1) * 1024]
            base = min(p & 0x0F for p in frame)   # the source's brightest shade becomes the band's start + offset
            pixels = [band * 16 + max(0, min(15, (p & 0x0F) - base + offset)) for p in frame]
            png(os.path.join(mod, 'Resources', 'MarsGlobe', 'MARSTEX_%02d.png' % (tex + level * n)), pixels)
    print('Mars_Ruins: %d Mars globe textures' % (3 * n))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--tftd', required=True)
    ap.add_argument('--ufo', required=True)
    ap.add_argument('--sprites', metavar='DIR', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'unused-sprites'),
                    help='folder with the downloaded alien sprites for Mars_Ruins (default: unused-sprites next to this repository; see mars_downloaded.py)')
    ap.add_argument('--preview', metavar='SET[,SET...]', help='only write tftd_preview.png comparing colours of these TFTD terrain sets (needs Pillow)')
    ap.add_argument('--tint', choices=[t for t in TINTS if t], help='with --preview: the tint to preview')
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))

    if not a.preview:
        import mars_downloaded
        mars_downloaded.find_all(a.sprites)   # before anything is written
    ufo_pal = ufo_battlescape_palette(a.ufo)
    tftd_pal = lbm_palette(need(a.tftd, 'UFOGRAPH', 'D0.LBM'))
    mappings = {}
    for tint in TINTS:
        mapping, report = colour_map(TINTS[tint](tftd_pal), ufo_pal, TINT_BANDS[tint])
        mappings[tint] = mapping
        day, night = night_error(TINTS[tint](tftd_pal), ufo_pal, mapping)
        print('palette%s: TFTD band -> UFO band (shift, colours that fell back to nearest):' % (' (tint %s)' % tint if tint else ''))
        print('  ' + ', '.join('%d->%d(%+d,%d)' % r for r in report))
        print('  mean colour error day %.0f, night (shade 10) %.0f (0 = exact; ~1000 = barely visible)' % (day, night))
    if a.preview:
        sheets = [(s, decode_pck(read(need(a.tftd, 'TERRAIN', s + '.PCK')), read(need(a.tftd, 'TERRAIN', s + '.TAB'))))
                  for s in a.preview.split(',')]
        out = os.path.abspath('tftd_preview.png')
        preview(out, sheets, tftd_pal, ufo_pal, mappings[a.tint])
        print('preview: ' + out)
        return

    tftd_lofts_data = read(find(a.tftd, 'TERRAIN', 'LOFTEMPS.DAT') or need(a.tftd, 'GEODATA', 'LOFTEMPS.DAT'))
    tftd_lofts = [tftd_lofts_data[i:i + LOFT_SIZE] for i in range(0, len(tftd_lofts_data), LOFT_SIZE)]
    lofts = Table(read(need(a.ufo, 'GEODATA', 'LOFTEMPS.DAT')), LOFT_SIZE)
    tftd_scang_data = read(need(a.tftd, 'GEODATA', 'SCANG.DAT'))  # the copy OXCE loads
    tftd_scang = [tftd_scang_data[i:i + SCANG_FRAME] for i in range(0, len(tftd_scang_data), SCANG_FRAME)]
    scang = Table(read(need(a.ufo, 'GEODATA', 'SCANG.DAT')), SCANG_FRAME)
    cat = read(need(a.tftd, 'SOUND', 'SAMPLE.CAT'))
    entries = cat_entries(cat)

    import mars_ruins_art
    def frames_of(root, name):
        return decode_pck(read(need(root, 'TERRAIN', name + '.PCK')), read(need(root, 'TERRAIN', name + '.TAB')))
    artist = mars_ruins_art.Artist(tftd_pal, ufo_pal, mappings['mars'], frames_of(a.tftd, 'SAND'),
                                   read(need(a.ufo, 'TERRAIN', 'MARS.MCD')), frames_of(a.ufo, 'MARS'))

    mods = []
    for name, (prefix, tint) in MODS.items():
        mod = os.path.abspath(os.path.join(here, '..', name))
        if not os.path.isdir(mod):
            continue
        mods.append(mod)
        mapping = mappings[tint]
        sets, blocks = mod_lists(need(mod, name + '.rul'))
        for s in sets:
            if s == 'BLANKS':
                n_ufo = len(read(need(a.ufo, 'TERRAIN', 'BLANKS.MCD'))) // MCD_SIZE
                n_tftd = len(read(need(a.tftd, 'TERRAIN', 'BLANKS.MCD'))) // MCD_SIZE
                if n_ufo != n_tftd:
                    sys.exit('BLANKS: UFO has %d entries, TFTD %d: the maps would shift' % (n_ufo, n_tftd))
                continue
            if not s.startswith(prefix):
                sys.exit('%s: terrain set %s should start with %s' % (name, s, prefix))
            src = s[len(prefix):]
            if tint == 'mars':
                mapping = artist.mapping(src)
            mcd = remap_mcd(read(need(a.tftd, 'TERRAIN', src + '.MCD')), src, tftd_lofts, lofts, tftd_scang, scang, mapping)
            steps = max(mcd[i + FOOTSTEP_OFFSET] for i in range(0, len(mcd), MCD_SIZE))
            if steps >= FOOTSTEP_TYPES:
                sys.exit('%s uses footstep type %d: raise FOOTSTEP_TYPES here and in the rules generators' % (src, steps))
            if tint == 'mars':
                frames, mcd = artist.convert(src, frames_of(a.tftd, src), mcd)
                pck, tab = mars_ruins_art.encode_pck(frames)
            else:
                pck, tab = remap_pck(read(need(a.tftd, 'TERRAIN', src + '.PCK')), mapping), read(need(a.tftd, 'TERRAIN', src + '.TAB'))
            write(os.path.join(mod, 'TERRAIN', s + '.MCD'), mcd)
            write(os.path.join(mod, 'TERRAIN', s + '.PCK'), pck)
            write(os.path.join(mod, 'TERRAIN', s + '.TAB'), tab)
            print('%s: terrain %-12s %3d objects' % (name, s, len(mcd) // MCD_SIZE))
        for b in blocks:
            write(os.path.join(mod, 'MAPS', b + '.MAP'), read(need(a.tftd, 'MAPS', b + '.MAP')))
            rmp = find(a.tftd, 'ROUTES', b + '.RMP')
            if rmp:
                write(os.path.join(mod, 'ROUTES', b + '.RMP'), read(rmp))
            else:
                print('warning: no route file for ' + b)
        if tint == 'mars':
            print('%s: %d map blocks, UFO sounds' % (name, len(blocks)))
        else:
            for fname, index in sound_files():
                write(os.path.join(mod, *fname.split('/')), tftd_wav(cat, entries[TFTD_BATTLE_SAMPLE + index]))
            terrains = terrain_lists(need(mod, name + '.rul'))
            if all(part[0] in terrains for part in SHIP_PARTS):
                open_ship_floors(mod, terrains, read(need(a.ufo, 'TERRAIN', 'BLANKS.MCD')))
            print('%s: %d map blocks, sounds: %d footsteps, 2 doors' % (name, len(blocks), 2 * FOOTSTEP_TYPES))
        if name == 'Mars_Ruins':
            mars_globe_textures(a.ufo, mod)
            import mars_aliens
            mars_aliens.run(sys.modules[__name__], a.tftd, a.ufo, mod, mappings, tftd_pal, ufo_pal, a.sprites)

    # one merged table for all the mods: identical files, so any load order works
    for mod in mods:
        loft_path = os.path.join(mod, 'TERRAIN', 'LOFTEMPS.DAT')
        if len(lofts.entries) > lofts.ufo_count:
            write(loft_path, lofts.data())
        elif os.path.exists(loft_path):
            os.remove(loft_path)  # UFO's own shapes cover these maps: leave the game's LOFTEMPS alone
        write(os.path.join(mod, 'GEODATA', 'SCANG.DAT'), scang.data())
    print('LOFTEMPS %d UFO + %d TFTD entries; SCANG %d UFO + %d TFTD frames'
          % (lofts.ufo_count, len(lofts.entries) - lofts.ufo_count, scang.ufo_count, len(scang.entries) - scang.ufo_count))
    print('done: ' + ', '.join(mods))


if __name__ == '__main__':
    main()

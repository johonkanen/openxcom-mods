#!/usr/bin/env python3
"""Copy the Terror from the Deep terror maps into the TFTD_Terror_Sites mod, from your own copy of TFTD.

    python3 tools/tftd_import.py --tftd <TFTD data folder> --ufo <UFO data folder> [--mod TFTD_Terror_Sites]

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
  - BLANKS is UFO's own (it must have the same number of entries as TFTD's, or the maps would shift).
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


def dist(a, b):
    """'Redmean' colour distance (squared), cheap and closer to the eye than plain RGB."""
    rm = (a[0] + b[0]) / 2
    dr, dg, db = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return (2 + rm / 256) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256) * db * db


def shade(i, s):
    """The engine darkens colour i by s steps along its 16-colour band (index 15 of a band is the darkest)."""
    return (i & 0xF0) | min(15, (i & 0x0F) + s)


def colour_map(src, dst):
    """Index map src palette -> dst palette that keeps 16-colour shading bands together, so the colours stay
    right from day (shade 0) to night (shade 15): a TFTD band is matched to the UFO band and offset whose
    colours AND darker shades are closest. Never maps to 0 (transparent), 254/255 (PCK control codes) or the
    240+ greys OXCE overwrites."""
    usable = list(range(1, 240))
    nearest = {i: min(usable, key=lambda j: dist(src[i], dst[j])) for i in range(1, 256)}
    shades = (0, 0, 2, 4, 6, 8, 11, 15)  # daylight counted twice: it matters most
    mapping = [0] * 256
    report = []
    for band in range(16):
        best = None
        for ub in range(15):  # UFO bands 0-14 (15 holds the greys)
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--tftd', required=True)
    ap.add_argument('--ufo', required=True)
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument('--mod', default=os.path.join(here, '..', 'TFTD_Terror_Sites'))
    ap.add_argument('--preview', metavar='SET[,SET...]', help='only write tftd_preview.png comparing colours of these terrain sets (needs Pillow)')
    a = ap.parse_args()
    mod = os.path.abspath(a.mod)
    sets, blocks = mod_lists(need(mod, 'TFTD_Terror_Sites.rul'))

    ufo_pal = ufo_battlescape_palette(a.ufo)
    tftd_pal = lbm_palette(need(a.tftd, 'UFOGRAPH', 'D0.LBM'))
    mapping, report = colour_map(tftd_pal, ufo_pal)
    day, night = night_error(tftd_pal, ufo_pal, mapping)
    print('palette: TFTD band -> UFO band (shift, colours that fell back to nearest):')
    print('  ' + ', '.join('%d->%d(%+d,%d)' % r for r in report))
    print('  mean colour error day %.0f, night (shade 10) %.0f (0 = exact; ~1000 = barely visible)' % (day, night))
    if a.preview:
        sheets = [(s, decode_pck(read(need(a.tftd, 'TERRAIN', s + '.PCK')), read(need(a.tftd, 'TERRAIN', s + '.TAB'))))
                  for s in a.preview.split(',')]
        out = os.path.abspath('tftd_preview.png')
        preview(out, sheets, tftd_pal, ufo_pal, mapping)
        print('preview: ' + out)
        return

    tftd_lofts_data = read(find(a.tftd, 'TERRAIN', 'LOFTEMPS.DAT') or need(a.tftd, 'GEODATA', 'LOFTEMPS.DAT'))
    tftd_lofts = [tftd_lofts_data[i:i + LOFT_SIZE] for i in range(0, len(tftd_lofts_data), LOFT_SIZE)]
    lofts = Table(read(need(a.ufo, 'GEODATA', 'LOFTEMPS.DAT')), LOFT_SIZE)
    tftd_scang_data = read(need(a.tftd, 'GEODATA', 'SCANG.DAT'))  # the copy OXCE loads
    tftd_scang = [tftd_scang_data[i:i + SCANG_FRAME] for i in range(0, len(tftd_scang_data), SCANG_FRAME)]
    scang = Table(read(need(a.ufo, 'GEODATA', 'SCANG.DAT')), SCANG_FRAME)

    for s in sets:
        if s == 'BLANKS':
            n_ufo = len(read(need(a.ufo, 'TERRAIN', 'BLANKS.MCD'))) // MCD_SIZE
            n_tftd = len(read(need(a.tftd, 'TERRAIN', 'BLANKS.MCD'))) // MCD_SIZE
            if n_ufo != n_tftd:
                sys.exit('BLANKS: UFO has %d entries, TFTD %d: the maps would shift' % (n_ufo, n_tftd))
            continue
        mcd = remap_mcd(read(need(a.tftd, 'TERRAIN', s + '.MCD')), s, tftd_lofts, lofts, tftd_scang, scang, mapping)
        steps = max(mcd[i + FOOTSTEP_OFFSET] for i in range(0, len(mcd), MCD_SIZE))
        if steps >= FOOTSTEP_TYPES:
            sys.exit('%s uses footstep type %d: raise FOOTSTEP_TYPES here and in gen_tftd_rules.py' % (s, steps))
        write(os.path.join(mod, 'TERRAIN', s + '.MCD'), mcd)
        write(os.path.join(mod, 'TERRAIN', s + '.PCK'), remap_pck(read(need(a.tftd, 'TERRAIN', s + '.PCK')), mapping))
        write(os.path.join(mod, 'TERRAIN', s + '.TAB'), read(need(a.tftd, 'TERRAIN', s + '.TAB')))
        print('terrain %-8s %3d objects' % (s, len(mcd) // MCD_SIZE))
    for b in blocks:
        write(os.path.join(mod, 'MAPS', b + '.MAP'), read(need(a.tftd, 'MAPS', b + '.MAP')))
        rmp = find(a.tftd, 'ROUTES', b + '.RMP')
        if rmp:
            write(os.path.join(mod, 'ROUTES', b + '.RMP'), read(rmp))
        else:
            print('warning: no route file for ' + b)
    loft_path = os.path.join(mod, 'TERRAIN', 'LOFTEMPS.DAT')
    if len(lofts.entries) > lofts.ufo_count:
        write(loft_path, lofts.data())
    elif os.path.exists(loft_path):
        os.remove(loft_path)  # UFO's own shapes cover these maps: leave the game's LOFTEMPS alone
    write(os.path.join(mod, 'GEODATA', 'SCANG.DAT'), scang.data())
    cat = read(need(a.tftd, 'SOUND', 'SAMPLE.CAT'))
    entries = cat_entries(cat)
    for name, index in sound_files():
        write(os.path.join(mod, *name.split('/')), tftd_wav(cat, entries[TFTD_BATTLE_SAMPLE + index]))
    print('sounds: %d footsteps, 2 doors' % (2 * FOOTSTEP_TYPES))
    print('map blocks: %d; LOFTEMPS %d UFO + %d TFTD entries; SCANG %d UFO + %d TFTD frames'
          % (len(blocks), lofts.ufo_count, len(lofts.entries) - lofts.ufo_count, scang.ufo_count, len(scang.entries) - scang.ufo_count))
    print('done: ' + mod)


if __name__ == '__main__':
    main()

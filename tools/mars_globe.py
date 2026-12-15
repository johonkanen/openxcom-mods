#!/usr/bin/env python3
"""The Mars map for the exodus (fire-improvements OXCE): globe polygons from NASA's MOLA elevation data, the Mars
regions and the one Mars "country" (the Earth Council that funds X-COM after the exodus).

Used by gen_mars_rules.py. The MOLA grid (Mars Global Surveyor laser altimeter, 4 pixels per degree, NASA, public
domain) is downloaded once into tools/.cache/ (not in git); only the generated rules are committed.

OXCE map conventions: longitude 0-360 east, latitude in degrees with NEGATIVE = NORTH.
"""
import os
import random
import struct
import urllib.request

MOLA_URL = 'https://pds-geosciences.wustl.edu/mgs/mgs-m-mola-5-megdr-l3-v1/mgsl_300x/meg004/megt90n000cb.img'
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache', 'megt90n000cb.img')
W, H = 1440, 720     # 0.25 degree cells: row 0 = 90N, column 0 = 0E

# The Mars map's own colours: geoscape palette band 7 (one of Earth's greens, not shown on Mars) becomes a rust
# ramp while the game is on Mars (exodus geoscapeBand / geoscapeColors). Brightest first: night shading walks
# down the band.
MARS_BAND = 7
MARS_COLORS = [(round(232 - 13.2 * i), round(152 - 9.4 * i), round(96 - 6.2 * i)) for i in range(16)]

# Texture of each Mars map texture: (UFO globe texture whose pattern it takes, palette band, shade offset)
#   UFO textures: 5 mountain, 7 and 8 desert, 9 polar
TEXTURE_SOURCES = [(8, MARS_BAND, 5),    # deep basin: dark rust
                   (7, MARS_BAND, 3),    # northern lowland
                   (7, MARS_BAND, 0),    # plain: bright rust
                   (5, MARS_BAND, 1),    # cratered highland: rough rust
                   (5, MARS_BAND, 4),    # upland: rough, darker
                   (5, MARS_BAND, 7),    # volcano: dark red
                   (9, 10, 0)]           # polar cap: Earth's polar grey-white

CELL = 3             # polygon grid, degrees
MERGE = 6            # at most this many cells of the same texture joined east-west in one polygon

# globe textures of the Mars map (ids), lowest to highest; the polar caps come from latitude
BASIN, LOWLAND, PLAIN, HIGHLAND, UPLAND, VOLCANO, POLAR = range(7)
TEXTURE_NAMES = ['deep basin', 'northern lowland', 'plain', 'cratered highland', 'upland', 'volcano', 'polar cap']


def mola():
    if not os.path.exists(CACHE):
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        print('downloading MOLA elevation grid (2 MB, NASA PDS) ...')
        urllib.request.urlretrieve(MOLA_URL, CACHE)
    data = open(CACHE, 'rb').read()
    if len(data) != W * H * 2:
        raise SystemExit('%s: expected %d bytes' % (CACHE, W * H * 2))
    return struct.unpack('>%dh' % (W * H), data)


def classify(elev, lat_n):
    """Texture of a cell from its mean elevation (metres from the Mars datum) and latitude (north positive)."""
    if lat_n >= 78 or lat_n <= -80:
        return POLAR
    if elev < -5000:
        return BASIN
    if elev < -2500:
        return LOWLAND
    if elev < 0:
        return PLAIN
    if elev < 2500:
        return HIGHLAND
    if elev < 6000:
        return UPLAND
    return VOLCANO


def cells():
    """{(column, row): texture} on the CELL-degree grid; row 0 starts at 90N."""
    z = mola()
    k = CELL * 4
    grid = {}
    for row in range(180 // CELL):
        lat_n = 90 - (row + 0.5) * CELL
        for col in range(360 // CELL):
            total = 0
            for y in range(row * k, (row + 1) * k):
                base = y * W + col * k
                total += sum(z[base:base + k])
            grid[(col, row)] = classify(total / (k * k), lat_n)
    return grid


def polygons():
    """Globe polygons as YAML list lines: [texture, lon, lat, ...] clockwise from the north-west corner."""
    grid = cells()
    out = []
    for row in range(180 // CELL):
        north, south = -(90 - row * CELL), -(90 - (row + 1) * CELL)   # OXCE: negative = north
        col = 0
        while col < 360 // CELL:
            tex = grid[(col, row)]
            end = col + 1
            while end < 360 // CELL and end - col < MERGE and grid[(end, row)] == tex:
                end += 1
            west, east = col * CELL, end * CELL
            out.append('    - [%d, %g, %g, %g, %g, %g, %g, %g, %g]' % (tex, west, north, east, north, east, south, west, south))
            col = end
    return out, grid


# Mars regions: 4 longitude sectors x 2 hemispheres, with real features as the named spots for ruin sites
# (lon east, lat north positive)
REGIONS = [
    ('STR_MARS_ARABIA', 'Arabia Terra', 0, 90, True,
     [('STR_ARABIA_TERRA', 5, 23), ('STR_SYRTIS_MAJOR', 69.5, 8.4), ('STR_NILI_FOSSAE', 79, 22), ('STR_ISIDIS_PLANITIA', 87.8, 12.9)]),
    ('STR_MARS_UTOPIA', 'Utopia and Elysium', 90, 180, True,
     [('STR_UTOPIA_PLANITIA', 118, 46.7), ('STR_ELYSIUM_MONS', 147, 25), ('STR_HECATES_THOLUS', 150, 32), ('STR_NEPENTHES_MENSAE', 125, 2)]),
    ('STR_MARS_THARSIS_NORTH', 'Amazonis and Tharsis', 180, 270, True,
     [('STR_OLYMPUS_MONS', 226.2, 18.6), ('STR_ALBA_MONS', 250, 40.5), ('STR_AMAZONIS_PLANITIA', 196, 24.8), ('STR_ASCRAEUS_MONS', 255.9, 11.9)]),
    ('STR_MARS_ACIDALIA', 'Acidalia and Chryse', 270, 360, True,
     [('STR_ACIDALIA_PLANITIA', 339, 46.7), ('STR_CHRYSE_PLANITIA', 320, 28.4), ('STR_TEMPE_TERRA', 289, 39.7), ('STR_ARAM_CHAOS', 338.8, 2.6)]),
    ('STR_MARS_NOACHIS', 'Noachis and Hellas', 0, 90, False,
     [('STR_HELLAS_PLANITIA', 70, -42.4), ('STR_NOACHIS_TERRA', 15, -45), ('STR_HUYGENS_CRATER', 55.6, -14), ('STR_TERRA_SABAEA', 40, -2)]),
    ('STR_MARS_CIMMERIA', 'Terra Cimmeria', 90, 180, False,
     [('STR_TERRA_CIMMERIA', 145, -34.7), ('STR_GALE_CRATER', 137.8, -5.4), ('STR_GUSEV_CRATER', 175.4, -14.5), ('STR_HESPERIA_PLANUM', 110, -21.3)]),
    ('STR_MARS_SIRENUM', 'Terra Sirenum', 180, 270, False,
     [('STR_TERRA_SIRENUM', 210, -39.7), ('STR_ARSIA_MONS', 238.3, -8.3), ('STR_DAEDALIA_PLANUM', 232, -19), ('STR_MANGALA_VALLES', 209, -11)]),
    ('STR_MARS_MARINERIS', 'Valles Marineris and Argyre', 270, 360, False,
     [('STR_VALLES_MARINERIS', 300, -13.9), ('STR_ARGYRE_PLANITIA', 317.5, -49.7), ('STR_EOS_CHASMA', 318, -11), ('STR_MARGARITIFER_TERRA', 335, -5)]),
]
RUIN_ZONE = 6   # zone 0-5: normal UFO missions; zone 6: the named spots, for ruin sites
CYDONIA_ZONE = 7  # Acidalia only: Cydonia Mensae, the alien stronghold (the final mission)
CYDONIA = (350.5, 40.7)  # lon east, lat north


def regions():
    rnd = random.Random(20261215)
    lines = []
    for rtype, _, lon0, lon1, north, spots in REGIONS:
        lat0, lat1 = (-90, 0) if north else (0, 90)    # OXCE latitudes
        lines += ['  - type: %s' % rtype,
                  '    onMars: true',
                  '    cost: 0',
                  '    regionWeight: 0             # never picked from Earth\'s mission table',
                  '    areas:',
                  '      - [%d, %d, %d, %d]' % (lon0, lon1, lat0, lat1),
                  '    missionZones:']
        for zone in range(RUIN_ZONE):
            lines.append('      -')
            for _ in range(6):
                lon = rnd.uniform(lon0 + 2, lon1 - 5)
                lat = rnd.uniform(-70, -3) if north else rnd.uniform(3, 70)
                lines.append('        - [%.1f, %.1f, %.1f, %.1f]' % (lon, lon + 3, lat, lat + 3))
        lines.append('      -')
        for name, lon, lat_n in spots:
            lines.append('        - [%g, %g, %g, %g, 2, %s]' % (lon, lon, -lat_n, -lat_n, name))
        if rtype == 'STR_MARS_ACIDALIA':
            lines += ['      -', '        - [%g, %g, %g, %g, 2, STR_CYDONIA_MENSAE]' % (CYDONIA[0], CYDONIA[0], -CYDONIA[1], -CYDONIA[1])]
    return lines


COUNTRY = ['  - type: STR_EARTH_COUNCIL',
           '    onMars: true',
           '    fundingBase: 0              # the exodus sets it: what Earth\'s countries paid',
           '    fundingCap: 100000',
           '    labelLon: 300',
           '    labelLat: -60',
           '    areas:',
           '      - [0, 360, -90, 90]']

REGION_STRINGS = {r[0]: r[1] for r in REGIONS}
SPOT_STRINGS = {'STR_CYDONIA_MENSAE': 'Cydonia Mensae'}
for r in REGIONS:
    for name, _, _ in r[5]:
        SPOT_STRINGS[name] = name[4:].replace('_', ' ').title()

if __name__ == '__main__':
    polys, grid = polygons()
    counts = [sum(1 for t in grid.values() if t == i) for i in range(7)]
    print('%d polygons; cells per texture: %s' % (len(polys), ', '.join('%s %d' % (n, c) for n, c in zip(TEXTURE_NAMES, counts))))

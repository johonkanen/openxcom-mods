#!/usr/bin/env python3
"""Regenerate Mars_Ruins/Mars_Ruins.rul from OXCE's own rulesets.

    python3 tools/gen_mars_rules.py <OXCE>/bin/standard

Phase 0 of the Mars campaign: TFTD's sunken cities (Mu, Atlantis), artefact site (pyramid) and T'leth's crypt
as ancient Martian ruins, with the missions and research that lead to Cydonia. The terrain sets are renamed
with an MR_ prefix (tools/tftd_import.py copies them in recoloured to rust and sandstone, as different files
from the TFTD_Terror_Sites ones); the map scripts come from TFTD; the aliens are UFO's terror squads (ruins)
and Cydonia garrison (pyramid).
"""
import os
import re
import sys

std = sys.argv[1] if len(sys.argv) > 1 else '/home/jari/dev/openxcom/OXCE/bin/standard'
out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Mars_Ruins', 'Mars_Ruins.rul')
PREFIX = 'MR_'


def text(*parts):
    with open(os.path.join(std, *parts), encoding='utf-8') as f:
        return f.read()


def entry(src, key, name):
    """One list entry ('  - <key>: <name>' up to the next entry or top-level key)."""
    m = re.search(r'^  - %s: %s(?: *#[^\n]*)?\n.*?(?=^  - \w+:|^\S|\Z)' % (key, re.escape(name)), src, re.S | re.M)
    if not m:
        sys.exit('not found: %s %s' % (key, name))
    return m.group(0).rstrip('\n')


def drop_keys(block, *keys):
    for k in keys:
        block = re.sub(r'^    %s:.*\n(?:      .*\n)*' % k, '', block + '\n', flags=re.M).rstrip('\n')
    return block


def data_block(deployment):
    return re.search(r'^    data:\n.*?(?=^    \w)', deployment, re.S | re.M).group(0).rstrip('\n')


terrains_tftd = text('xcom2', 'terrains.rul')
scripts_tftd = text('xcom2', 'mapScripts.rul')
deploy_ufo = text('xcom1', 'alienDeployments.rul')
missions_ufo = text('xcom1', 'alienMissions.rul')
cydonia_data = data_block(entry(deploy_ufo, 'type', 'STR_MARS_CYDONIA_LANDING'))
terror_data = data_block(entry(deploy_ufo, 'type', 'STR_TERROR_MISSION'))
race_weights = re.search(r'^    raceWeights:\n(?:      .*\n)+', entry(missions_ufo, 'type', 'STR_ALIEN_TERROR') + '\n',
                         re.M).group(0).rstrip('\n')

# TFTD's footstep and door sounds, copied in by tftd_import.py (same numbering as TFTD_Terror_Sites)
SOUND_BASE = 200
FOOTSTEP_TYPES = 7
SOUND_FILES = ['SOUND/TFTD_STEP_%d_%s.wav' % (t, ab) for t in range(FOOTSTEP_TYPES) for ab in 'AB'] + \
              ['SOUND/TFTD_DOOR.wav', 'SOUND/TFTD_SLIDING_DOOR.wav']
DOOR = SOUND_BASE + 2 * FOOTSTEP_TYPES

# Mars terrain name: (TFTD terrain, what it is in TFTD)
TERRAINS = {
    'MARS_MU': ('MU', 'sunken city of Mu'),
    'MARS_ATLAN': ('ATLAN', 'sunken city of Atlantis'),
    'MARS_ALART': ('ALART', 'artefact site, surface (pyramid)'),
    'MARS_CRYPT': ('CRYPT', "T'leth, stage 3 (crypt)"),
}


def terrain(name):
    src, what = TERRAINS[name]
    t = entry(terrains_tftd, 'name', src)
    t = drop_keys(t, 'music', 'ambience', 'ambientVolume', 'depth', 'civilianTypes')
    t = re.sub(r'^        items:\n(?:          .*\n)*', '', t + '\n', flags=re.M).rstrip('\n')  # TFTD items (Zrbite)
    t = re.sub(r'^    #.*\n|^      #.*\n', '', t + '\n', flags=re.M).rstrip('\n')
    t = t.replace('  - name: ' + src, '  - name: %s   # TFTD %s (%s)' % (name, src, what), 1)
    sets = re.search(r'^    mapDataSets:\n((?:      - .*\n)+)', t + '\n', re.M)
    renamed = re.sub(r'^      - (?!BLANKS\b)(\S+)', lambda m: '      - ' + PREFIX + m.group(1), sets.group(1), flags=re.M)
    t = t.replace(sets.group(1).rstrip('\n'), renamed.rstrip('\n'), 1)
    t = t.replace('    mapBlocks:', '    walkOffset: %d\n    doorSound: %d\n    slidingDoorSound: %d\n    mapBlocks:'
                  % (SOUND_BASE, DOOR, DOOR + 1), 1)
    return t


def script(name):
    s = entry(scripts_tftd, 'type', name)
    s = re.sub(r'^  - type: \S+.*', '  - type: MARS_' + name, s, count=1, flags=re.M)
    return s.replace('    - type: addUFO\n', '')


def deployment(dtype, data, terrain_name, script_name, size, extra):
    return '\n'.join(['  - type: ' + dtype, data,
                      '    width: %d\n    length: %d\n    height: %d' % size,
                      '    terrains:\n      - ' + terrain_name,
                      '    script: MARS_' + script_name] + extra)


def briefing(title, desc, music='GMNEWMAR'):
    return '    briefing:\n      title: %s\n      desc: %s\n      palette: 2\n      textOffset: 34\n      music: %s' % (title, desc, music)


RUINS = ['    markerName: STR_MARTIAN_RUINS',
         '    alert: STR_MARTIAN_RUINS_DETECTED',
         '    alertBackground: BACK03.SCR',
         '    duration: [240, 336]       # hours: 10-14 days to get there',
         '    despawnPenalty: 200',
         '    missionBountyItem: STR_MARTIAN_GLYPH_TABLET',
         briefing('STR_MARTIAN_RUINS', 'STR_MARTIAN_RUINS_BRIEFING')]
PYRAMID = ['    markerName: STR_MARTIAN_PYRAMID',
           '    alert: STR_MARTIAN_PYRAMID_DETECTED',
           '    alertBackground: BACK03.SCR',
           '    duration: [336, 504]       # hours: 14-21 days',
           '    despawnPenalty: 400',
           '    nextStage: STR_MARS_PYRAMID_P2',
           briefing('STR_MARTIAN_PYRAMID', 'STR_MARTIAN_PYRAMID_BRIEFING')]
VAULT = ['    shade: 15',
         '    missionBountyItem: STR_MARTIAN_KEYSTONE',
         briefing('STR_MARTIAN_PYRAMID_VAULT', 'STR_MARTIAN_PYRAMID_VAULT_BRIEFING')]

# the ruins: UFO's terror squad (terrorists included) without civilians; the pyramid: the Cydonia garrison
DEPLOYMENTS = [
    deployment('STR_MARS_RUINS_MU', terror_data, 'MARS_MU', 'DEFAULT', (50, 50, 4), RUINS),
    deployment('STR_MARS_RUINS_ATLAN', terror_data, 'MARS_ATLAN', 'DEFAULT', (50, 50, 4), RUINS),
    deployment('STR_MARS_PYRAMID_P1', cydonia_data, 'MARS_ALART', 'ARTIFACT_P1', (50, 50, 4), PYRAMID),
    deployment('STR_MARS_PYRAMID_P2', cydonia_data, 'MARS_CRYPT', 'TLETH_P2_P3', (60, 60, 2), VAULT),
]

# Phase 0: until the campaign moves to Mars, the ruins are Martian outposts on Earth, at old American sites
# (OXCE latitudes: negative = north)
SITES = [(261.2, -19.7, 'STR_TEOTIHUACAN'), (271.4, -20.7, 'STR_CHICHEN_ITZA'), (270.4, -17.2, 'STR_TIKAL'),
         (268.0, -17.5, 'STR_PALENQUE'), (263.3, -17.0, 'STR_MONTE_ALBAN'), (287.5, 13.2, 'STR_MACHU_PICCHU'),
         (291.3, 16.6, 'STR_TIWANAKU'), (285.0, 14.7, 'STR_NAZCA')]
REGION = ('  - type: MARTIAN_RUINS        # not a country region: only where the ruin sites appear\n'
          '    missionZones:\n      -\n' +
          '\n'.join('        - [%s, %s, %s, %s, -1, %s]' % (lon, lon, lat, lat, name) for lon, lat, name in SITES))


def site_mission(mtype, deployment_type):
    """A mission that only places a site (no UFO flies): the wave names the deployment."""
    return '\n'.join(['  - type: ' + mtype,
                      '    points: 0',
                      '    objective: 3',
                      '    spawnZone: 0',
                      race_weights,
                      '    waves:',
                      '      - ufo: ' + deployment_type,
                      '        count: 1',
                      '        trajectory: P0',
                      '        timer: 0',
                      '        objective: true'])


MISSIONS = [site_mission('STR_MARTIAN_RUINS_MU', 'STR_MARS_RUINS_MU'),
            site_mission('STR_MARTIAN_RUINS_ATLAN', 'STR_MARS_RUINS_ATLAN'),
            site_mission('STR_MARTIAN_PYRAMID_MISSION', 'STR_MARS_PYRAMID_P1')]

MISSION_SCRIPTS = '''  - type: martianRuins         # a ruin site every month from The Martian Solution until the shield key
    missionWeights:
      0:
        STR_MARTIAN_RUINS_MU: 50
        STR_MARTIAN_RUINS_ATLAN: 50
    regionWeights:
      0:
        MARTIAN_RUINS: 100
    researchTriggers:
      STR_THE_MARTIAN_SOLUTION: true
      STR_CYDONIA_SHIELD_KEY: false
    useTable: false
  - type: martianPyramid       # the pyramid every month from the glyph tablets until the keystone is studied
    missionWeights:
      0:
        STR_MARTIAN_PYRAMID_MISSION: 100
    regionWeights:
      0:
        MARTIAN_RUINS: 100
    researchTriggers:
      STR_MARTIAN_GLYPH_TABLET: true
      STR_MARTIAN_KEYSTONE: false
    useTable: false'''

# recovered as mission bounty only: no sprites, not equipment
ITEMS = '''  - type: STR_MARTIAN_GLYPH_TABLET
    size: 0.1
    weight: 3
    recoveryPoints: 20
  - type: STR_MARTIAN_KEYSTONE
    size: 0.2
    weight: 6
    recoveryPoints: 50'''

RESEARCH = '''  - name: STR_MARTIAN_GLYPH_TABLET
    cost: 300
    points: 30
    needItem: true
    dependencies:
      - STR_THE_MARTIAN_SOLUTION
  - name: STR_MARTIAN_KEYSTONE
    cost: 400
    points: 40
    needItem: true
    dependencies:
      - STR_MARTIAN_GLYPH_TABLET
  - name: STR_CYDONIA_SHIELD_KEY
    cost: 500
    points: 50
    dependencies:
      - STR_MARTIAN_KEYSTONE
  - name: STR_CYDONIA_OR_BUST     # stock: Commander only; now also the shield key from the ruins
    dependencies:
      - STR_COMMANDER_PLUS
      - STR_CYDONIA_SHIELD_KEY'''

ARTICLES = '\n'.join('''  - id: %s
    type_id: 8
    section: STR_ALIEN_RESEARCH_UC
    listOrder: %d
    requires:
      - %s
    text: %s_UFOPEDIA''' % (t, 1900 + i, t, t) for i, t in enumerate(('STR_MARTIAN_GLYPH_TABLET', 'STR_MARTIAN_KEYSTONE', 'STR_CYDONIA_SHIELD_KEY')))

STRINGS = {
    'STR_MARTIAN_RUINS': 'Martian Ruins',
    'STR_MARTIAN_RUINS_DETECTED': 'ALIEN ACTIVITY AT{NEWLINE}ANCIENT RUINS',
    'STR_MARTIAN_RUINS_BRIEFING': "The aliens are digging in ruins far older than any city around them. The carvings match those in the alien records of Mars. Eliminate the aliens and recover whatever they came for. To abort, return your soldiers to the transport and click on the 'Abort Mission' icon.",
    'STR_MARTIAN_PYRAMID': 'Martian Pyramid',
    'STR_MARTIAN_PYRAMID_DETECTED': 'ALIENS GUARD{NEWLINE}A STEP PYRAMID',
    'STR_MARTIAN_PYRAMID_BRIEFING': 'The glyph tablets led us here: a step pyramid the aliens hold in strength. Clear the surface; the way down to the vault is inside the pyramid.',
    'STR_MARTIAN_PYRAMID_VAULT': 'The Vault',
    'STR_MARTIAN_PYRAMID_VAULT_BRIEFING': 'The vault under the pyramid. Whatever the aliens are guarding down here is the key to their base on Mars. Eliminate all aliens on this level.',
    'STR_MARS_RUINS_MU': 'MARTIAN RUINS',
    'STR_MARS_RUINS_ATLAN': 'MARTIAN RUINS',
    'STR_MARS_PYRAMID_P1': 'MARTIAN PYRAMID',
    'STR_MARS_PYRAMID_P2': 'MARTIAN PYRAMID - THE VAULT',
    'STR_MARTIAN_RUINS_MU': 'Martian Ruins',
    'STR_MARTIAN_RUINS_ATLAN': 'Martian Ruins',
    'STR_MARTIAN_PYRAMID_MISSION': 'Martian Pyramid',
    'STR_MARTIAN_GLYPH_TABLET': 'Martian Glyph Tablet',
    'STR_MARTIAN_KEYSTONE': 'Martian Keystone',
    'STR_CYDONIA_SHIELD_KEY': 'Cydonia Shield Key',
    'STR_MARTIAN_GLYPH_TABLET_UFOPEDIA': 'The tablets are not alien. They were carved by a people who lived on Mars long before the aliens came, and who built outposts on Earth: the ruins the aliens are digging up. Read together, the glyphs are a map. They point to a step pyramid, the largest of the outposts, and to something sealed in the vault beneath it.',
    'STR_MARTIAN_KEYSTONE_UFOPEDIA': 'The keystone from the pyramid vault is a lattice of crystal and metal that still holds a charge. Its pattern repeats in the alien signals from Cydonia: the builders of the pyramid sealed the place the aliens now use as their base, and this stone was one of its keys.',
    'STR_CYDONIA_SHIELD_KEY_UFOPEDIA': 'From the keystone we can rebuild the code that opens the ancient shield around Cydonia. With it, a craft can land at the alien base without being destroyed on approach. The way to Mars is open.',
    'STR_TEOTIHUACAN': 'Teotihuacan',
    'STR_CHICHEN_ITZA': 'Chichen Itza',
    'STR_TIKAL': 'Tikal',
    'STR_PALENQUE': 'Palenque',
    'STR_MONTE_ALBAN': 'Monte Alban',
    'STR_MACHU_PICCHU': 'Machu Picchu',
    'STR_TIWANAKU': 'Tiwanaku',
    'STR_NAZCA': 'Nazca',
}

HEADER = """# Mars Ruins (Phase 0 of the Mars campaign): ancient Martian ruins built from Terror from the Deep's sunken
# cities, artefact site and T'leth's crypt, recoloured to rust and sandstone. The TFTD files are NOT in this
# repository: run
#   python3 tools/tftd_import.py --tftd <your TFTD folder> --ufo <your UFO folder>
# to copy them in from your own copy of Terror from the Deep.
#
# GENERATED by tools/gen_mars_rules.py from OXCE's xcom1 (UFO) and xcom2 (TFTD) rulesets: edit that script,
# not this file.
#
# The way to Cydonia:
#   The Martian Solution -> a ruin site every month (Mu or Atlantis map) at old American sites; a win brings a
#   Martian Glyph Tablet -> researched: a step pyramid every month -> the surface (artefact site map), then the
#   vault (crypt map); a win brings the Martian Keystone -> researched: Cydonia Shield Key -> Cydonia or Bust
#   (which now needs the shield key as well as the Commander).
# Until Phase 1 adds a Mars map, the ruins sit on Earth's map.
"""

sections = [
    ('terrains', '\n'.join(terrain(n) for n in TERRAINS)),
    ('mapScripts', '\n'.join(script(n) for n in ('DEFAULT', 'ARTIFACT_P1', 'TLETH_P2_P3'))),
    ('alienDeployments', '\n'.join(DEPLOYMENTS)),
    ('regions', REGION),
    ('alienMissions', '\n'.join(MISSIONS)),
    ('missionScripts', MISSION_SCRIPTS),
    ('items', ITEMS),
    ('research', RESEARCH),
    ('ufopaedia', ARTICLES),
    ('extraSounds', '  - type: BATTLE.CAT\n    files:\n' +
     '\n'.join('      %d: %s' % (SOUND_BASE + i, f) for i, f in enumerate(SOUND_FILES))),
    ('extraStrings', '\n'.join('  - type: %s\n    strings:\n' % lang +
                               '\n'.join('      %s: "%s"' % (k, v.replace('"', '\\"')) for k, v in STRINGS.items())
                               for lang in ('en-US', 'en-GB'))),
]
out = HEADER + ''.join('\n%s:\n%s\n' % s for s in sections)
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(out)
print('wrote ' + os.path.abspath(out_path))

#!/usr/bin/env python3
"""Regenerate Mars_Ruins/Mars_Ruins.rul from OXCE's own rulesets.

    python3 tools/gen_mars_rules.py <OXCE>/bin/standard

Phase 0 of the Mars campaign: TFTD's sunken cities (Mu, Atlantis), artefact site (pyramid) and T'leth's crypt
as ancient Martian ruins, with the missions and research that lead to Cydonia. The terrain sets are renamed
with an MR_ prefix (tools/tftd_import.py copies them in, repainted by tools/mars_ruins_art.py, as different files
from the TFTD_Terror_Sites ones); the map scripts come from TFTD; the aliens are UFO's terror squads (ruins)
and Cydonia garrison (pyramid).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mars_globe  # noqa: E402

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

# the exodus world: the Mars map (MOLA elevation), its regions and the Earth Council that funds X-COM there
MARS_POLYGONS, _ = mars_globe.polygons()
MARS_REGIONS = [r[0] for r in mars_globe.REGIONS]
MARS_REGION_WEIGHTS = '\n'.join('        %s: 10' % r for r in MARS_REGIONS)

def site_mission(mtype, deployment_type, zone=mars_globe.RUIN_ZONE):
    """A mission that only places a site (no UFO flies): the wave names the deployment."""
    return '\n'.join(['  - type: ' + mtype,
                      '    points: 0',
                      '    objective: 3',
                      '    spawnZone: %d' % zone,
                      race_weights,
                      '    waves:',
                      '      - ufo: ' + deployment_type,
                      '        count: 1',
                      '        trajectory: P0',
                      '        timer: 0',
                      '        objective: true'])


MISSIONS = [site_mission('STR_MARTIAN_RUINS_MU', 'STR_MARS_RUINS_MU'),
            site_mission('STR_MARTIAN_RUINS_ATLAN', 'STR_MARS_RUINS_ATLAN'),
            site_mission('STR_MARTIAN_PYRAMID_MISSION', 'STR_MARS_PYRAMID_P1'),
            site_mission('STR_MARS_CYDONIA_MISSION', 'STR_MARS_CYDONIA_LANDING', mars_globe.CYDONIA_ZONE)]

# Cydonia on the Mars map: Cydonia or Bust raises an event that places UFO's own final mission (both stages) as a
# site at Cydonia Mensae; the destination screen has no Cydonia button on Mars (fire-improvements)
CYDONIA_DEPLOYMENT = '''  - type: STR_MARS_CYDONIA_LANDING   # UFO's own final mission: on Mars a place on the map that stays
    markerName: STR_CYDONIA_SITE
    alert: STR_CYDONIA_LOCATED
    alertBackground: BACK03.SCR
    duration: [100000, 100000]'''
ADHOC_SCRIPTS = '''  - type: cydonia
    adhocMissionScriptTags: [CYDONIA]
    missionWeights:
      0:
        STR_MARS_CYDONIA_MISSION: 100
    regionWeights:
      0:
        STR_MARS_ACIDALIA: 100
    useTable: false'''
EVENTS = '''  - name: STR_CYDONIA_LOCATED_EVENT
    description: STR_CYDONIA_LOCATED_EVENT_DESCRIPTION
    background: BACK13.SCR
    timer: 60
    adhocMissionScriptTags: [CYDONIA]
  - name: STR_RUINS_REVEALED_EVENT       # an alien interrogated on Mars: every ruin is on the map
    description: STR_RUINS_REVEALED_EVENT_DESCRIPTION
    background: BACK13.SCR
  - name: STR_RUINS_CAPTURED_EVENT       # a crew lands at a ruin without aliens: the loot, sent to the base
    description: STR_RUINS_CAPTURED_EVENT_DESCRIPTION
    background: BACK13.SCR
    points: 100
    everyMultiItemList:
      STR_ALIEN_ALLOYS: 30
      STR_MARTIAN_GLYPH_TABLET: 1
    randomMultiItemList:                 # one of these
      - {STR_PLASMA_PISTOL: 4, STR_PLASMA_PISTOL_CLIP: 12, STR_ALIEN_ALLOYS: 20}
      - {STR_PLASMA_RIFLE: 3, STR_PLASMA_RIFLE_CLIP: 9}
      - {STR_HEAVY_PLASMA: 2, STR_HEAVY_PLASMA_CLIP: 6}
      - {STR_SMALL_LAUNCHER: 1, STR_STUN_BOMB: 6, STR_ALIEN_GRENADE: 6}
      - {STR_PLASMA_RIFLE: 1, STR_PLASMA_RIFLE_CLIP: 3, STR_HEAVY_PLASMA: 1, STR_HEAVY_PLASMA_CLIP: 3, STR_ALIEN_GRENADE: 4}'''

MISSION_SCRIPTS = '''  - type: martianRuins         # on Mars: a ruin site every month until the shield key
    missionWeights:
      0:
        STR_MARTIAN_RUINS_MU: 50
        STR_MARTIAN_RUINS_ATLAN: 50
    regionWeights:
      0:
%(regions)s
    researchTriggers:
      STR_MARS_EXODUS: true
      STR_CYDONIA_SHIELD_KEY: false
    useTable: false
  - type: martianPyramid       # on Mars: the pyramid every month from the glyph tablets until the keystone is studied
    missionWeights:
      0:
        STR_MARTIAN_PYRAMID_MISSION: 100
    regionWeights:
      0:
%(regions)s
    researchTriggers:
      STR_MARS_EXODUS: true
      STR_MARTIAN_GLYPH_TABLET: true
      STR_MARTIAN_KEYSTONE: false
    useTable: false
  - type: marsPatrols          # on Mars: UFOs patrol over the Mars regions (two missions most months)
    missionWeights:
      0:
        STR_ALIEN_RESEARCH: 100
    regionWeights:
      0:
%(regions)s
    researchTriggers:
      STR_MARS_EXODUS: true
    useTable: false
  - type: marsPatrols2
    missionWeights:
      0:
        STR_ALIEN_RESEARCH: 100
    regionWeights:
      0:
%(regions)s
    executionOdds: 70
    researchTriggers:
      STR_MARS_EXODUS: true
    useTable: false
  - type: marsAlienBase        # on Mars: the aliens dig in (up to 3 bases, from the second month there)
    missionWeights:
      0:
        STR_ALIEN_BASE: 100
    regionWeights:
      0:
%(regions)s
    executionOdds: 40
    maxRuns: 3
    varName: marsAlienBases
    researchTriggers:
      STR_MARS_EXODUS: true
    useTable: false
  - type: recurringTerror      # UFO's own: terror on Earth's cities ends with the exodus
    researchTriggers:
      STR_MARS_EXODUS: false''' % {'regions': MARS_REGION_WEIGHTS}

# recovered as mission bounty only: no sprites, not equipment
ITEMS = '''  - type: STR_MARTIAN_GLYPH_TABLET
    size: 0.1
    weight: 3
    recoveryPoints: 20
  - type: STR_MARTIAN_KEYSTONE
    size: 0.2
    weight: 6
    recoveryPoints: 50'''

RESEARCH = '''  - name: STR_MARS_EXODUS        # finishing it starts the exodus (see exodus: below)
    cost: 450
    points: 50
    dependencies:
      - STR_THE_MARTIAN_SOLUTION
  - name: STR_MARTIAN_GLYPH_TABLET
    cost: 300
    points: 30
    needItem: true
    dependencies:
      - STR_MARS_EXODUS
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
  - name: STR_COMMANDER_PLUS      # stock: opens Cydonia or Bust at once, also on Earth, where it would be wasted
    unlocks: []
  - name: STR_CYDONIA_OR_BUST     # on Mars it is granted by entering any ruin or interrogating a commander (see exodus:)
    spawnedEvent: STR_CYDONIA_LOCATED_EVENT   # ...and it finds Cydonia on the Mars map
    dependencies:
      - STR_COMMANDER_PLUS
      - STR_CYDONIA_SHIELD_KEY'''

ARTICLES = '\n'.join('''  - id: %s
    type_id: 8
    section: STR_ALIEN_RESEARCH_UC
    listOrder: %d
    requires:
      - %s
    text: %s_UFOPEDIA''' % (t, 1900 + i, t, t) for i, t in enumerate(('STR_MARS_EXODUS', 'STR_MARTIAN_GLYPH_TABLET', 'STR_MARTIAN_KEYSTONE', 'STR_CYDONIA_SHIELD_KEY')))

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
    'STR_CYDONIA_SHIELD_KEY_UFOPEDIA': 'The keystone is one of the keys to the ancient shield around Cydonia. The aliens dug through the ruins to find it before we did. Without it they cannot raise the shield again, and they have given up the ruins.',
    'STR_MARS_EXODUS': 'Exodus to Mars',
    'STR_MARS_EXODUS_UFOPEDIA': 'The war on Earth cannot be won from Earth. The Council has agreed to the last plan left: X-COM leaves. Every soldier, scientist and engineer, every craft and every crate in our stores goes to Mars, to a base within reach of the alien stronghold, while Earth holds the line as long as it can. There is no coming back: the bases on Earth are abandoned.',
    'STR_EXODUS': 'EXODUS TO MARS',
    'STR_EXODUS_DESCRIPTION': 'The ships are ready. Every soldier, scientist and engineer, every craft and all our stores go to Mars; the bases on Earth are abandoned, and research and production under way are lost. Without X-COM, Earth will hold out for about {0} days. Choose the site of our base on Mars.',
    'STR_EXODUS_LAUNCH': 'LAUNCH',
    'STR_EXODUS_BASE': 'Mars Base',
    'STR_EARTH_FALLS_SOON': 'EARTH IS FALLING',
    'STR_EARTH_FALLS_SOON_DESCRIPTION': 'Reports from Earth grow desperate. The Council estimates that Earth can hold out for {0} more days.',
    'STR_EARTH_HAS_FALLEN': 'EARTH HAS FALLEN',
    'STR_EARTH_HAS_FALLEN_DESCRIPTION': 'The last cities have gone silent. Earth belongs to the aliens, and X-COM on Mars is alone.',
    'STR_EARTH_FALLS_IN_DAYS': 'Earth can hold out for {0} more days.',
    'STR_EARTH_COUNCIL': 'Earth Council',
    'STR_RUINS_FOUND': 'ANCIENT RUINS FOUND{NEWLINE}NO ALIEN ACTIVITY',
    'STR_RUINS_REVEALED_EVENT': 'MARTIAN RUINS',
    'STR_RUINS_REVEALED_EVENT_DESCRIPTION': 'The prisoner knows the old colony. Its ruins are now marked on our map. Reach them before the aliens do: ruins without aliens are ours to take.',
    'STR_RUINS_CAPTURED_EVENT': 'RUINS CAPTURED',
    'STR_RUINS_CAPTURED_EVENT_DESCRIPTION': 'No aliens here. Our soldiers walked through halls buried for millennia and found alien alloys, weapons that still work and a carved tablet. Everything is on its way to our base. One carving is everywhere on the walls: a face, and the hills around it.',
    'STR_MARS_CYDONIA_MISSION': 'Cydonia',
    'STR_CYDONIA_SITE': 'Cydonia',
    'STR_CYDONIA_LOCATED': 'THE ALIEN STRONGHOLD{NEWLINE}AT CYDONIA',
    'STR_CYDONIA_LOCATED_EVENT': 'CYDONIA',
    'STR_CYDONIA_LOCATED_EVENT_DESCRIPTION': 'Everything points to one place: Cydonia Mensae. The alien stronghold is marked on our map. Send our best team in a fully armed craft. There will be no second chance.',
}
STRINGS.update(mars_globe.REGION_STRINGS)
STRINGS.update(mars_globe.SPOT_STRINGS)

EXODUS = '\n'.join([
    '  research: STR_MARS_EXODUS',
    '  earthDays: 180              # Earth holds out this long with every country still on X-COM\'s side...',
    '  earthDaysMin: 30            # ...proportionally less with fewer, never less than this',
    '  finalSiteResearch: STR_CYDONIA_OR_BUST # granted by entering any ruin (fought or not) or interrogating a commander on Mars',
    '  ruins:                      # hidden at random on Mars; crafts in flight find them, any alien interrogated there tells of them all',
    '    count: 8',
    '    sites:                    # a ruins mission occupies one of them, as long as there are any',
    '      STR_MARTIAN_RUINS_MU: STR_MARS_RUINS_MU',
    '      STR_MARTIAN_RUINS_ATLAN: STR_MARS_RUINS_ATLAN',
    '    sightRange: 1000          # nautical miles; up to 50% every 10 minutes, less with distance',
    '    foundAlert: STR_RUINS_FOUND',
    '    captureEvent: STR_RUINS_CAPTURED_EVENT',
    '    revealEvent: STR_RUINS_REVEALED_EVENT',
    '  geoscapeBand: %d             # this geoscape palette band is rust while on Mars (Earth\'s greens are not shown)' % mars_globe.MARS_BAND,
    '  geoscapeColors:',
] + ['    - [%d, %d, %d]' % c for c in mars_globe.MARS_COLORS] + [
    '  base:                       # the Mars base: UFO\'s starting base, plus room for everyone who comes along',
    '    facilities:',
] + ['      - type: %s\n        x: %d\n        y: %d' % f for f in [
    ('STR_ACCESS_LIFT', 2, 2), ('STR_HANGAR', 2, 0), ('STR_HANGAR', 0, 4), ('STR_HANGAR', 4, 4),
    ('STR_LIVING_QUARTERS', 3, 2), ('STR_LIVING_QUARTERS', 1, 2), ('STR_LIVING_QUARTERS', 4, 2), ('STR_LIVING_QUARTERS', 1, 1),
    ('STR_GENERAL_STORES', 2, 3), ('STR_GENERAL_STORES', 0, 3), ('STR_GENERAL_STORES', 2, 4),
    ('STR_LABORATORY', 3, 3), ('STR_LABORATORY', 5, 2), ('STR_LABORATORY', 4, 1),
    ('STR_WORKSHOP', 4, 3), ('STR_WORKSHOP', 5, 3), ('STR_SMALL_RADAR_SYSTEM', 1, 3), ('STR_ALIEN_CONTAINMENT', 0, 2)]] + [
    '  globe:',
    '    textureSet: MARSTEX.DAT     # made by tools/tftd_import.py from UFO\'s globe textures',
    '    oceanPalette: %d             # no oceans: what shows between polygons is rust too' % mars_globe.MARS_BAND,
    '    oceanShading: false         # ...and is shaded like land (the ocean shading would take the whole rust band for sea)',
    '    textures:                   # UFOs brought down on Mars are fought on UFO\'s Mars terrain',
] + ['      - id: %d                   # %s\n        terrain:\n          - name: MARS' % (i, n) for i, n in enumerate(mars_globe.TEXTURE_NAMES)] + [
    '    polygons:                   # %d polygons from NASA\'s MOLA elevation data (tools/mars_globe.py)' % len(MARS_POLYGONS),
] + MARS_POLYGONS)

EXTRA_SPRITES = '\n'.join(['  - type: MARSTEX.DAT          # the Mars globe textures, made by tools/tftd_import.py',
                            '    width: 32', '    height: 32', '    files:'] +
                           ['      %d: Resources/MarsGlobe/MARSTEX_%02d.png' % (i, i) for i in range(3 * len(mars_globe.TEXTURE_SOURCES))])

HEADER = """# Mars Ruins: the Mars campaign. Needs the fire-improvements OXCE build (the exodus: a second world) and your
# own Terror from the Deep and UFO files: run
#   python3 tools/tftd_import.py --tftd <your TFTD folder> --ufo <your UFO folder>
# to copy in the ruin maps (TFTD's, repainted as dry ruins) and make the Mars globe textures (UFO's,
# recoloured). The Mars map itself is generated from NASA's MOLA elevation data (tools/mars_globe.py).
#
# GENERATED by tools/gen_mars_rules.py from OXCE's xcom1 (UFO) and xcom2 (TFTD) rulesets: edit that script,
# not this file.
#
# The campaign:
#   The Martian Solution -> Exodus to Mars (research). When it is done X-COM leaves Earth: every base is
#   abandoned, everyone and everything moves to one new base on Mars (placed like the first base), and Earth
#   holds out for 180 days (less if countries have already left X-COM); when it falls, the game is lost.
#   The Earth Council funds X-COM on Mars, as Earth's countries did.
#   On Mars: UFO patrols, alien bases, and 8 ruins hidden at random. Crafts in flight find them, and any alien
#   interrogated on Mars gives them all away. A crew landing at an empty ruin takes it without a battle (alloys,
#   weapons, a glyph tablet). Every month the aliens occupy one of the ruins (Mu or Atlantis map): a battle.
#   Entering any ruin, fought or not, or interrogating a commander on Mars finds Cydonia (Cydonia or Bust): it
#   appears on the Mars map at Cydonia Mensae: UFO's own two-stage final mission, flown to like any site.
#   Optional: glyph tablet researched -> a step pyramid every month: the surface (artefact site map), then the
#   vault (crypt map) -> Martian Keystone -> Cydonia Shield Key, after which the aliens leave the ruins alone.
"""

sections = [
    ('terrains', '\n'.join(terrain(n) for n in TERRAINS)),
    ('mapScripts', '\n'.join(script(n) for n in ('DEFAULT', 'ARTIFACT_P1', 'TLETH_P2_P3'))),
    ('alienDeployments', '\n'.join(DEPLOYMENTS + [CYDONIA_DEPLOYMENT])),
    ('regions', '\n'.join(mars_globe.regions())),
    ('countries', '\n'.join(mars_globe.COUNTRY)),
    ('alienMissions', '\n'.join(MISSIONS)),
    ('missionScripts', MISSION_SCRIPTS),
    ('adhocScripts', ADHOC_SCRIPTS),
    ('events', EVENTS),
    ('items', ITEMS),
    ('research', RESEARCH),
    ('ufopaedia', ARTICLES),
    ('exodus', EXODUS),
    ('extraSprites', EXTRA_SPRITES),
    ('extraStrings', '\n'.join('  - type: %s\n    strings:\n' % lang +
                               '\n'.join('      %s: "%s"' % (k, v.replace('"', '\\"')) for k, v in STRINGS.items())
                               for lang in ('en-US', 'en-GB'))),
]
out = HEADER + ''.join('\n%s:\n%s\n' % s for s in sections)
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(out)
print('wrote ' + os.path.abspath(out_path))

#!/usr/bin/env python3
"""Regenerate Mars_Ruins/Mars_Ruins.rul from OXCE's own rulesets.

    python3 tools/gen_mars_rules.py <OXCE>/bin/standard

Phase 0 of the Mars campaign: TFTD's sunken cities (Mu, Atlantis), artefact site (pyramid) and T'leth's crypt
as ancient Martian ruins, with the missions and research that lead to Cydonia. The terrain sets are renamed
with an MR_ prefix (tools/tftd_import.py copies them in, repainted by tools/mars_ruins_art.py, as different files
from the TFTD_Terror_Sites ones); the map scripts come from TFTD; the aliens are UFO's terror squads (ruins)
and the old colony's guardians, from TFTD (pyramid, see mars_alien_rules.py).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mars_alien_rules  # noqa: E402
import mars_globe  # noqa: E402

std = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'OXCE', 'bin', 'standard')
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
         '    placedItems: {STR_MARTIAN_GLYPH_TABLET: 1} # lies somewhere in the ruins; getting it out is enough, the aliens may stay',
         '    missionCompleteText: STR_GLYPH_TABLET_RECOVERED',
         '    objectiveComplete: [STR_MARTIAN_GLYPH_TABLET, 20]',
         briefing('STR_MARTIAN_RUINS', 'STR_MARTIAN_RUINS_BRIEFING')]
PYRAMID = ['    markerName: STR_MARTIAN_PYRAMID',
           '    alert: STR_MARTIAN_PYRAMID_DETECTED',
           '    alertBackground: BACK03.SCR',
           '    nextStage: STR_MARS_PYRAMID_P2',
           briefing('STR_MARTIAN_PYRAMID', 'STR_MARTIAN_PYRAMID_BRIEFING')]
VAULT = ['    shade: 15',
         '    placedItems: {STR_MARTIAN_KEYSTONE: 1} # lies somewhere in the vault; carried out through the way in, the pyramid is done',
         '    placedItemsNear: STR_REGENT_ROBED',
         '    missionCompleteText: STR_KEYSTONE_RECOVERED',
         '    objectiveComplete: [STR_MARTIAN_KEYSTONE, 50]',
         briefing('STR_MARTIAN_PYRAMID_VAULT', 'STR_MARTIAN_PYRAMID_VAULT_BRIEFING')]

# the ruins: UFO's terror squad (terrorists included) a Mars Crawler and Graspers, without civilians; the pyramid: the old colony's guardians
DEPLOYMENTS = [
    deployment('STR_MARS_RUINS_MU', mars_alien_rules.ruin(terror_data, 'MARS_MU'), 'MARS_MU', 'DEFAULT', (50, 50, 4), RUINS),
    deployment('STR_MARS_RUINS_ATLAN', mars_alien_rules.ruin(terror_data, 'MARS_ATLAN'), 'MARS_ATLAN', 'DEFAULT', (50, 50, 4), RUINS),
    deployment('STR_MARS_PYRAMID_P1', mars_alien_rules.PYRAMID, 'MARS_ALART', 'ARTIFACT_P1', (50, 50, 4), PYRAMID),
    deployment('STR_MARS_PYRAMID_P2', mars_alien_rules.VAULT, 'MARS_CRYPT', 'TLETH_P2_P3', (60, 60, 2), VAULT),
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
            site_mission('STR_MARS_CYDONIA_MISSION', 'STR_MARS_CYDONIA_LANDING', mars_globe.CYDONIA_ZONE),
            '''  - type: STR_MARS_BASE_ATTACK    # a battleship straight at X-COM's base; races with commanders
    points: 0
    objective: 6
    raceWeights:
      0: {STR_SECTOID: 25, STR_SNAKEMAN: 25, STR_FLOATER: 25, STR_ETHEREAL: 25}
    waves:
      - ufo: STR_BATTLESHIP
        count: 1
        trajectory: P8
        timer: 0''']

# Cydonia on the Mars map: Cydonia or Bust raises an event that places UFO's own final mission (both stages) as a
# site at Cydonia Mensae; the destination screen has no Cydonia button on Mars (fire-improvements)
CYDONIA_DEPLOYMENT = '''  - type: STR_MARS_CYDONIA_LANDING   # UFO's own final mission: on Mars a place on the map that stays
    markerName: STR_CYDONIA_SITE
    alert: STR_CYDONIA_LOCATED
    alertBackground: BACK03.SCR
    duration: [100000, 100000]
''' + mars_alien_rules.cydonia(data_block(entry(deploy_ufo, 'type', 'STR_MARS_CYDONIA_LANDING'))) + '''
  - type: STR_MARS_THE_FINAL_ASSAULT
''' + mars_alien_rules.final(data_block(entry(deploy_ufo, 'type', 'STR_MARS_THE_FINAL_ASSAULT')))
ADHOC_SCRIPTS = '''  - type: cydonia
    adhocMissionScriptTags: [CYDONIA]
    missionWeights:
      0:
        STR_MARS_CYDONIA_MISSION: 100
    regionWeights:
      0:
        STR_MARS_ACIDALIA: 100
    useTable: false
  - type: ruinsOccupied        # the aliens move into one of the ruins (see exodus: schedule)
    adhocMissionScriptTags: [MARS_RUINS]
    missionWeights:
      0:
        STR_MARTIAN_RUINS_MU: 50
        STR_MARTIAN_RUINS_ATLAN: 50
    regionWeights:
      0:
%s
    useTable: false
  - type: marsBaseAttack       # straight at X-COM's base
    adhocMissionScriptTags: [MARS_BASE_ATTACK]
    targetBaseOdds: 100
    missionWeights:
      0:
        STR_MARS_BASE_ATTACK: 100
    useTable: false''' % MARS_REGION_WEIGHTS
EVENTS = '''  - name: STR_CYDONIA_LOCATED_EVENT
    description: STR_CYDONIA_LOCATED_EVENT_DESCRIPTION
    background: BACK13.SCR
    timer: 60
    adhocMissionScriptTags: [CYDONIA]
  - name: STR_MARS_RUINS_OCCUPIED        # never shown: the site has its own alert
    adhocMissionScriptTags: [MARS_RUINS]
  - name: STR_MARS_ATTACK_WARNING
    description: STR_MARS_ATTACK_WARNING_DESCRIPTION
    background: BACK13.SCR
  - name: STR_MARS_BASE_ATTACK_EVENT     # never shown: the attack comes as it does on Earth
    adhocMissionScriptTags: [MARS_BASE_ATTACK]
  - name: STR_COMMANDER_KEYSTONE_EVENT   # a commander interrogated on Mars: a keystone without the pyramid
    description: STR_COMMANDER_KEYSTONE_EVENT_DESCRIPTION
    background: BACK13.SCR
    everyMultiItemList:
      STR_MARTIAN_KEYSTONE: 1
  - name: STR_RUINS_REVEALED_EVENT       # an alien interrogated on Mars: one or two more ruins are on the map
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

MISSION_SCRIPTS = '''  - type: marsPatrols          # on Mars: UFOs patrol over the Mars regions (two missions most months)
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

# lying somewhere on the map (placedItems); not equipment
ITEMS = '''  - type: STR_MARTIAN_GLYPH_TABLET
    size: 0.1
    weight: 6
    bigSprite: 100
    floorSprite: 100
    invWidth: 2
    invHeight: 2
    armor: 1000                # no explosion destroys it
    recoveryPoints: 20
  - type: STR_MARTIAN_KEYSTONE
    size: 0.2
    weight: 6
    bigSprite: 110
    floorSprite: 110
    invWidth: 2
    invHeight: 2
    armor: 1000                # no explosion destroys it
    recoveryPoints: 50'''

RESEARCH = '''  - name: STR_MARS_EXODUS        # opens the exodus to whoever has an Avenger (see exodus: below)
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
      - STR_MARS_EXODUS
  - name: STR_COMMANDER_PLUS      # stock: opens Cydonia or Bust at once, also on Earth, where it would be wasted
    unlocks: []
  - name: STR_CYDONIA_OR_BUST     # on Mars it is granted by finding the pyramid or interrogating a commander (see exodus:)
    spawnedEvent: STR_CYDONIA_LOCATED_EVENT   # ...and it finds Cydonia on the Mars map
    dependencies:
      - STR_COMMANDER_PLUS
      - STR_MARTIAN_KEYSTONE'''

ARTICLES = '\n'.join('''  - id: %s
    type_id: 8
    section: STR_ALIEN_RESEARCH_UC
    listOrder: %d
    requires:
      - %s
    text: %s_UFOPEDIA''' % (t, 1900 + i, t, t) for i, t in enumerate(('STR_MARS_EXODUS', 'STR_MARTIAN_GLYPH_TABLET', 'STR_MARTIAN_KEYSTONE')))

STRINGS = {
    'STR_MARTIAN_RUINS': 'Martian Ruins',
    'STR_MARTIAN_RUINS_DETECTED': 'ALIEN ACTIVITY AT{NEWLINE}ANCIENT RUINS',
    'STR_MARTIAN_RUINS_BRIEFING': "The aliens are digging in ruins far older than any city around them. The carvings match those in the alien records of Mars. They came for a carved tablet, and it is lying somewhere in these ruins. Find it and bring it out: there is no need to fight every alien here. Carry the tablet to the transport, get everyone aboard and click on the 'Abort Mission' icon.",
    'STR_MARTIAN_PYRAMID': 'Martian Pyramid',
    'STR_MARTIAN_PYRAMID_DETECTED': 'A STEP PYRAMID,{NEWLINE}STILL GUARDED',
    'STR_MARTIAN_PYRAMID_BRIEFING': 'A step pyramid, the largest building of the old colony. Even the invaders keep out of it: the guards its builders left behind are still at their posts. There is no need to fight them all: the way down to the vault is inside the pyramid. Get the team to it and click on the \'Abort Mission\' icon; whoever stands there goes down. If we fail, the pyramid will still be here.',
    'STR_MARTIAN_PYRAMID_VAULT': 'The Vault',
    'STR_MARTIAN_PYRAMID_VAULT_BRIEFING': 'The vault under the pyramid. The builders of the colony never left it, and neither did the things they made to keep watch. The keystone, the key to Cydonia, is down here, close to their ruler. Find it and carry it back to the room we came in by, then click on the \'Abort Mission\' icon: whoever stands there gets out. The guards can keep the rest. If we leave without the keystone, we can come back for it.',
    'STR_MARS_RUINS_MU': 'MARTIAN RUINS',
    'STR_MARS_RUINS_ATLAN': 'MARTIAN RUINS',
    'STR_MARS_PYRAMID_P1': 'MARTIAN PYRAMID',
    'STR_MARS_PYRAMID_P2': 'MARTIAN PYRAMID - THE VAULT',
    'STR_MARTIAN_RUINS_MU': 'Martian Ruins',
    'STR_MARTIAN_RUINS_ATLAN': 'Martian Ruins',
    'STR_MARTIAN_PYRAMID_MISSION': 'Martian Pyramid',
    'STR_MARTIAN_GLYPH_TABLET': 'Martian Glyph Tablet',
    'STR_MARTIAN_KEYSTONE': 'Martian Keystone',
    'STR_GLYPH_TABLET_RECOVERED': 'GLYPH TABLET RECOVERED',
    'STR_KEYSTONE_RECOVERED': 'KEYSTONE RECOVERED',
    'STR_MARTIAN_GLYPH_TABLET_UFOPEDIA': 'The tablet is far older than any human city. The face carved on it is not human, and below it the same glyphs are on the oldest stones of our own pyramids. Read together, the glyphs are a map. They point to a step pyramid, the largest building of the colony, and to something sealed in the vault beneath it.',
    'STR_MARTIAN_KEYSTONE_UFOPEDIA': 'The keystone is a lattice of crystal and metal that still holds a charge after thousands of years. Its pattern repeats in the shield around Cydonia: the builders sealed the place, and this stone is one of its keys. With it aboard, our craft can pass the shield and land at the alien stronghold.',
    'STR_MARS_EXODUS': 'Exodus to Mars',
    'STR_MARS_EXODUS_UFOPEDIA': 'The war on Earth cannot be won from Earth. The Council has agreed to the last plan left: X-COM leaves. Every soldier, scientist and engineer, every craft and every crate in our stores goes to Mars, to a base within reach of the alien stronghold, while Earth holds the line as long as it can. There is no coming back: the bases on Earth are abandoned.{NEWLINE}{NEWLINE}Only an Avenger can lead the ships there. When we have one, with full tanks, choose it on the Geoscape and press MARS instead of picking a target.',
    'STR_EXODUS': 'EXODUS TO MARS',
    'STR_EXODUS_DESCRIPTION': 'The Avenger is ready to lead us. Every soldier, scientist and engineer, every craft and all our stores go to Mars; the bases on Earth are abandoned, and research and production under way are lost. Without X-COM, Earth will hold out for about {0} days. Choose the site of our base on Mars.',
    'STR_EXODUS_LAUNCH': 'LAUNCH',
    'STR_EXODUS_BUTTON': 'MARS',
    'STR_EXODUS_BASE': 'Mars Base',
    'STR_EARTH_FALLS_SOON': 'EARTH IS FALLING',
    'STR_EARTH_FALLS_SOON_DESCRIPTION': 'Reports from Earth grow desperate. The Council estimates that Earth can hold out for {0} more days.',
    'STR_EARTH_HAS_FALLEN': 'EARTH HAS FALLEN',
    'STR_EARTH_HAS_FALLEN_DESCRIPTION': 'The last cities have gone silent. Earth belongs to the aliens, and X-COM on Mars is alone.',
    'STR_EARTH_FALLS_IN_DAYS': 'Earth can hold out for {0} more days.',
    'STR_EARTH_COUNCIL': 'Earth Council',
    'STR_MARS_ATTACK_WARNING': 'THE ALIENS ARE LOOKING FOR US',
    'STR_MARS_ATTACK_WARNING_DESCRIPTION': 'Alien signals are closing in on our base. They will find it within a week or so. Get the base defences and the garrison ready. The aliens only have time for this because nobody disturbs them at the ruins of the old colony: if we set foot in one of the ruins first, they will have to turn back.',
    'STR_COMMANDER_KEYSTONE_EVENT': 'THE COMMANDER TALKS',
    'STR_COMMANDER_KEYSTONE_EVENT_DESCRIPTION': 'The commander carried the secret of Cydonia: the stronghold lies behind an ancient shield, and a keystone opens it. The commander has told us where a second keystone was hidden. A team is bringing it to our base. Our scientists have to study it before a craft can land at Cydonia.',
    'STR_CYDONIA_SHIELDED': 'The shield around Cydonia turned {0} back. We have to research a Martian Keystone before we can land there.',
    'STR_MARS_BASE_ATTACK': 'Attack on our base',
    'STR_RUINS_FOUND': 'ANCIENT RUINS FOUND{NEWLINE}NO ALIEN ACTIVITY',
    'STR_RUINS_REVEALED_EVENT': 'MARTIAN RUINS',
    'STR_RUINS_REVEALED_EVENT_DESCRIPTION': 'The prisoner told us where to find ruins of the old colony, now marked on our map. Others may know of more. What lies ahead:{NEWLINE}- A ruin: bring out the carved tablet and study it. It shows the way to the pyramid. So can a captured navigator or leader.{NEWLINE}- The pyramid: bring the keystone out of its vault and study it. It opens the shield around Cydonia. A captured commander can lead us to another.{NEWLINE}Take what we came for and leave: we do not have to kill every alien.',
    'STR_RUINS_CAPTURED_EVENT': 'RUINS CAPTURED',
    'STR_RUINS_CAPTURED_EVENT_DESCRIPTION': 'No aliens here. Our soldiers walked through halls buried for millennia and found alien alloys, weapons that still work and a carved tablet. Everything is on its way to our base. The tablet should go to our scientists first.',
    'STR_MARS_CYDONIA_MISSION': 'Cydonia',
    'STR_CYDONIA_SITE': 'Cydonia',
    'STR_CYDONIA_LOCATED': 'THE ALIEN STRONGHOLD{NEWLINE}AT CYDONIA',
    'STR_CYDONIA_LOCATED_EVENT': 'CYDONIA',
    'STR_CYDONIA_LOCATED_EVENT_DESCRIPTION': 'Everything points to one place: Cydonia Mensae. The alien stronghold is marked on our map. An ancient shield covers it: until we understand its keystone, no craft can land there. When the way is open, send our best team. There will be no second chance.',
}
STRINGS.update(mars_globe.REGION_STRINGS)
STRINGS.update(mars_globe.SPOT_STRINGS)

EXODUS = '\n'.join([
    '  research: STR_MARS_EXODUS',
    '  needsSpacecraft: true       # launched from a fully fuelled Avenger, as Cydonia is in UFO',
    '  earthDays: 180              # Earth holds out this long with every country still on X-COM\'s side...',
    '  earthDaysMin: 30            # ...proportionally less with fewer, never less than this',
    '  finalSiteResearch: STR_CYDONIA_OR_BUST # granted by finding the pyramid or interrogating a commander on Mars',
    '  finalSite: STR_MARS_CYDONIA_LANDING # shielded: no landing until the key is researched',
    '  finalSiteKey: STR_MARTIAN_KEYSTONE',
    '  finalSiteShielded: STR_CYDONIA_SHIELDED',
    '  commanderEvent: STR_COMMANDER_KEYSTONE_EVENT # a commander interrogated on Mars: a keystone without the pyramid',
    '  ruins:                      # hidden at random on Mars; crafts in flight find them, any alien interrogated there tells of one or two',
    '    count: 8',
    '    sites:                    # a ruins mission occupies one of them, as long as there are any',
    '      STR_MARTIAN_RUINS_MU: STR_MARS_RUINS_MU',
    '      STR_MARTIAN_RUINS_ATLAN: STR_MARS_RUINS_ATLAN',
    '    sightRange: 300           # nautical miles; up to 50% every 10 minutes, less with distance',
    '    foundAlert: STR_RUINS_FOUND',
    '    captureEvent: STR_RUINS_CAPTURED_EVENT',
    '    revealEvent: STR_RUINS_REVEALED_EVENT',
    '    revealCount: [1, 2]       # hidden ruins each interrogated alien knows of',
    '  pyramid:                    # one, hidden at random, always guarded, there until it is won',
    '    mission: STR_MARTIAN_PYRAMID_MISSION',
    '    deployment: STR_MARS_PYRAMID_P1',
    '    sightRange: 500           # the largest building of all',
    '    research: STR_MARTIAN_GLYPH_TABLET',
    '    ranks: [STR_LIVE_NAVIGATOR, STR_LIVE_LEADER]',
    '  alienBase:                  # there from the start, hidden; races with commanders',
    '    deployment: STR_ALIEN_BASE_ASSAULT',
    '    races: [STR_SECTOID, STR_SNAKEMAN, STR_FLOATER, STR_ETHEREAL]',
    '    sightRange: 1000          # alien bases on Mars',
    '  schedule:                   # days after the exodus; untilRuins: not once X-COM has entered a ruin',
    '    - {day: 21, every: 30, event: STR_MARS_RUINS_OCCUPIED}',
    '    - {day: 35, every: 30, event: STR_MARS_ATTACK_WARNING, popup: true, untilRuins: true}',
    '    - {day: 42, every: 30, event: STR_MARS_BASE_ATTACK_EVENT, untilRuins: true}',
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

ALIEN_BIG, ALIEN_FLOOR, ALIEN_PICTURES = mars_alien_rules.sprites()
EXTRA_SPRITES = '\n'.join(['  - type: BIGOBS.PCK            # the glyph tablet and the keystone, drawn by tools/mars_tablet_sprites.py',
                            '    width: 32', '    height: 48', '    files:', '      100: Sprites/TABLET_BIG.png'] + ALIEN_BIG + ['      110: Sprites/KEYSTONE_BIG.png'] + [
                            '  - type: FLOOROB.PCK', '    width: 32', '    height: 40', '    files:', '      100: Sprites/TABLET_FLOOR.png'] + ALIEN_FLOOR + ['      110: Sprites/KEYSTONE_FLOOR.png'] + ALIEN_PICTURES + [
                           '  - type: MARSTEX.DAT          # the Mars globe textures, made by tools/tftd_import.py',
                            '    width: 32', '    height: 32', '    files:'] +
                           ['      %d: Resources/MarsGlobe/MARSTEX_%02d.png' % (i, i) for i in range(3 * len(mars_globe.TEXTURE_SOURCES))])

HEADER = """# Mars Ruins: the Mars campaign. Needs the fire-improvements OXCE build (the exodus: a second world) and your
# own Terror from the Deep and UFO files: run
#   python3 tools/tftd_import.py --tftd <your TFTD folder> --ufo <your UFO folder> --sprites <downloaded sprites>
# to copy in the ruin maps (TFTD's, repainted as dry ruins) and make the Mars globe textures (UFO's,
# recoloured). The Mars map itself is generated from NASA's MOLA elevation data (tools/mars_globe.py).
#
# GENERATED by tools/gen_mars_rules.py from OXCE's xcom1 (UFO) and xcom2 (TFTD) rulesets: edit that script,
# not this file.
#
# The campaign:
#   The Martian Solution -> Exodus to Mars (research). With it and a fully fuelled Avenger (the MARS button where UFO
#   has Cydonia's, on the craft's destination screen) X-COM leaves Earth: every base is
#   abandoned, everyone and everything moves to one new base on Mars (placed like the first base), and Earth
#   holds out for 180 days (less if countries have already left X-COM); when it falls, the game is lost.
#   The Earth Council funds X-COM on Mars, as Earth's countries did.
#   On Mars, hidden at random: 8 ruins, a step pyramid and an alien base. Crafts in flight find them.
#   Ruins: empty ones are captured without a battle (alloys, weapons, a glyph tablet). Every month from the third
#   week the aliens occupy one: a battle (Mu or Atlantis map), with the tablet lying somewhere in it.
#   Three ways to Cydonia:
#     glyph tablet -> researched: the pyramid is found -> the keystone carried out of its vault
#     a navigator or leader interrogated on Mars -> the pyramid is found -> a keystone
#     a commander interrogated on Mars (alien base, or defending ours) -> a keystone, no pyramid
#   The pyramid's garrison is the old colony's own: from TFTD Tasoth and a Triscene above, Aquatoids, Bio-Drones and
#   Tentaculats in the vault; from other mods (download them, see tools/mars_downloaded.py) Scorpoids above, two
#   Sentinels and the Ethereal Regent, near the keystone, below. A Mars Crawler joins the aliens in a ruin. Graspers grow in the
#   ruins and around the pyramid where TFTD had plants: they never move and need not be killed. In Cydonia Calcium Men
#   replace some soldiers, and an Ethereal Grand Master one of the commanders.
#   Cydonia is on the map once the pyramid is found or a commander talks, but shielded until the keystone is
#   researched: UFO's own two-stage final mission. Without a ruin entered for six weeks the aliens attack the base.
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
    ('units', mars_alien_rules.units()),
    ('armors', mars_alien_rules.armors()),
    ('items', ITEMS + '\n' + mars_alien_rules.items()),
    ('research', RESEARCH + '\n' + mars_alien_rules.research()),
    ('ufopaedia', ARTICLES + '\n' + mars_alien_rules.articles()),
    ('exodus', EXODUS),
    ('extraSprites', EXTRA_SPRITES),
    ('extraSounds', mars_alien_rules.sounds()),
    ('extraStrings', '\n'.join('  - type: %s\n    strings:\n' % lang +
                               '\n'.join('      %s: "%s"' % (k, v.replace('"', '\\"')) for k, v in dict(STRINGS, **mars_alien_rules.STRINGS).items())
                               for lang in ('en-US', 'en-GB'))),
]
out = HEADER + ''.join('\n%s:\n%s\n' % s for s in sections)
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(out)
print('wrote ' + os.path.abspath(out_path))

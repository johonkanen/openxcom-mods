#!/usr/bin/env python3
"""Regenerate Mars_Ruins/Mars_Ruins.rul from OXCE's own rulesets.

    python3 tools/gen_mars_rules.py <OXCE>/bin/standard

Phase 0 of the Mars campaign: TFTD's sunken cities, artefact site and T'leth as ancient Martian ruins. The
terrain sets are renamed with an MR_ prefix (tools/tftd_import.py copies them in recoloured to rust and
sandstone, as different files from the TFTD_Terror_Sites ones); the map scripts come from TFTD; the aliens
are UFO's Cydonia garrison.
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


terrains_tftd = text('xcom2', 'terrains.rul')
scripts_tftd = text('xcom2', 'mapScripts.rul')
deploy_ufo = text('xcom1', 'alienDeployments.rul')
cydonia = entry(deploy_ufo, 'type', 'STR_MARS_CYDONIA_LANDING')
cydonia_data = re.search(r'^    data:\n.*?(?=^    \w)', cydonia, re.S | re.M).group(0)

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
    'MARS_GRUNGE': ('GRUNGE', 'artefact site, the vault below'),
    'MARS_A_BASE': ('A_BASE', 'alien colony, inside'),
    'MARS_ALSHIP': ('ALSHIP', "T'leth, stage 1"),
    'MARS_LEVEL': ('LEVEL', "T'leth, stage 2"),
    'MARS_CRYPT': ('CRYPT', "T'leth, stage 3"),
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


def deployment(dtype, terrain_name, script_name, size, shade=None, next_stage=None, objective=None):
    lines = ['  - type: ' + dtype, cydonia_data.rstrip('\n'),
             '    width: %d\n    length: %d\n    height: %d' % size,
             '    terrains:\n      - ' + terrain_name,
             '    script: MARS_' + script_name]
    if shade is not None:
        lines.append('    shade: %d' % shade)
    if next_stage:
        lines.append('    nextStage: ' + next_stage)
    if objective is not None:
        lines.append('    objectiveType: %d' % objective)
    lines.append('    briefing:\n      title: %s\n      desc: STR_MARS_RUINS_BRIEFING\n      palette: 2\n      textOffset: 34' % dtype)
    return '\n'.join(lines)


DEPLOYMENTS = [
    deployment('STR_MARS_RUINS_MU', 'MARS_MU', 'DEFAULT', (50, 50, 4)),
    deployment('STR_MARS_RUINS_ATLAN', 'MARS_ATLAN', 'DEFAULT', (50, 50, 4)),
    deployment('STR_MARS_PYRAMID_P1', 'MARS_ALART', 'ARTIFACT_P1', (50, 50, 4), next_stage='STR_MARS_PYRAMID_P2'),
    deployment('STR_MARS_PYRAMID_P2', 'MARS_GRUNGE', 'ARTIFACT_P2', (40, 40, 4), shade=15),
    deployment('STR_MARS_HIVE', 'MARS_A_BASE', 'ALIEN_COLONY_P2', (60, 60, 4)),
    deployment('STR_MARS_TEMPLE_P1', 'MARS_ALSHIP', 'TLETH_P1', (60, 60, 2), shade=15, next_stage='STR_MARS_TEMPLE_P2'),
    deployment('STR_MARS_TEMPLE_P2', 'MARS_LEVEL', 'TLETH_P2_P3', (60, 60, 2), shade=15, next_stage='STR_MARS_TEMPLE_P3'),
    deployment('STR_MARS_TEMPLE_P3', 'MARS_CRYPT', 'TLETH_P2_P3', (60, 60, 2), shade=15),
]
STRINGS = {
    'STR_MARS_RUINS_MU': 'MARTIAN RUINS',
    'STR_MARS_RUINS_ATLAN': 'MARTIAN RUINS',
    'STR_MARS_PYRAMID_P1': 'STEP PYRAMID',
    'STR_MARS_PYRAMID_P2': 'STEP PYRAMID - THE VAULT',
    'STR_MARS_HIVE': 'ALIEN HIVE',
    'STR_MARS_TEMPLE_P1': 'BURIED TEMPLE - THE APPROACH',
    'STR_MARS_TEMPLE_P2': 'BURIED TEMPLE - THE HALLS',
    'STR_MARS_TEMPLE_P3': 'BURIED TEMPLE - THE CRYPT',
    'STR_MARS_RUINS_BRIEFING': 'Ruins older than any human city. The aliens are here for what was left inside: eliminate them and recover what you can.',
}

out = '''# Mars Ruins (Phase 0 of the Mars campaign): ancient Martian ruins built from Terror from the Deep's sunken
# cities, artefact site and T'leth, recoloured to rust and sandstone. The TFTD files are NOT in this repository:
# run
#   python3 tools/tftd_import.py --tftd <your TFTD folder> --ufo <your UFO folder>
# to copy them in from your own copy of Terror from the Deep.
#
# GENERATED by tools/gen_mars_rules.py from OXCE's xcom1 (UFO) and xcom2 (TFTD) rulesets: edit that script,
# not this file.
#
# Look test only so far: terrains, map scripts and deployments (UFO's Cydonia garrison). Nothing spawns these
# missions in a campaign yet.

terrains:
%(terrains)s

mapScripts:
%(scripts)s

alienDeployments:
%(deployments)s

extraSounds:
  - type: BATTLE.CAT
    files:
%(sounds)s

extraStrings:
%(strings)s
''' % {
    'terrains': '\n'.join(terrain(n) for n in TERRAINS),
    'scripts': '\n'.join(script(n) for n in ('DEFAULT', 'ARTIFACT_P1', 'ARTIFACT_P2', 'ALIEN_COLONY_P2', 'TLETH_P1', 'TLETH_P2_P3')),
    'deployments': '\n'.join(DEPLOYMENTS),
    'sounds': '\n'.join('      %d: %s' % (SOUND_BASE + i, f) for i, f in enumerate(SOUND_FILES)),
    'strings': '\n'.join('  - type: %s\n    strings:\n' % lang + '\n'.join('      %s: "%s"' % kv for kv in STRINGS.items())
                         for lang in ('en-US', 'en-GB')),
}
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(out)
print('wrote ' + os.path.abspath(out_path))

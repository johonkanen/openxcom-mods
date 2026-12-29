"""Rules for the old colony's guardians (Mars_Ruins), used by gen_mars_rules.py; the files come from mars_aliens.py
and, for the aliens other modders drew, mars_downloaded.py.

Stats start from OXCE's xcom2 (TFTD) rules. Changed for UFO: smoke does not hurt them, sonic weapons are plasma, the
Triscene's armour (TFTD 120/110/110) is within reach of UFO's weapons, the Bio-Drone explodes like a Cyberdisc but
does not set the floor alight, and a Tentaculat's victim hatches another Tentaculat.
"""
import re

import mars_downloaded
from mars_aliens import ALIENS as TFTD, all_sounds, sound

# name: (has an inventory corpse, floor corpses)
ALIENS = {n: (a[2] is not None, len(a[3])) for n, a in TFTD.items()}
ALIENS.update({n: (n != 'MARS_CRAWLER', 1 if n != 'MARS_CRAWLER' else 4) for n in mars_downloaded.ALIENS})

# unit: (race, rank, stats, armour, extras)
STATS = ('tu', 'stamina', 'health', 'bravery', 'reactions', 'firing', 'throwing', 'strength', 'psiStrength', 'psiSkill', 'melee')
UNITS = [
    ('STR_AQUATOID_SOLDIER', 'AQUATOID', 'STR_LIVE_SOLDIER', (54, 90, 35, 80, 63, 58, 58, 30, 40, 0, 76), 'AQUATOID_ARMOR0',
     dict(standHeight=16, kneelHeight=12, value=12, deathSound=sound('AQUATOID_DEATH'), intelligence=4, aggression=2, energyRecovery=30, fireReaction='flee')),
    ('STR_AQUATOID_SEER', 'AQUATOID', 'STR_LIVE_SEER', (54, 90, 40, 80, 63, 52, 58, 30, 50, 40, 76), 'AQUATOID_ARMOR0',
     dict(standHeight=16, kneelHeight=12, value=20, deathSound=sound('AQUATOID_DEATH'), intelligence=7, aggression=0, energyRecovery=30, fireReaction='flee')),
    ('STR_TASOTH_SOLDIER', 'TASOTH', 'STR_LIVE_SOLDIER', (56, 100, 110, 60, 75, 54, 62, 70, 30, 0, 78), 'TASOTH_ARMOR0',
     dict(standHeight=22, kneelHeight=14, value=18, deathSound=sound('TASOTH_DEATH'), intelligence=4, aggression=2, energyRecovery=40)),
    ('STR_TASOTH_HIGH_GUARD', 'TASOTH', 'STR_LIVE_HIGH_GUARD', (66, 100, 130, 80, 80, 65, 62, 70, 50, 30, 78), 'TASOTH_ARMOR0',
     dict(standHeight=22, kneelHeight=14, value=24, deathSound=sound('TASOTH_DEATH'), intelligence=8, aggression=2, energyRecovery=40)),
    ('STR_TRISCENE_TERRORIST', 'TRISCENE', 'STR_LIVE_TERRORIST', (72, 90, 158, 90, 64, 70, 0, 120, 100, 0, 80), 'TRISCENE_ARMOR0',
     dict(standHeight=23, kneelHeight=16, value=40, deathSound=sound('TRISCENE_DEATH'), moveSound=sound('TRISCENE_MOVE'), intelligence=3,
          aggression=2, energyRecovery=40, livingWeapon='true', fireReaction='charge',
          builtInWeapons='[MARS_TRISCENE_BITE, MARS_TRISCENE_CANNON]')),
    ('STR_BIODRONE_TERRORIST', 'BIODRONE', 'STR_LIVE_TERRORIST', (80, 120, 110, 100, 40, 80, 0, 80, 90, 0, 1), 'BIODRONE_ARMOR0',
     dict(standHeight=17, kneelHeight=12, floatHeight=2, value=25, deathSound=sound('BIODRONE_DEATH'), moveSound=sound('BIODRONE_MOVE'),
          intelligence=7, aggression=1, energyRecovery=50, specab=1, livingWeapon='true')),
    ('STR_TENTACULAT_TERRORIST', 'TENTACULAT', 'STR_LIVE_TERRORIST', (99, 140, 96, 110, 80, 0, 0, 100, 100, 0, 80), 'TENTACULAT_ARMOR0',
     dict(standHeight=22, kneelHeight=18, floatHeight=2, value=30, deathSound=sound('TENTACULAT_DEATH'), moveSound=sound('TENTACULAT_MOVE'),
          intelligence=8, aggression=2, energyRecovery=40, livingWeapon='true', fireReaction='charge')),
    ('STR_MARS_ZOMBIE', 'MARS_ZOMBIE', 'STR_LIVE_TERRORIST', (40, 110, 84, 110, 40, 0, 0, 84, 80, 0, 80), 'MARS_ZOMBIE_ARMOR',
     dict(standHeight=18, kneelHeight=18, value=18, intelligence=3, aggression=2, energyRecovery=20,
          spawnUnit='STR_TENTACULAT_TERRORIST', livingWeapon='true')),
    # from other mods (mars_downloaded.py), with stats of our own
    # two fights: cut down (or stunned) in its robe, the Regent steps out of it as the second unit, unhurt
    ('STR_REGENT_ROBED', 'ETHEREAL', 'STR_LIVE_RULER', (66, 110, 90, 110, 75, 75, 60, 50, 80, 55, 80), 'REGENT_ARMOR_ROBE',
     dict(standHeight=22, kneelHeight=22, value=25, deathSound=9, intelligence=8, aggression=0, energyRecovery=40, fireReaction='flee',
          spawnUnit='STR_REGENT_RULER')),
    ('STR_REGENT_RULER', 'REGENT', 'STR_LIVE_RULER', (80, 120, 110, 110, 85, 80, 0, 60, 90, 65, 85), 'REGENT_ARMOR0',
     dict(standHeight=22, kneelHeight=22, value=50, deathSound=9, intelligence=8, aggression=2, energyRecovery=50, livingWeapon='true')),
    ('STR_SCORPOID_GUARD', 'SCORPOID', 'STR_LIVE_SOLDIER', (70, 90, 80, 90, 75, 62, 55, 60, 50, 0, 78), 'SCORPOID_ARMOR0',
     dict(standHeight=22, kneelHeight=14, value=22, deathSound=sound('SCORPOID_DEATH'), intelligence=5, aggression=1, energyRecovery=40)),
    ('STR_SENTINEL_TERRORIST', 'SENTINEL', 'STR_LIVE_TERRORIST', (66, 100, 100, 110, 85, 75, 0, 80, 110, 0, 1), 'SENTINEL_ARMOR0',
     dict(standHeight=20, kneelHeight=16, floatHeight=2, value=25, deathSound=23, moveSound=40, intelligence=4, aggression=0, energyRecovery=50,
          livingWeapon='true')),
    ('STR_MARS_CRAWLER_TERRORIST', 'MARS_CRAWLER', 'STR_LIVE_TERRORIST', (90, 120, 150, 90, 60, 0, 0, 90, 60, 0, 78), 'MARS_CRAWLER_ARMOR0',
     dict(standHeight=21, kneelHeight=16, value=30, deathSound=9, intelligence=2, aggression=2, energyRecovery=40, livingWeapon='true',
          fireReaction='charge')),
    # grows where TFTD had its plants, never moves, and strikes whoever comes next to it
    ('STR_GRASPER_TERRORIST', 'GRASPER', 'STR_LIVE_TERRORIST', (60, 100, 55, 110, 80, 0, 0, 45, 110, 0, 85), 'GRASPER_ARMOR0',
     dict(standHeight=12, kneelHeight=12, value=8, deathSound=sound('TENTACULAT_DEATH'), intelligence=1, aggression=0, energyRecovery=60,
          livingWeapon='true', rooted='true', canPanic='false', canBeMindControlled='false')),
    ('STR_CALCIUM_MAN_SOLDIER', 'CALCIUM_MAN', 'STR_LIVE_SOLDIER', (60, 100, 95, 90, 62, 62, 60, 75, 45, 0, 80), 'CALCIUM_MAN_ARMOR0',
     dict(standHeight=22, kneelHeight=22, value=22, deathSound=6, intelligence=4, aggression=2, energyRecovery=40, capturable='false')),
    ('STR_ETHEREAL_GRAND_MASTER', 'GRAND_MASTER', 'STR_LIVE_RULER', (74, 110, 95, 110, 90, 85, 80, 60, 100, 70, 85), 'GRAND_MASTER_ARMOR0',
     dict(standHeight=20, kneelHeight=15, value=80, deathSound=9, intelligence=8, aggression=1, energyRecovery=40, fireReaction='flee', capturable='false')),
    # UFO's Ethereal Commander in a white robe, for Cydonia's last stage
    ('STR_ETHEREAL_LEGATE', 'ETHEREAL', 'STR_LIVE_COMMANDER', (68, 96, 55, 80, 75, 74, 80, 48, 65, 50, 85), 'ETHEREAL_LEGATE_ARMOR',
     dict(standHeight=20, kneelHeight=15, value=40, deathSound=9, intelligence=8, aggression=1, energyRecovery=40, capturable='false')),
]
# damage taken: none, bullets, fire, explosives, laser, plasma, stun, melee, acid, smoke
ARMORS = [
    ('AQUATOID_ARMOR0', 'MR_AQUA.PCK', 15, 1, (4, 3, 2, 2), '[1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.4, 1.5, 0.0]', '[2]', 'AQUATOID', {}),
    ('TASOTH_ARMOR0', 'MR_TASOTHS.PCK', 14, 1, (20, 20, 20, 10), '[1.0, 0.8, 0.4, 0.9, 0.7, 1.2, 1.1, 0.9, 1.0, 0.0]', '[3]', 'TASOTH', {}),
    ('TRISCENE_ARMOR0', 'MR_TRISCEN.PCK', 20, 2, (80, 70, 60, 8), '[1.0, 0.9, 0.9, 0.9, 0.8, 0.9, 0.9, 1.1, 1.0, 0.0]', '[92, 89, 90, 91]', 'TRISCENE',
     dict(allowInv='false')),
    ('TENTACULAT_ARMOR0', 'MR_TENTAC.PCK', 19, 1, (40, 25, 15, 5), '[1.0, 0.8, 1.0, 1.5, 0.9, 1.1, 1.1, 1.1, 1.0, 0.0]', '[2]', 'TENTACULAT',
     dict(allowInv='false', movementType=1)),
    ('BIODRONE_ARMOR0', 'MR_BIODRON.PCK', 16, 1, (25, 15, 10, 5), '[1.0, 1.0, 0.6, 0.6, 0.7, 0.9, 0.9, 1.4, 1.0, 0.0]', '[2]', 'BIODRONE',
     dict(allowInv='false', movementType=1, constantAnimation='true')),
    # UFO's zombie, leaving a Tentaculat's corpse
    ('MARS_ZOMBIE_ARMOR', 'ZOMBIE.PCK', 4, 1, (4, 4, 4, 4), '[1.0, 0.6, 1.0, 0.8, 0.7, 0.7, 0.0, 1.0, 1.0, 0.0]', '[3]', 'TENTACULAT',
     dict(allowInv='false', painImmune='true', deathFrames=18)),
    # its death: the robe opens and the being in it stands up. overKill: not even the largest blast skips the second fight
    ('REGENT_ARMOR_ROBE', 'MR_REGENT_ROBED.PCK', 4, 1, (25, 25, 20, 10), '[1.0, 0.9, 0.7, 0.9, 0.8, 0.8, 0.8, 1.0, 1.0, 0.0]', '[3]', 'REGENT',
     dict(deathFrames=mars_downloaded.REGENT_DEATHS[0], overKill=100)),     # does not fly: it would start on the walls, far from the keystone
    ('REGENT_ARMOR0', 'MR_REGENT.PCK', 4, 1, (18, 16, 14, 14), '[1.0, 0.9, 0.7, 0.9, 0.9, 0.7, 0.8, 1.1, 1.0, 0.0]', '[3]', 'REGENT',
     dict(allowInv='false', movementType=1, deathFrames=mars_downloaded.REGENT_DEATHS[1])),
    ('SCORPOID_ARMOR0', 'MR_SCORPOID.PCK', 0, 1, (35, 32, 28, 15), '[1.0, 0.8, 1.2, 0.9, 0.9, 0.9, 1.0, 0.8, 0.8, 0.0]', '[3]', 'SCORPOID',
     dict(spriteInv='MARS_SCORPOID_INV', deathFrames=4)),
    ('SENTINEL_ARMOR0', 'MR_SENTINEL.PCK', 1, 1, (40, 35, 30, 20), '[1.0, 0.8, 0.2, 1.1, 0.7, 1.0, 0.8, 1.0, 1.0, 0.0]', '[3]', 'SENTINEL',
     dict(allowInv='false', movementType=1)),
    ('MARS_CRAWLER_ARMOR0', 'MR_MARS_CRAWLER.PCK', 5, 2, (50, 42, 38, 15), '[1.0, 0.8, 1.2, 1.0, 0.8, 1.0, 1.0, 0.8, 1.0, 0.0]', '[92, 89, 90, 91]',
     'MARS_CRAWLER', dict(allowInv='false')),
    ('GRASPER_ARMOR0', 'MR_GRASPER.PCK', 9, 1, (8, 8, 8, 0), '[1.0, 0.7, 1.7, 1.1, 1.0, 1.0, 1.0, 1.2, 1.3, 0.0]', '[3]', 'GRASPER',
     dict(allowInv='false', deathFrames=13, constantAnimation='true', allowsMoving='false')),
    # bone: bullets chip it, blasts and blows break it
    ('CALCIUM_MAN_ARMOR0', 'MR_CALCIUM_MAN.PCK', 0, 1, (30, 26, 22, 12), '[1.0, 0.7, 0.5, 1.4, 0.8, 0.9, 0.8, 1.3, 1.3, 0.0]', '[3]', 'CALCIUM_MAN',
     dict(allowsKneeling='false')),
    ('GRAND_MASTER_ARMOR0', 'MR_GRAND_MASTER.PCK', 4, 1, (60, 55, 50, 45), '[1.0, 0.9, 0.6, 0.9, 0.9, 0.9, 0.7, 1.0, 1.0, 0.0]', '[3]', 'GRAND_MASTER',
     dict(spriteInv='MARS_GRAND_MASTER_INV', movementType=1)),
    # as UFO's ETHEREAL_ARMOR2
    ('ETHEREAL_LEGATE_ARMOR', 'MR_LEGATE.PCK', 4, 1, (45, 45, 45, 45), '[1.0, 1.0, 0.7, 1.0, 1.0, 1.0, 0.8, 1.0, 1.0, 0.0]', '[3]', 'LEGATE',
     dict(spriteInv='MARS_LEGATE_INV', movementType=1)),
]


def lines(indent, values):
    return ['%s%s: %s' % (' ' * indent, k, v) for k, v in values.items()]


def units():
    out = []
    for name, race, rank, stats, armor, extra in UNITS:
        out += ['  - type: ' + name, '    race: STR_' + race, '    rank: ' + rank, '    stats:']
        out += lines(6, dict(zip(STATS, stats))) + ['    armor: ' + armor] + lines(4, extra)
    return '\n'.join(out)


def armors():
    out = []
    for name, sheet, routine, size, (front, side, rear, under), damage, lofts, corpse, extra in ARMORS:
        out += ['  - type: ' + name, '    spriteSheet: ' + sheet, '    drawingRoutine: %d' % routine, '    size: %d' % size]
        out += ['    corpseBattle: ' + ('[STR_%s_CORPSE]' % corpse if size == 1 else '[%s]' % ', '.join('%s_CORPSE_%d' % (corpse, i) for i in (1, 2, 3, 4)))]
        out += ['    corpseGeo: STR_%s_CORPSE' % corpse]
        out += lines(4, dict(frontArmor=front, sideArmor=side, rearArmor=rear, underArmor=under, damageModifier=damage, loftempsSet=lofts)) + lines(4, extra)
    return '\n'.join(out)


# met only in Cydonia, where the game ends: nothing to interrogate or cut open. The keystone's records describe them.
CYDONIA_ONLY = ('CALCIUM_MAN', 'GRAND_MASTER', 'LEGATE')
# sprite numbers in this mod: 100 is the tablet, 110 the keystone
_free = [i for i in range(101, 140) if i != 110]
BIG = dict(zip((n for n in ALIENS if ALIENS[n][0]), _free))
FLOOR = dict(zip(((n, i) for n in ALIENS for i in range(ALIENS[n][1])), _free))


def pages(n):
    if n == 'LEGATE':       # an Ethereal Commander: UFO's own page tells about it
        return ()
    return (n,) if n in CYDONIA_ONLY else (n, n + '_AUTOPSY')


def sprites():
    """(BIGOBS lines, FLOOROB lines, picture entries) for extraSprites."""
    big = ['      %d: Resources/Aliens/%s_BIG.png' % (i, n) for n, i in BIG.items()]
    floor = ['      %d: Resources/Aliens/%s_FLOOR%s.png' % (k, n, i + 1 if ALIENS[n][1] > 1 else '') for (n, i), k in FLOOR.items()]
    pictures = []
    for n in ALIENS:
        for p in pages(n):
            pictures += ['  - type: MARS_%s_CPAL' % p, '    width: 320', '    height: 200', '    singleImage: true', '    files:',
                         '      0: Resources/Aliens/%s_CPAL.png' % p]
    for n, (width, height) in mars_downloaded.SIZES.items():
        pictures += ['  - type: MR_%s.PCK' % n, '    width: %d' % width, '    height: %d' % height, '    subX: 32', '    subY: 40', '    files:',
                     '      0: Resources/Aliens/%s_SHEET.png' % n]
    for n in mars_downloaded.HAS_INVENTORY:
        pictures += ['  - type: MARS_%s_INV' % n, '    width: 320', '    height: 200', '    singleImage: true', '    files:',
                     '      0: Resources/Aliens/%s_INV.png' % n]
    return big, floor, pictures


def sounds():
    return '\n'.join(['  - type: BATTLE.CAT', '    files:'] + ['      %d: SOUND/MARS_%s.wav' % (sound(n), n) for n in all_sounds()])


FIXED = dict(weight=3, bigSprite=60, floorSprite=31, handSprite=104, clipSize=-1, fixedWeapon='true', invWidth=2, invHeight=3, recover='false')
TOUCH = dict(strengthApplied='true', damageType=7, accuracyMelee=100, tuMelee=15, battleType=3)
RAY = dict(bulletSprite=8, hitSound=19, hitAnimation=46, damageType=5, accuracySnap=75, accuracyAimed=100, tuSnap=30, tuAimed=60, battleType=1)


def items():
    out = []

    def item(kind, **values):
        out.extend(['  - type: ' + kind] + lines(4, values))
    for n in ALIENS:
        if n in BIG:
            item('STR_%s_CORPSE' % n, size=0.4, costSell=20000, weight=30 if n in ('AQUATOID', 'BIODRONE', 'REGENT', 'SENTINEL') else 40, bigSprite=BIG[n],
                 floorSprite=FLOOR[n, 0], invWidth=2, invHeight=3, recoveryPoints=5, battleType=11, armor=26,
                 **(dict(power=100, blastRadius=5) if n == 'BIODRONE' else {}))   # how hard it explodes
        else:
            item('STR_%s_CORPSE' % n, size=1, costSell=20000, battleType=11)
            for i in range(4):
                item('%s_CORPSE_%d' % (n, i + 1), floorSprite=FLOOR[n, i], invWidth=0, invHeight=0, battleType=11,
                     **(dict(name='STR_%s_CORPSE' % n, recoveryPoints=3) if i == 0 else dict(recover='false')))
    item('MARS_TRISCENE_BITE', **dict(FIXED, **TOUCH), meleeSound=sound('TRISCENE_BITE'))
    item('MARS_TRISCENE_CANNON', **dict(FIXED, **RAY), power=100, fireSound=18)
    item('BIODRONE_WEAPON', **dict(FIXED, **RAY), power=85, fireSound=sound('BIODRONE_FIRE'))
    item('TENTACULAT_WEAPON', **dict(FIXED, **TOUCH), meleeSound=sound('TENTACULAT_TOUCH'), zombieUnit='STR_MARS_ZOMBIE')
    item('MARS_ZOMBIE_WEAPON', **dict(FIXED, **TOUCH), meleeSound=sound('TENTACULAT_TOUCH'))
    item('MARS_CRAWLER_WEAPON', **dict(FIXED, **TOUCH), meleeSound=sound('TRISCENE_BITE'))
    item('GRASPER_WEAPON', **dict(FIXED, **dict(TOUCH, tuMelee=30)), meleeSound=sound('TENTACULAT_TOUCH'))
    item('SENTINEL_WEAPON', **dict(FIXED, **RAY), power=75, fireSound=sound('BIODRONE_FIRE'))
    item('REGENT_WEAPON', **dict(FIXED, **RAY), power=90, fireSound=18)
    for name, race, *_ in UNITS:
        if race in ALIENS and race not in CYDONIA_ONLY:
            item(name, size=0.0, recover='true', liveAlien='true', costSell=40000 if name.endswith('_SOLDIER') else 60000)
    return '\n'.join(out)


def research():
    out = []

    def topic(name, cost, lookup, live):
        out.extend(['  - name: ' + name, '    cost: %d' % cost, '    points: 50', '    needItem: true', '    lookup: ' + lookup]
                   + (['    destroyItem: true'] if live else []))
    for n in ALIENS:
        if n in CYDONIA_ONLY:
            continue
        topic('STR_%s_CORPSE' % n, 180, 'STR_%s_AUTOPSY' % n, False)
        for name, race, *_ in UNITS:
            if race == n:
                topic(name, 190, 'STR_' + n, True)
        for shown in ('STR_%s_AUTOPSY' % n, 'STR_' + n):   # what the topics above show, once (stock's way)
            out.extend(['  - name: ' + shown, '    points: 50', '    needItem: true'])
    return '\n'.join(out)


def articles():
    return '\n'.join('''  - id: STR_%s
    type_id: 10
    section: STR_ALIEN_LIFE_FORMS
    requires:
      - STR_%s
    image_id: MARS_%s_CPAL
    text: STR_%s_UFOPEDIA''' % (p, 'MARTIAN_KEYSTONE' if n in CYDONIA_ONLY else p, p, p) for n in ALIENS for p in pages(n))


GUNS = ['[STR_PLASMA_PISTOL, STR_PLASMA_PISTOL_CLIP]', '[STR_PLASMA_RIFLE, STR_PLASMA_RIFLE_CLIP]',
        '[STR_HEAVY_PLASMA, STR_HEAVY_PLASMA_CLIP, STR_ALIEN_GRENADE]']


def garrison(*groups):
    """data: of a deployment; groups are (unit, node rank as for UFO's aliens, fewest, most, armed?[, objects to replace])."""
    out = ['    data:                      # fixed units, whatever race the site has']
    for unit, rank, low, high, armed, *objects in groups:
        out += ['      - customUnitType: ' + unit, '        alienRank: %d' % rank, '        lowQty: %d' % low, '        highQty: %d' % high,
                '        dQty: 0', '        percentageOutsideUfo: 0', '        onObjects: {%s: %s}' % objects[0] if objects else '        anyNode: true', '        itemSets:']
        out += ['          - ' + (g if armed else '[]') for g in GUNS]
    return '\n'.join(out)


# where TFTD's maps had plants (the ruins show rocks, rubble and obelisks there): {terrain: (set, objects)}
PLANTS = {
    'MARS_ALART': ('MR_WEEDS', list(range(10))),    # weeds and corals
    'MARS_MU': ('MR_MU', [16, 17]),                 # seaweed stalks
    'MARS_ATLAN': ('MR_ATLANTIS', [31, 33]),        # drifting weed
}
PYRAMID = garrison(('STR_TRISCENE_TERRORIST', 6, 1, 1, False),      # first, while there is room for its 2x2 tiles
                   ('STR_SCORPOID_GUARD', 1, 3, 4, True),
                   ('STR_TASOTH_HIGH_GUARD', 1, 2, 2, True), ('STR_TASOTH_SOLDIER', 5, 5, 8, True),
                   ('STR_GRASPER_TERRORIST', 6, 6, 9, False, PLANTS['MARS_ALART']))
VAULT = garrison(('STR_REGENT_ROBED', 0, 1, 1, True), ('STR_SENTINEL_TERRORIST', 6, 2, 2, False),
                 ('STR_BIODRONE_TERRORIST', 6, 1, 2, False), ('STR_TENTACULAT_TERRORIST', 6, 1, 2, False),
                 ('STR_AQUATOID_SEER', 1, 2, 2, True), ('STR_AQUATOID_SOLDIER', 5, 5, 8, True))


def also(data, extra):
    """A deployment's data with more groups at its end."""
    return data.rstrip('\n') + '\n' + extra.split('\n', 1)[1]


def ruin(data, terrain):
    """The aliens that occupy a ruin, a Mars Crawler (last: their own large terrorists get the few places with room first) and
    the Graspers that grow there."""
    return also(data, garrison(('STR_MARS_CRAWLER_TERRORIST', 6, 1, 1, False), ('STR_GRASPER_TERRORIST', 6, 3, 5, False, PLANTS[terrain])))


def fewer(data, rank, low, high):
    """The data with other numbers for one rank."""
    new, n = re.subn(r'(- alienRank: %d *\n +lowQty: )\d+( *\n +highQty: )\d+' % rank, r'\g<1>%d\g<2>%d' % (low, high), data)
    assert n == 1
    return new


def cydonia(data):
    """Cydonia's surface: Calcium Men in place of some of the soldiers."""
    return also(fewer(data, 5, 1, 2), garrison(('STR_CALCIUM_MAN_SOLDIER', 5, 3, 4, True)))


def final(data):
    """The last stage: the commanders in white, and the Grand Master in place of one of them. Its race, STR_MIXED, counts from the
    lowest: 0 Ethereal soldiers, 1 leaders, 2 commanders, then the terrorists."""
    data = fewer(data, 2, 2, 4).replace('- alienRank: 2\n', '- alienRank: 2\n        customUnitType: STR_ETHEREAL_LEGATE\n')
    assert data.count('STR_ETHEREAL_LEGATE') == 1
    return also(data, garrison(('STR_ETHEREAL_GRAND_MASTER', 0, 1, 1, True)))


STRINGS = {
    'STR_LIVE_SEER': 'Seer', 'STR_LIVE_HIGH_GUARD': 'High Guard', 'STR_LIVE_RULER': 'Ruler',
    'STR_AQUATOID': 'Aquatoid', 'STR_AQUATOID_SOLDIER': 'Aquatoid Soldier', 'STR_AQUATOID_SEER': 'Aquatoid Seer',
    'STR_TASOTH': 'Tasoth', 'STR_TASOTH_SOLDIER': 'Tasoth Soldier', 'STR_TASOTH_HIGH_GUARD': 'Tasoth High Guard',
    'STR_TRISCENE': 'Triscene', 'STR_TRISCENE_TERRORIST': 'Triscene',
    'STR_BIODRONE': 'Bio-Drone', 'STR_BIODRONE_TERRORIST': 'Bio-Drone',
    'STR_TENTACULAT': 'Tentaculat', 'STR_TENTACULAT_TERRORIST': 'Tentaculat',
    'STR_MARS_ZOMBIE': 'Zombie',
    'STR_REGENT': 'Ethereal Regent', 'STR_REGENT_ROBED': 'Ethereal Regent', 'STR_REGENT_RULER': 'Ethereal Regent',
    'STR_SCORPOID': 'Scorpoid', 'STR_SCORPOID_GUARD': 'Scorpoid Guard',
    'STR_SENTINEL': 'Sentinel', 'STR_SENTINEL_TERRORIST': 'Sentinel',
    'STR_MARS_CRAWLER': 'Mars Crawler', 'STR_MARS_CRAWLER_TERRORIST': 'Mars Crawler',
    'STR_GRASPER': 'Grasper', 'STR_GRASPER_TERRORIST': 'Grasper',
    'STR_CALCIUM_MAN': 'Calcium Man', 'STR_CALCIUM_MAN_SOLDIER': 'Calcium Man',
    'STR_GRAND_MASTER': 'Ethereal Grand Master', 'STR_ETHEREAL_GRAND_MASTER': 'Ethereal Grand Master',
    'STR_ETHEREAL_LEGATE': 'Ethereal Commander', 'STR_LEGATE_CORPSE': 'Ethereal Corpse',
}
for _n, _name in (('AQUATOID', 'Aquatoid'), ('TASOTH', 'Tasoth'), ('TRISCENE', 'Triscene'), ('BIODRONE', 'Bio-Drone'), ('TENTACULAT', 'Tentaculat'),
                   ('REGENT', 'Ethereal Regent'), ('SCORPOID', 'Scorpoid'), ('SENTINEL', 'Sentinel'), ('MARS_CRAWLER', 'Mars Crawler'),
                   ('GRASPER', 'Grasper'), ('CALCIUM_MAN', 'Calcium Man'), ('GRAND_MASTER', 'Ethereal Grand Master')):
    STRINGS['STR_%s_CORPSE' % _n] = _name + ' Corpse'
    if _n not in CYDONIA_ONLY:
        STRINGS['STR_%s_AUTOPSY' % _n] = _name + ' Autopsy'
STRINGS.update({
    'STR_AQUATOID_UFOPEDIA': "The faces on the ruins are theirs. The Aquatoids built the old colony, and these few never left it. They are kin to the Sectoids, but an older branch, with skin as dry and brown as the stone around them. They speak of a second colony, sent long ago to a world covered in seas. Their seers attack the mind.",
    'STR_AQUATOID_AUTOPSY_UFOPEDIA': "Under the skin this is a Sectoid with older parts. The hands are webbed and there are traces of gills: the body was made for a Mars that still had seas. The implants have been repaired so many times that little of the first work is left. By our best estimate this one was several thousand years old.",
    'STR_TASOTH_UFOPEDIA': "Reptiles bred in vats to guard the pyramid, and the model for every serpent carved on its walls. They are fast, strong and never retreat. The high guard have some power over minds. Fire and lasers do little to them, but plasma burns them badly.",
    'STR_TASOTH_AUTOPSY_UFOPEDIA': "There are no bones and no organs we can name. A small power unit in the chest drives the whole body, and the flesh around it is only a shell. The scales spread heat, which explains why fire and lasers hardly hurt it. Concentrated plasma overloads the power unit.",
    'STR_TRISCENE_UFOPEDIA': "The builders brought this beast from Earth, from the age of the dinosaurs, and hung plasma cannons on it. One is left. The armour on its back and flanks stops most shots; it is thinnest at the rear, and almost bare underneath.",
    'STR_TRISCENE_AUTOPSY_UFOPEDIA': "It is a dinosaur in every way we can test. A small computer in the harness does most of its thinking and fires the cannons. The plates are fixed to the hide, thick in front and thinner behind. The belly has no plates at all.",
    'STR_BIODRONE_UFOPEDIA': "A living brain in a glass dome, mounted on a flying machine. Bio-Drones kept watch over the vault long after their masters had stopped giving orders. The weapon is a beam as strong as a plasma rifle's, and the drone explodes when it is destroyed.",
    'STR_BIODRONE_AUTOPSY_UFOPEDIA': "The brain is badly scarred: it was cut until it obeyed. Most of the brains in these machines were alien. This one is human, and older than any city on Earth.",
    'STR_TENTACULAT_UFOPEDIA': "The horror of the crypt: a huge brain that floats on its own and trails long tentacles. Whoever it touches becomes a mindless zombie, and when the zombie dies another Tentaculat tears its way out. Shoot it before it comes close. Explosives work best.",
    'STR_TENTACULAT_AUTOPSY_UFOPEDIA': "The creature is almost all brain. It has no mouth; the stomach ends in a connector, so somebody had to feed it. The tentacles inject a fluid that rebuilds the victim from the inside within seconds. The tissue is soft and tears easily from pressure waves.",
    'STR_REGENT_UFOPEDIA': "An Ethereal in red and gold, left behind to rule the old colony when the others went to Cydonia. It rarely strays from the keystone, and it attacks the mind as readily as the body. Bringing it down is half the fight: the robe bursts and what it held steps out unhurt, faster than before and with a plasma beam of its own.",
    'STR_REGENT_AUTOPSY_UFOPEDIA': "Six limbs, a skull too heavy for its neck, and a ring of light that went out when it died. The robe did not protect this body; it held it in. We think all Ethereals looked like this once, and that the frail ones we know are what thousands of years in such robes have left of them.",
    'STR_SCORPOID_UFOPEDIA': "The elite guard of the pyramid: an armoured scorpion that stands upright and uses plasma weapons. Its shell turns bullets, blades and claws, but it cooks in a fire. The guards hold their posts and react quickly.",
    'STR_SCORPOID_AUTOPSY_UFOPEDIA': "The shell is chitin with fine threads of alien alloy grown into it. It carries heat straight to the soft body inside, which makes fire the best weapon against it. There is no trace of cloning: these creatures have bred in the desert around the pyramid for thousands of years.",
    'STR_SENTINEL_UFOPEDIA': "A guard machine as old as the vault, hovering on the last of its power. Its paint is gone and its shell has rusted to the colour of the stone. It waits, sees well and fires a plasma beam from its head. Fire does almost nothing to it; explosives work best.",
    'STR_SENTINEL_AUTOPSY_UFOPEDIA': "There is no living part in it. The orders are cut into a crystal plate, and we can read the first line: let no one take the stone. The arms are only for repairs, and it had been repairing itself for a very long time. Shock waves crack the plate at once.",
    'STR_MARS_CRAWLER_UFOPEDIA': "The only large animal left on Mars. The crawlers nest in the old ruins, and the aliens have learned to drive one ahead of them when they move in. It is fast, its shell stops small arms, and its mandibles go through most of our armour. The belly is soft, and it fears nothing, not even fire, though it burns well.",
    'STR_MARS_CRAWLER_AUTOPSY_UFOPEDIA': "The organs come in pairs and the nerves in rings, so there is no single spot to aim for. The mandibles are full of metal taken from the soil. Oils in the shell keep its water in, and they catch fire easily. It has never met anything from Earth, and its flesh is poison to us.",
    'STR_GRASPER_UFOPEDIA': "It looks like a plant and grows like one, wherever there was once water: around the pyramid and in the old ruins. It cannot move and it cannot shoot, but it feels every step nearby and strikes at whoever walks next to it, on any side. Keep a tile away, or burn it.",
    'STR_GRASPER_AUTOPSY_UFOPEDIA': "Half animal, half root. The foot goes metres down, to the last of the water. There are no eyes: fine hairs around the rim feel footsteps through the ground. The body is mostly dry fibre and burns like paper. There is no mind in it to frighten or to control.",
    'STR_CALCIUM_MAN_UFOPEDIA': "The keystone's records describe the first soldiers of Cydonia, grown from living bone before the aliens learned to make Mutons. They need no armour: bullets and lasers only chip them, and fire hardly marks them. But bone is brittle. Explosives and heavy blows break them.",
    'STR_GRAND_MASTER_UFOPEDIA': "The keystone's records name one Ethereal older than all the others, the voice through which the brain of Cydonia speaks. No mind we have met is stronger. It waits in the last halls and will turn our own soldiers against us. Send in those with the strongest will, and kill it early.",
})

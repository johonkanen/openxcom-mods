"""Rules for the old colony's guardians (Mars_Ruins), used by gen_mars_rules.py; the files come from mars_aliens.py.

Stats start from OXCE's xcom2 (TFTD) rules. Changed for UFO: smoke does not hurt them, sonic weapons are plasma, the
Triscene's armour (TFTD 120/110/110) is within reach of UFO's weapons, the Bio-Drone explodes like a Cyberdisc but
does not set the floor alight, and a Tentaculat's victim hatches another Tentaculat.
"""
from mars_aliens import ALIENS, SOUNDS, sound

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


# sprite numbers in this mod: 100 is the tablet
BIG = {n: 101 + i for i, n in enumerate(n for n in ALIENS if ALIENS[n][2] is not None)}
FLOOR = {}
for _n, _a in ALIENS.items():
    for _i in range(len(_a[3])):
        FLOOR[_n, _i] = 101 + len(FLOOR)


def sprites():
    """(BIGOBS lines, FLOOROB lines, picture entries) for extraSprites."""
    big = ['      %d: Resources/Aliens/%s_BIG.png' % (i, n) for n, i in BIG.items()]
    floor = ['      %d: Resources/Aliens/%s_FLOOR%s.png' % (k, n, i + 1 if len(ALIENS[n][3]) > 1 else '') for (n, i), k in FLOOR.items()]
    pictures = []
    for n in ALIENS:
        for p in (n, n + '_AUTOPSY'):
            pictures += ['  - type: MARS_%s_CPAL' % p, '    width: 320', '    height: 200', '    singleImage: true', '    files:',
                         '      0: Resources/Aliens/%s_CPAL.png' % p]
    return big, floor, pictures


def sounds():
    return '\n'.join(['  - type: BATTLE.CAT', '    files:'] + ['      %d: SOUND/MARS_%s.wav' % (sound(n), n) for n, _ in SOUNDS])


FIXED = dict(weight=3, bigSprite=60, floorSprite=31, handSprite=104, clipSize=-1, fixedWeapon='true', invWidth=2, invHeight=3, recover='false')
TOUCH = dict(strengthApplied='true', damageType=7, accuracyMelee=100, tuMelee=15, battleType=3)
RAY = dict(bulletSprite=8, hitSound=19, hitAnimation=46, damageType=5, accuracySnap=75, accuracyAimed=100, tuSnap=30, tuAimed=60, battleType=1)


def items():
    out = []

    def item(kind, **values):
        out.extend(['  - type: ' + kind] + lines(4, values))
    for n in ALIENS:
        if n in BIG:
            item('STR_%s_CORPSE' % n, size=0.4, costSell=20000, weight=30 if n in ('AQUATOID', 'BIODRONE') else 40, bigSprite=BIG[n],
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
    for name, race, *_ in UNITS:
        if race in ALIENS:
            item(name, size=0.0, recover='true', liveAlien='true', costSell=40000 if name.endswith('_SOLDIER') else 60000)
    return '\n'.join(out)


def research():
    out = []

    def topic(name, cost, lookup, live):
        out.extend(['  - name: ' + name, '    cost: %d' % cost, '    points: 50', '    needItem: true', '    lookup: ' + lookup]
                   + (['    destroyItem: true'] if live else []))
    for n in ALIENS:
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
    text: STR_%s_UFOPEDIA''' % (p, p, p, p) for n in ALIENS for p in (n, n + '_AUTOPSY'))


GUNS = ['[STR_PLASMA_PISTOL, STR_PLASMA_PISTOL_CLIP]', '[STR_PLASMA_RIFLE, STR_PLASMA_RIFLE_CLIP]',
        '[STR_HEAVY_PLASMA, STR_HEAVY_PLASMA_CLIP, STR_ALIEN_GRENADE]']


def garrison(*groups):
    """data: of a deployment; groups are (unit, node rank as for UFO's aliens, fewest, most, armed?)."""
    out = ['    data:                      # fixed units, whatever race the site has']
    for unit, rank, low, high, armed in groups:
        out += ['      - customUnitType: ' + unit, '        alienRank: %d' % rank, '        lowQty: %d' % low, '        highQty: %d' % high,
                '        dQty: 0', '        percentageOutsideUfo: 0', '        itemSets:']
        out += ['          - ' + (g if armed else '[]') for g in GUNS]
    return '\n'.join(out)


PYRAMID = garrison(('STR_TRISCENE_TERRORIST', 6, 1, 1, False),      # first, while there is room for its 2x2 tiles
                   ('STR_TASOTH_HIGH_GUARD', 1, 2, 3, True), ('STR_TASOTH_SOLDIER', 5, 8, 11, True))
VAULT = garrison(('STR_BIODRONE_TERRORIST', 6, 2, 3, False), ('STR_TENTACULAT_TERRORIST', 6, 1, 2, False),
                 ('STR_AQUATOID_SEER', 1, 2, 2, True), ('STR_AQUATOID_SOLDIER', 5, 7, 10, True))

STRINGS = {
    'STR_LIVE_SEER': 'Seer', 'STR_LIVE_HIGH_GUARD': 'High Guard',
    'STR_AQUATOID': 'Aquatoid', 'STR_AQUATOID_SOLDIER': 'Aquatoid Soldier', 'STR_AQUATOID_SEER': 'Aquatoid Seer',
    'STR_TASOTH': 'Tasoth', 'STR_TASOTH_SOLDIER': 'Tasoth Soldier', 'STR_TASOTH_HIGH_GUARD': 'Tasoth High Guard',
    'STR_TRISCENE': 'Triscene', 'STR_TRISCENE_TERRORIST': 'Triscene',
    'STR_BIODRONE': 'Bio-Drone', 'STR_BIODRONE_TERRORIST': 'Bio-Drone',
    'STR_TENTACULAT': 'Tentaculat', 'STR_TENTACULAT_TERRORIST': 'Tentaculat',
    'STR_MARS_ZOMBIE': 'Zombie',
}
for _n, _name in (('AQUATOID', 'Aquatoid'), ('TASOTH', 'Tasoth'), ('TRISCENE', 'Triscene'), ('BIODRONE', 'Bio-Drone'), ('TENTACULAT', 'Tentaculat')):
    STRINGS['STR_%s_CORPSE' % _n] = _name + ' Corpse'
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
})

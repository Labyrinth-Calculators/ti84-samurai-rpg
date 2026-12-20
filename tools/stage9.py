"""Stage 9: Umbral Keep. 4 x 4 screens. Boss: the Oni Shogun.

The last castle mixes every trial so far: mud, ice, wind over drops,
dark halls lit by lamps and rising lava. Two keys open two gates on the
way to the throne room.
"""
from stages import *

SPEC = dict(
    num=9,
    name='STAGE 9: UMBRAL KEEP',
    intro=('STAGE 9: UMBRAL KEEP\n\n'
           'THE ONI SHOGUN WAITS\n'
           'ON HIS THRONE. TWO\n'
           'GATES BAR THE WAY. FIND\n'
           'A KEY FOR EACH. EVERY\n'
           'TRIAL RETURNS HERE.'),
    boss_text=('THE GATE SLAMS SHUT!\n\nTHE ONI SHOGUN RISES\n'
               'AND DRAWS A BLADE OF\nBLACK FIRE...'),
    clear=('THE ONI SHOGUN FALLS.\n\n'
           'THE NINTH BELL RINGS.\n'
           'ALL 9 BELLS RING AS\n'
           'ONE ACROSS THE LAND.\n\n'
           'GAME SAVED.'),
    w=4, h=4,
    pulse=127,
    dark=[3, 10],
    wind={14: 'up', 7: 'down'},
    tiles=[
        ('.', 'stone', 0),
        ('#', 'castlewall', SOLID),
        ('P', 'pillar', SOLID),
        ('m', 'mud', SLOW),
        ('i', 'ice', ICE),
        ('*', 'pit', HURT),
        ('D', 'door', SOLID | DOOR),
        ('L', 'shrine', SHRINE),
        ('l', 'lamp', SOLID | SWITCH),
        ('~', 'lava', HURT),
        ('t', 'carpet', 0),
        ('c', 'crust', 0),              # 11: crust now, lava on the next beat
        ('v', 'lava', HURT),            # 12: lava now, crust on the next beat
    ],
    shut='#',
    map='''
############ ############ ############ ############
############ #tttttttttt# #..........# #K.#....#..#
############ #t.P....P.t# #.P..hh..P.# ##.#.##.#..#
############ #t...B....t# #....$...... .....#.....#
############ #t........t# #.P......P.# #.####..##.#
############ #t.P....P.t# #..........# #l.......3.#
############ #####..##### ############ #####..#####

############ #####DD##### ############ #####..#####
#..........# #...#..#...# #~~~~~~~~~~# #..P....P..#
#.~~~~~~~~.# #.L........# #~.~~~~~~.~# #..........#
#.~$........ ............ ..ccc..vvv.. .....2.....#
#.~~~~~~~~.# #.P......P.# #~.~~~~~~.~# #.*.*..*.*.#
#..........# #..........# #~~~~3~~~~~# #**********#
############ #####..##### ############ ############

############ #####DD##### ############ ############
#..........# #...P..P...# #...#....#l# #K.vv.~~~~~#
#.P..L...P.# #.1........# #.#.#.##.#.# #~~~~.~~~~~#
#........... ............ ..#...#..... ......2....#
#.P......P.# #.P......P.# #.####.###.# #~~~~..~~~~#
#....h.....# #..........# #....1.....# #~~~~..~~~~#
############ ############ ############ #####..#####

############ ############ ############ #####..#####
#..........# #mmmmmmmmmm# #**********# #iiiii.iiii#
#.P......P.# #mm.mmm.1mm# #*.*.**.*.*# #iPiiiiiiPi#
#..@........ .mmmm.mmmmm. ............ ii.iiiiiiiP#
#.P......P.# #mm1mm.mmmm# #..........# #iiiiPiiiii#
#..........# #mmmmmmmmmm# #....3.....# #Piiiiii.ii#
############ ############ ############ ############
''',
    enemies=[
        dict(beh=WALK, hp=3, spd=1, flags=ARMOR, art=('shadow0', 'shadow1')),
        dict(beh=CHARGE, hp=3, spd=1, art=('onisoldier0', 'onisoldier1')),
        dict(beh=FLOAT, hp=1, spd=1, flags=FLY, art=('wisp0', 'wisp1')),
    ],
    boss=dict(hp=36, ph2=24, ph3=12, flags=0, spd=1, summon=1, art=('shogun0', 'shogun1'),
              scripts=[[(STALK, 40), (BCHARGE, 0), (STALK, 30), (BSHOOT, 1)],
                       [(SUMMON, 1), (BCHARGE, 0), (LEAP, 0), (STALK, 25), (BSHOOT, 3)],
                       [(RING, 0), (STALK, 25), (LEAP, 0), (RING, 0), (STALK, 20), (BSHOOT, 3), (BCHARGE, 0)]]),
)

ROUTE = [
    ('go', (11, 1, 1)),         # first key, past the lava
    ('switch', (10, 10, 1)),    # light the dark hall
    ('go', (9, 5, 2)),          # first gate
    ('go', (5, 2, 2)),          # stone lantern by the throne gate
    ('go', (7, 5, 1)),          # across the lava and the windy ledge
    ('go', (3, 1, 1)),          # second key, in the dark
    ('go', (5, 5, 3)),
    ('go', (1, 5, 5)),          # through the throne gate
    ('boss',),
]

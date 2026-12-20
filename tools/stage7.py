"""Stage 7: Storm Spire. 3 x 4 screens, climbed from the bottom.
Boss: Kazekiri, the tengu lord.

New: wind. Gusts blow across some screens on a beat (streaks show them)
and push Jenkin toward the open drops. A fall costs a heart and puts him
back where he came in.
"""
from stages import *

SPEC = dict(
    num=7,
    name='STAGE 7: STORM SPIRE',
    intro=('STAGE 7: STORM SPIRE\n\n'
           'CLIMB THE TOWER. GUSTS\n'
           'OF WIND PUSH YOU TOWARD\n'
           'THE DROPS. WAIT THEM\n'
           'OUT, THEN MOVE. THE KEY\n'
           'IS ON THE TOP FLOOR.'),
    boss_text=('THE GATE SLAMS SHUT!\n\nKAZEKIRI, THE TENGU\n'
               'LORD, DIVES FROM THE\nSTORM CLOUDS...'),
    clear=('KAZEKIRI IS BLOWN AWAY.\n\n'
           'THE SEVENTH BELL RINGS.\n'
           '7 OF 9 BELLS.\n\n'
           'GAME SAVED.'),
    w=3, h=4,
    wind={9: 'up', 8: 'down', 6: 'left', 3: 'right', 0: 'left', 5: 'up', 2: 'right', 1: 'left'},
    tiles=[
        ('.', 'stone', 0),
        ('#', 'rail', SOLID),
        ('*', 'pit', HURT),
        ('R', 'roof', SOLID),
        ('P', 'pillar', SOLID),
        ('D', 'door', SOLID | DOOR),
        ('L', 'shrine', SHRINE),
        ('W', 'wall', SOLID),
    ],
    shut='#',
    map='''
############ ############ ############
#K....**...# #..........# #$*........#
#.....**...# #.P......P.# #.*..2.....#
#.**..**.1.# #....B.....# #.*........#
#.**.......# #..........# #.***..***.#
#.....**...# #.P......P.# #..........#
#####..##### #####..##### #####..#####

#####..##### #####DD##### #####..#####
#..........# #...#..#...# #.***..***.#
#.*.*..*.*.# #.L........# #..........#
#.*.*..*.*.. ............ .....3.....#
#.*.*..*.*.# #.P......P.# #.***..***.#
#..........# #..........# #..........#
#####..##### ############ ############

#####..##### ############ ############
#**.....**.# #..........# #..........#
#**..**..*.# #.P..L...P.# #.***..***.#
#.....**.... ............ .....1.....#
#**......*.# #.P......P.# #.***..***.#
#**.2....*.# #..........# #..........#
############ ############ #####..#####

############ ############ #####..#####
#....**....# #..........# #...*..*...#
#.$..**..2.# #.P......P.# #...*..*...#
#....**..... .....@...... .....2.....#
#....**....# #.P......P.# #.P......P.#
#..........# #..........# #..........#
############ ############ ############
''',
    enemies=[
        dict(beh=DIVE, hp=2, spd=0, flags=FLY, art=('tengu0', 'tengu1')),
        dict(beh=FLOAT, hp=1, spd=0, flags=FLY, art=('wisp0', 'wisp1')),
        dict(beh=WALK, hp=2, spd=1, art=('ashigaru0', 'ashigaru1')),
    ],
    boss=dict(hp=18, ph2=9, flags=B_FLY, spd=0, summon=1, art=('kazekiri0', 'kazekiri1'),
              scripts=[[(LEAP, 0), (WAIT, 20), (BSHOOT, 2), (LEAP, 0), (LEAP, 0)],
                       [(LEAP, 0), (SUMMON, 1), (BSHOOT, 3), (LEAP, 0), (RING, 0)]]),
)

ROUTE = [
    ('go', (7, 5, 2)),          # stone lantern, floor 2
    ('go', (0, 1, 1)),          # the key, top floor
    ('go', (4, 2, 2)),          # stone lantern, floor 3
    ('go', (2, 1, 1)),          # gem stash on the ledge
    ('go', (1, 5, 5)),          # through the gate to the roof
    ('boss',),
]

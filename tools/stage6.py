"""Stage 6: Whispering Library. 4 x 3 screens. Boss: Bunko-oni, the ink oni.

New: dark rooms. Only a small window around Jenkin can be seen until the
room's paper lamp is struck, which lights the room for good.
"""
from stages import *

SPEC = dict(
    num=6,
    name='STAGE 6: THE LIBRARY',
    intro=('STAGE 6: WHISPERING\nLIBRARY\n\n'
           'MOST ROOMS ARE DARK.\n'
           'STRIKE A PAPER LAMP TO\n'
           'LIGHT ITS ROOM. THE\n'
           'KEY IS IN THE STACKS.'),
    boss_text=('THE GATE SLAMS SHUT!\n\nBUNKO-ONI, THE INK ONI,\n'
               'DRIPS FROM THE SHELVES\nAND HURLS CHARMS...'),
    clear=('BUNKO-ONI DRAINS AWAY.\n\n'
           'THE SIXTH BELL RINGS.\n'
           '6 OF 9 BELLS.\n\n'
           'GAME SAVED.'),
    w=4, h=3,
    dark=[0, 3, 4, 5, 7, 10, 11],
    tiles=[
        ('.', 'planks', 0),
        ('#', 'paperwall', SOLID),
        ('S', 'shelf', SOLID),
        ('x', 'shelf', SOLID | CUT),    # a loose bookcase: cut it away
        ('t', 'tatami', 0),
        ('d', 'desk', SOLID),
        ('D', 'door', SOLID | DOOR),
        ('l', 'lamp', SOLID | SWITCH),
        ('L', 'shrine', SHRINE),
        ('W', 'wall', SOLID),
    ],
    shut='#',
    map='''
############ ############ ############ ############
#K..S.S..S.# #tttttttttt# #..........# #tttttttttt#
#SS.S.S.SS.# #t.d....d.t# #.S......S.# #t..V.....t#
#...S...S... .t...L....t# #....B.....# #txxxxxxxxt#
#.S.S.SSS..# #t.d....d.t# #..........# #t........t#
#.S...1...l# #tttttttttt# #.S......S.# #t...l....t#
#####..##### #####..##### #####..##### #####..#####

#####..##### #####..##### #####DD##### #####..#####
#.SS.....SS# #.S.S..S.S.# #...S..S...# #.S..S...S.#
#....1.....# #..........# #.d......d.# #.S.1S.S.S.#
#.SS.....SS. .....2...... ............ .......S...#
#....SS....# #.S.S..S.S.# #.d......d.# #.SSSS.S.S.#
#l.........# #..l.......# #..........# #......S..l#
#####..##### #####..##### #####..##### #####..#####

#####..##### #####..##### #####..##### #####..#####
#tttt..tttt# #..d....d..# #.S.S..S.S.# #.S......S.#
#t.S....S.t# #..........# #.S.S..S.Sl# #.S.SSSS.S.#
#t..@....... ......L..... ............ .....3.....#
#t.S....S.t# #..d....d..# #.S.S..S.S.# #.S.SSSS.S.#
#tttttttttt# #..........# #.S.S2.S.S.# #.S..l...S.#
############ ############ ############ ############
''',
    enemies=[
        dict(beh=FLOAT, hp=2, spd=0, flags=FLY, art=('scroll0', 'scroll1')),
        dict(beh=TELE, hp=2, spd=0, art=('kitsune0', 'kitsune1')),
        dict(beh=FLOAT, hp=1, spd=1, flags=FLY, art=('hitodama0', 'hitodama1')),
    ],
    boss=dict(hp=18, ph2=9, flags=0, spd=1, summon=1, art=('bunko0', 'bunko1'),
              scripts=[[(HIDE, 30), (BSHOOT, 3), (STALK, 30), (HIDE, 30), (SUMMON, 2)],
                       [(HIDE, 20), (RING, 0), (BSHOOT, 2), (HIDE, 20), (SUMMON, 2), (RING, 0)]]),
)

ROUTE = [
    ('go', (4, 2, 5)),
    ('switch', (4, 1, 5)),      # light the first dark room
    ('go', (0, 1, 1)),          # the key, deep in the stacks (in the dark)
    ('go', (1, 5, 3)),          # stone lantern in the reading room
    ('go', (7, 9, 5)),
    ('switch', (7, 10, 5)),
    ('go', (3, 5, 4)),
    ('switch', (3, 5, 5)),      # light the sealed reading room
    ('go', (3, 4, 2)),          # cut the bookcases: heart vessel
    ('go', (2, 5, 5)),          # back to the gate
    ('boss',),
]

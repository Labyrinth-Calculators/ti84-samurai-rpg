"""Stage 4: Frost Hollow. 4 x 3 screens. Boss: Kyubi, the nine-tailed frost fox.

New: ice. Step onto it and Jenkin slides until something stops him.
Snowdrifts can be cut away like bushes.
"""
from stages import *

SPEC = dict(
    num=4,
    name='STAGE 4: FROST HOLLOW',
    intro=('STAGE 4: FROST HOLLOW\n\n'
           'ON ICE YOU SLIDE UNTIL\n'
           'SOMETHING STOPS YOU.\n'
           'PLAN EVERY STEP. THE\n'
           'KEY LIES PAST THE ICE\n'
           'FIELDS TO THE EAST.'),
    boss_text=('THE GATE SLAMS SHUT!\n\nKYUBI, THE NINE-TAILED\n'
               'FOX, SMILES AND SPLITS\nINTO SHADOWS...'),
    clear=('KYUBI MELTS INTO MIST.\n\n'
           'THE FOURTH BELL RINGS.\n'
           '4 OF 9 BELLS.\n\n'
           'GAME SAVED.'),
    w=4, h=3,
    tiles=[
        ('.', 'snow', 0),
        ('P', 'pine', SOLID),
        ('R', 'icerock', SOLID),
        ('_', 'ice', ICE),
        ('d', 'drift', SOLID | CUT),
        ('#', 'icewall', SOLID),
        ('D', 'door', SOLID | DOOR),
        ('~', 'water', SOLID),
        (':', 'path', 0),
        ('L', 'shrine', SHRINE),
    ],
    shut='#',
    map='''
############ PPPPPPPPPPPP PPPPPPPPPPPP PPPPPPPPPPPP
#..........# P..P....P..P P_____R___$P P~~~~~~~~~~P
#.__....__.# P....1.....P P_R________P P~__h___h_~P
#.__.B..__.# P.P......P.. .______R___P P~___R____~P
#..........# P....P.1...P P______R___P P~........~P
#.R......R.# P..........P P_R__..R___P P~~~~..~~~~P
#####..##### PPPPP..PPPPP PPPPP..PPPPP PPPPP..PPPPP

#####DD##### PPPPP..PPPPP PPPPP..PPPPP PPPPP..PPPPP
P...#..#...P P....__....P P..........P P...__.....P
P.L........P P.2.____.2.P P.P..2...P.P P.R.__..R..P
P........... .....__..... ............ ....__.1...P
P.P..__..P.P P..R.__.R..P P.P......P.P P...__.....P
P..........P P....__....P P...d..d...P P..........P
PPPPP..PPPPP PPPPP__PPPPP PPPPP..PPPPP PPPPPPPPPPPP

PPPPP..PPPPP PPPPP..PPPPP PPPPP..PPPPP PPPPPPPPPPPP
P....P.....P P..........P P____.._R_.. ..R...P...KP
P.R.....1..P P.P..__..P.P P__R_______P P....2.....P
P..@........ .....L...... .______R___P P..P....P..P
P.....R....P P.P..__..P.P P_____R____P P.d......d.P
P.P......P.P P..........P P_R________P P....P.....P
PPPPPPPPPPPP PPPPPPPPPPPP PPPPPPPPPPPP PPPPPPPPPPPP
''',
    enemies=[
        dict(beh=TELE, hp=2, spd=0, art=('kitsune0', 'kitsune1')),
        dict(beh=CHARGE, hp=2, spd=1, art=('wolf0', 'wolf1')),
        dict(beh=FLOAT, hp=1, spd=1, flags=FLY, art=('hitodama0', 'hitodama1')),
    ],
    boss=dict(hp=16, ph2=8, flags=0, spd=1, summon=1, art=('kyubi0', 'kyubi1'),
              scripts=[[(STALK, 30), (BSHOOT, 2), (HIDE, 30), (SUMMON, 2), (RING, 0)],
                       [(HIDE, 20), (RING, 0), (BSHOOT, 2), (SUMMON, 1), (LEAP, 0)]]),
)

ROUTE = [
    ('go', (9, 5, 3)),          # stone lantern
    ('go', (11, 10, 1)),        # across the ice field to the key
    ('go', (4, 2, 2)),          # stone lantern by the gate
    ('go', (0, 5, 5)),          # through the gate
    ('boss',),
]

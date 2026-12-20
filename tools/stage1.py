"""Stage 1: Mossy Glade. 3 x 3 screens. Boss: Thornback, the beetle oni."""
from stages import *

SPEC = dict(
    num=1,
    name='STAGE 1: MOSSY GLADE',
    intro=('STAGE 1: MOSSY GLADE\n\n'
           'FIND THE GATE KEY,\n'
           'OPEN THE STONE GATE\n'
           'AND BEAT THORNBACK,\n'
           'THE BEETLE ONI.'),
    boss_text='THE GATE SLAMS SHUT!\n\nTHORNBACK, THE BEETLE\nONI, AWAKENS...',
    clear=('THORNBACK IS BEATEN.\n\n'
           'THE FIRST BELL RINGS\n'
           'AGAIN. 1 OF 9 BELLS.\n\n'
           'GAME SAVED.'),
    w=3, h=3,
    tiles=[
        ('.', 'grass', 0),
        ('T', 'tree', SOLID),
        ('R', 'rock', SOLID),
        ('~', 'water', SOLID),
        ('b', 'bush', SOLID | CUT),
        ('D', 'door', SOLID | DOOR),
        ('#', 'wall', SOLID),
        ('*', 'flowers', 0),
        (':', 'path', 0),
        ('=', 'bridge', 0),
        (',', 'tallgrass', 0),
        ('S', 'stairs', 0),
        ('L', 'shrine', SHRINE),
    ],
    shut='#',
    map='''
TTTTTTTTTTTT ############ TTTTTTTTTTTT
T..~~~~~~..T #..........# T....RR..2.T
T..~.V..~..T #..R.B..R..# T.bbbbbbbb.T
T..~....~..T #..........# T.b..K...b.T
T..~~==~~..T #..R....R..# T.bbbbbbbb.T
T........2.T #..........# T.2........T
TTTTT..TTTTT #####..##### TTTTT..TTTTT

TTTTT..TTTTT TTTT#DD#TTTT TTTTT..TTTTT
T,1,,..,,,,T T...#..#.1.T T,1,,..,,,,T
T,b,,..,,b,T T.b......b.T T,,R....R,,T
T,,,,..1.... ......~~.... .....bb....T
T,b,,..,,b,T T.b...~~..bT T,,R..2.R,,T
T,,,,..,,1,T T.1..L.....T T,,,,..,,1,T
TTTTT..TTTTT TTTTT..TTTTT TTTTT..TTTTT

TTTTT..TTTTT TTTTT..TTTTT TTTTT..TTTTT
T~~~~..~~~~T T..........T T1.........T
T~.2......~T T.*..::..*.T T.RR....RR.T
T~.R....R... .....@...... ......1....T
T~......2.~T T....::..1.T T.RR....RR.T
T~~~~~~~~~~T T.*..::..*.T T....**...1T
TTTTTTTTTTTT TTTTTTTTTTTT TTTTTTTTTTTT
''',
    enemies=[
        dict(beh=HOP, hp=2, spd=0, art=('kappa0', 'kappa1')),
        dict(beh=FLOAT, hp=1, spd=1, flags=FLY, art=('hitodama0', 'hitodama1')),
    ],
    boss=dict(hp=8, ph2=4, flags=0, spd=1, art=('thornback0', 'thornback1'),
              scripts=[[(STALK, 50), (BCHARGE, 0), (STALK, 40), (BCHARGE, 0)],
                       [(STALK, 30), (BCHARGE, 0), (BCHARGE, 0)]]),
)

# autoplayer route (tools/autoplay.py): rooms are numbered row by row
ROUTE = [
    ('go', (4, 5, 5)),          # the stone lantern
    ('go', (2, 5, 3)),          # the key, inside the ring of bushes
    ('go', (0, 5, 2)),          # the heart vessel on the pond island
    ('go', (1, 5, 5)),          # through the gate into the arena
    ('boss',),
]

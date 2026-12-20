"""Stage 3: Ashen Hills. 4 x 3 screens. Boss: Hinoushi, the fire ox.

New: boulders roll down their lanes and crush whatever is in the way.
Striking a gong holds every boulder still and breaks open (or seals)
cracked rock.
"""
from stages import *

SPEC = dict(
    num=3,
    name='STAGE 3: ASHEN HILLS',
    intro=('STAGE 3: ASHEN HILLS\n\n'
           'BOULDERS ROLL DOWN THE\n'
           'LANES. TIME YOUR RUNS,\n'
           'OR STRIKE A GONG TO\n'
           'HOLD THEM STILL. THE\n'
           'KEY WAITS UP THE HILL.'),
    boss_text=('THE GATE SLAMS SHUT!\n\nHINOUSHI, THE FIRE OX,\n'
               'PAWS THE GROUND.\n\nMAKE IT RAM A ROCK!'),
    clear=('HINOUSHI COLLAPSES.\n\n'
           'THE THIRD BELL RINGS.\n'
           '3 OF 9 BELLS.\n\n'
           'GAME SAVED.'),
    w=4, h=3,
    tiles=[
        ('.', 'ash', 0),
        ('C', 'cliff', SOLID),
        ('X', 'burnt', SOLID),
        ('R', 'rock', SOLID),
        ('|', 'lane', 0),
        ('b', 'bush', SOLID | CUT),
        ('D', 'door', SOLID | DOOR),
        ('#', 'wall', SOLID),
        (':', 'path', 0),
        ('L', 'shrine', SHRINE),
        ('~', 'water', SOLID),
        ('v', 'vent', 0),
        ('G', 'gong', SOLID | SWITCH),
        ('k', 'crack', SOLID),          # 13: cracked rock (opens on a gong)
        ('o', 'path', 0),               # 14: open ground (seals on a gong)
    ],
    under={'O': '|'},
    shut='#',
    map='''
CCCCCCCCCCCC CCCCCCCCCCCC CCCCCCCCCCCC ############
CK.O...O.O$C C.X......X.C C..X....X..C #..........#
C..|...|.|.C C....2.....C C..........C #.R......R.#
C..|...|.|.C C.b..R..b... .....L.....C #....B.....#
C..|...|.|.C C....R.....C C.R......R.C #..........#
C..|...|.|.C C.X.....2..C C..........C #.R......R.#
CCCCC..CCCCC CCCCC..CCCCC CCCCC..CCCCC #####..#####

CCCCC..CCCCC CCCCC..CCCCC CCCCC..CCCCC #####DD#####
C....X.....C C..O....O..C C....1...O.C C...#..#...C
C.1......b.C C..|.1..|..C C.X......|.C C.1......2.C
C....R.....: :..|....|..C C........|.. ...........C
C.b......1.C C..|.b..|..C C.X.b....|.C C.X......X.C
C....X.....C C..|....|..C C........|.C C..v....v..C
CCCCC..CCCCC CCCCCCCCCCCC CCCCC..CCCCC CCCCCCCCCCCC

CCCCC..CCCCC CCCCCCCCCCCC CCCCC..CCCCC CCCCCCCCCCCC
C....X.....C C...X...X..C C...O..O...C C.X....CCCCC
C.X.....1..C C.1........C C.R.|..|.R.C C......k.V.C
C..@.......: :....L.....: :...|..|.... :......k...C
C.....b..X.C C..R....R..C C...|..|...C C..G...k...C
C.X..R.....C C.b......b.C C.X.|..|.X.C C.X....CCCCC
CCCCCCCCCCCC CCCCCCCCCCCC CCCCCCCCCCCC CCCCCCCCCCCC
''',
    enemies=[
        dict(beh=WALK, hp=2, spd=1, art=('ashigaru0', 'ashigaru1')),
        dict(beh=FLOAT, hp=1, spd=1, flags=FLY, art=('hitodama0', 'hitodama1')),
    ],
    boss=dict(hp=12, ph2=6, flags=B_STUN | B_TRAIL, spd=1, summon=1, art=('hinoushi0', 'hinoushi1'),
              scripts=[[(STALK, 40), (BCHARGE, 0)],
                       [(STALK, 20), (BCHARGE, 0), (BCHARGE, 0)]]),
)

ROUTE = [
    ('go', (9, 5, 3)),          # stone lantern
    ('go', (0, 1, 1)),          # the key at the top of the hill (boulders rolling)
    ('go', (2, 5, 3)),          # stone lantern at the summit
    ('go', (11, 2, 3)),
    ('switch', (11, 3, 4)),     # gong: boulders stop, the cracked rock opens
    ('go', (11, 9, 2)),         # heart vessel
    ('go', (3, 5, 5)),          # through the gate
    ('boss',),
]

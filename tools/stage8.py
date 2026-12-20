"""Stage 8: Ember Caverns. 4 x 4 screens. Boss: Yomi-hebi, the lava serpent.

New: rising lava. Low floors flood with lava and drain again on a slow
beat (they flicker just before they change). Cross in one go, wait on the
rock between.
"""
from stages import *

SPEC = dict(
    num=8,
    name='STAGE 8: EMBER CAVERNS',
    intro=('STAGE 8: EMBER CAVERNS\n\n'
           'THE LAVA RISES AND\n'
           'FALLS. WHEN THE FLOOR\n'
           'FLICKERS, IT IS ABOUT\n'
           'TO CHANGE. THE KEY IS\n'
           'PAST THE EASTERN FLOWS.'),
    boss_text=('THE GATE SLAMS SHUT!\n\nYOMI-HEBI, THE LAVA\n'
               'SERPENT, SURFACES IN\nA SPRAY OF EMBERS...'),
    clear=('YOMI-HEBI SINKS INTO\nTHE FIRE.\n\n'
           'THE EIGHTH BELL RINGS.\n'
           '8 OF 9 BELLS.\n\n'
           'GAME SAVED.'),
    w=4, h=4,
    pulse=127,
    tiles=[
        ('.', 'ember', 0),
        ('#', 'cavewall', SOLID),
        ('R', 'magmarock', SOLID),
        ('~', 'lava', HURT),
        (':', 'path', 0),
        ('D', 'door', SOLID | DOOR),
        ('L', 'shrine', SHRINE),
        ('W', 'wall', SOLID),
        ('P', 'pillar', SOLID),
        ('x', 'magmarock', SOLID | CUT),
        ('n', 'ember', 0),
        ('c', 'crust', 0),              # 11: crust now, lava on the next beat
        ('v', 'lava', HURT),            # 12: lava now, crust on the next beat
    ],
    shut='#',
    map='''
############ ############ ############ ############
#~~~~~~~~~~# #..........# #..........# ############
#~..h..h..~# #.~~....~~.# #.R..h...R.# ############
#~........~# #....B.....# #..........# ############
#~~~~..~~~~# #..........# #.R...2..R.# ############
#..........# #.~~....~~.# #..........# ############
#####..##### #####..##### #####..##### ############

#####..##### #####DD##### #####..##### ############
#.R......R.# #...#..#...# #~~~~..~~~~# #~~~~~~~~~$#
#....1.....# #.L........# #~~~~..~~~~# #~vvv~~~~..#
#........... ............ ..cc....vv.. .....~~~~..#
#.R......R.# #.R......R.# #~~~~..~~~~# #~~~.~~~~..#
#..........# #..........# #..........# #~~~.vvvv..#
############ #####..##### #####..##### ############

############ #####..##### #####..##### ############
#....R.....# #.~~....~~.# #..........# #Kvvv..~~~~#
#.R..2...R.# #.~~.1..~~.# #.R......R.# #~~~~.c~~~~#
#........... ............ .....L...... ..cc...~~~~#
#.R......R.# #.~~....~~.# #.R......R.# #~~~~..~~~~#
#..........# #.~~..3.~~.# #..........# #~~~~..~~~~#
#####..##### ############ ############ #####..#####

#####..##### ############ ############ #####..#####
#....R.....# #..........# #~~~~~~~~~~# #~~~~vv~~~~#
#.R.....1..# #.R..~~..R.# #~~~~~~~~~~# #~~~~..~~~~#
#..@........ .....L...... ..ccc..vvv.. .....cc~~~~#
#....R.....# #.R..~~..R.# #~~~~~~~~~~# #~~~~~~~~~~#
#.R......R.# #..........# #~~~~~~~~~~# #~~~~~~~~~~#
############ ############ ############ ############
''',
    enemies=[
        dict(beh=CHARGE, hp=3, spd=1, art=('onisoldier0', 'onisoldier1')),
        dict(beh=FLOAT, hp=1, spd=1, flags=FLY, art=('hitodama0', 'hitodama1')),
        dict(beh=WALK, hp=3, spd=1, flags=ARMOR, art=('puppet0', 'puppet1')),
    ],
    boss=dict(hp=20, ph2=10, flags=B_TRAIL, spd=1, summon=2, art=('yomihebi0', 'yomihebi1'),
              scripts=[[(HIDE, 40), (BSHOOT, 3), (BCHARGE, 0), (HIDE, 30), (BSHOOT, 2)],
                       [(HIDE, 25), (RING, 0), (BCHARGE, 0), (SUMMON, 2), (BSHOOT, 3)]]),
)

ROUTE = [
    ('go', (13, 5, 3)),         # stone lantern, east branch
    ('go', (11, 1, 1)),         # the key, over three lava rooms
    ('go', (10, 5, 3)),         # stone lantern
    ('go', (7, 10, 1)),         # gem stash
    ('go', (5, 2, 2)),          # stone lantern by the gate
    ('go', (1, 5, 5)),          # through the gate
    ('boss',),
]

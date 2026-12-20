"""Stage 5: Clockwork Ruins. 4 x 3 screens. Boss: the Karakuri Daimyo.

New: conveyor floors carry Jenkin along; timed gates open and shut on the
stage's beat; a lever raises or drops the iron bars.
"""
from stages import *

SPEC = dict(
    num=5,
    name='STAGE 5: CLOCKWORKS',
    intro=('STAGE 5: CLOCKWORK\nRUINS\n\n'
           'CONVEYORS CARRY YOU.\n'
           'GATES OPEN ON A BEAT.\n'
           'PULL THE LEVER IN THE\n'
           'EAST TO DROP THE BARS.'),
    boss_text=('THE GATE SLAMS SHUT!\n\nTHE KARAKURI DAIMYO\n'
               'WINDS UP. ONLY A STUN\nCRACKS ITS ARMOR.'),
    clear=('THE DAIMYO FALLS APART.\n\n'
           'THE FIFTH BELL RINGS.\n'
           '5 OF 9 BELLS.\n\n'
           'GAME SAVED.'),
    w=4, h=3,
    pulse=63,
    tiles=[
        ('.', 'metal', 0),
        ('#', 'gear', SOLID),
        ('H', 'pipe', SOLID),
        ('x', 'crate', SOLID | CUT),
        ('v', 'conv_d', CONV),          # conveyors: tile & 3 is the direction
        ('^', 'conv_u', CONV),
        ('<', 'conv_l', CONV),
        ('>', 'conv_r', CONV),
        ('D', 'door', SOLID | DOOR),
        ('L', 'shrine', SHRINE),
        ('l', 'lever', SOLID | SWITCH),
        ('G', 'gate_up', SOLID),        # 11: shut now, opens on the beat
        ('o', 'gate_down', 0),          # 12: open now, shuts on the beat
        ('S', 'rail', SOLID),           # 13: iron bars (drop with the lever)
        ('s', 'metal', 0),              # 14: (rise with the lever)
    ],
    shut='#',
    map='''
############ ############ ############ ############
#.3......3.# #..........# #..........# #K<<<<<<<<<#
#..........# #.H......H.# #.H..x..H..# #.HHHHHHHH^#
#..h....h..# #....B.....# #..........# #.H......H^#
#..........# #..........# #.H..2..H..# #.H......H^#
#.x......x.# #.H......H.# #........... ..H......H^#
#####..##### #####..##### #####..##### ##########^#

#####..##### #####DD##### #####..##### ##########^#
#..........# #...H..H...# #..........# #.........^#
#.H..1...H.# #.L......1.# #.H.2....H.# #.H...1...^#
#........... ...........# #....>>>>>>> >>>>>>>>>>^#
#.H......H.# #.x......x.# #.H......H.# #.H...x....#
#....x.....# #....<<<<..# #....SS....# #..........#
#####..##### ############ #####..##### ############

#####..##### ############ #####..##### ############
#....x.....# #....2.....# #....1.....# #..x....x..#
#.x.....1..# #.H......H.# #HH.HHHH.HH# #.HHHH.HHH.#
#..@........ .....L.>>>>> .....G..o... .......l.S$#
#....x.....# #.H......H.# #HH.HHHH.HH# #.HHHH.HHH.#
#.H......H.# #........... .......3...# #..x....x..#
############ ############ ############ ############
''',
    enemies=[
        dict(beh=WALK, hp=3, spd=1, flags=ARMOR, art=('puppet0', 'puppet1')),
        dict(beh=WALK, hp=2, spd=1, art=('ashigaru0', 'ashigaru1')),
        dict(beh=TURRET, hp=3, spd=0, art=('turret0', 'turret1')),
    ],
    boss=dict(hp=16, ph2=8, flags=B_STUN, spd=3, summon=1, art=('daimyo0', 'daimyo1'),
              scripts=[[(STALK, 60), (RING, 0), (BCHARGE, 0)],
                       [(BCHARGE, 0), (RING, 0), (STALK, 20), (BCHARGE, 0)]]),
)

ROUTE = [
    ('go', (9, 5, 3)),          # stone lantern
    ('go', (11, 6, 3)),         # through the timed gates
    ('switch', (11, 7, 3)),     # lever: the bars drop
    ('go', (11, 10, 3)),        # gem stash
    ('go', (3, 1, 1)),          # ride the conveyors to the key
    ('go', (5, 2, 2)),          # stone lantern by the gate
    ('go', (1, 5, 5)),          # through the gate
    ('boss',),
]

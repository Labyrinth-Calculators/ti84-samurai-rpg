"""Stage 2: Sunken Mire. 4 x 3 screens. Boss: Numahebi, the marsh serpent.

New: mud (half speed) and taiko drums. Striking a drum (katana or shuriken)
flips the lily pads: pads that were up sink, pads that were down rise.
"""
from stages import *

SPEC = dict(
    num=2,
    name='STAGE 2: SUNKEN MIRE',
    intro=('STAGE 2: SUNKEN MIRE\n\n'
           'MUD SLOWS YOUR STEPS.\n'
           'STRIKE A TAIKO DRUM TO\n'
           'RAISE OR SINK THE LILY\n'
           'PADS. FIND THE KEY AND\n'
           'FACE NUMAHEBI.'),
    boss_text=('THE GATE SLAMS SHUT!\n\nNUMAHEBI, THE MARSH\n'
               'SERPENT, RISES FROM\nTHE BLACK WATER...'),
    clear=('NUMAHEBI SINKS AWAY.\n\n'
           'THE SECOND BELL RINGS.\n'
           '2 OF 9 BELLS.\n\n'
           'GAME SAVED.'),
    w=4, h=3,
    tiles=[
        ('.', 'grass', 0),
        ('T', 'deadtree', SOLID),
        ('r', 'reeds', SOLID),
        ('~', 'water', SOLID),
        ('m', 'mud', SLOW),
        ('b', 'bush', SOLID | CUT),
        ('D', 'door', SOLID | DOOR),
        ('#', 'wall', SOLID),
        (':', 'path', 0),
        ('L', 'shrine', SHRINE),
        ('R', 'rock', SOLID),
        ('=', 'bridge', 0),
        ('d', 'drum', SOLID | SWITCH),
        ('w', 'water', SOLID),          # 13: a sunken pad (rises on a drum)
        ('p', 'lilypad', 0),            # 14: a raised pad (sinks on a drum)
    ],
    shut='#',
    map='''
TTTTTTTTTTTT ############ TTTTTTTTTTTT TTTTTTTTTTTT
T~~~~~~~~~~T #..........# T..r....r..T T~~~~~~~~~~T
T~mmm.$.mm~T #.~~....~~.# T.mmmmmmm..T T~~~.K.~~~~T
T~m.......~T #.~~.B..~~.# T.mg.g.gm..w wwww......rT
T~~mm..mm~~T #..........# T.mmmmmmm..T T~~~~pp~~~~T
T..r.....r.T #..........# T..r....r..T T.....mm...T
TTTTT..TTTTT #####..##### TTTTTTTTTTTT TTTTT..TTTTT

TTTTT..TTTTT #####DD##### TTTTTTTTTTTT TTTTT..TTTTT
T.m...m...rT T...#..#...T T.....~~~~~T T~~~~..~~~~T
T.mm.11..m.T T.2......L.T T.d...~~~~~T T~~~....d~~T
T........... ...........= ......wwwwww www........T
T.r..m..2..T T.r..mm..r.T T.....~~~~~T T~~~..3...~T
T....mm....T T..2.......T T..3..~~~~~T T~~~~~~~~~~T
TTTTT..TTTTT TTTTT..TTTTT TTTTT..TTTTT TTTTTTTTTTTT

TTTTT..TTTTT TTTTT..TTTTT TTTTT..TTTTT TTTTTTTTTTTT
T..m.....r.T T...r..r...T T....m.....T T~~~~~~~~~~T
T.mmm..1...T T.1......1.T T.d..m..3..T T~mmmmbbm.~T
T.m...@..... .....L...... .......~pppp ppmm.mb$b.~T
T.mm..r...mT T..mm..mm..T T..mm..~~~~T T~mmmmbbm.~T
T.....mm...T T.r......r.T T.1....~~~~T T~~~~~~~~~~T
TTTTTTTTTTTT TTTTTTTTTTTT TTTTTTTTTTTT TTTTTTTTTTTT
''',
    enemies=[
        dict(beh=HOP, hp=2, spd=0, art=('kappa0', 'kappa1')),
        dict(beh=WALK, hp=2, spd=1, art=('ashigaru0', 'ashigaru1')),
        dict(beh=FLOAT, hp=1, spd=1, flags=FLY, art=('hitodama0', 'hitodama1')),
    ],
    boss=dict(hp=14, ph2=7, flags=0, spd=1, summon=1, art=('numahebi0', 'numahebi1'),
              scripts=[[(HIDE, 40), (BSHOOT, 2), (STALK, 40), (HIDE, 30), (BSHOOT, 2), (BCHARGE, 0)],
                       [(HIDE, 25), (BSHOOT, 3), (SUMMON, 1), (BCHARGE, 0), (HIDE, 25), (RING, 0)]]),
)

ROUTE = [
    ('go', (9, 5, 3)),          # stone lantern
    ('switch', (6, 2, 2)),      # drum: raise the pads east of it
    ('go', (7, 4, 3)),
    ('switch', (7, 8, 2)),      # drum: pads around the key island rise
    ('go', (3, 5, 2)),          # the key
    ('go', (7, 4, 3)),
    ('switch', (7, 8, 2)),      # pads back the way we came
    ('go', (5, 9, 2)),          # stone lantern by the gate
    ('go', (5, 5, 1)),          # through the gate
    ('boss',),
]

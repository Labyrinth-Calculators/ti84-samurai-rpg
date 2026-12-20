"""8x8 tile art, shared by the stages. 'X' = black."""

T = {}
T['grass'] = '''........
........
........
........
........
........
........
........'''
T['tree'] = '''.XXXXXX.
XX.X.XXX
X.X.X.XX
XX.X.X.X
XXXXXXXX
.XXXXXX.
...XX...
..XXXX..'''
T['rock'] = '''..XXXX..
.X....X.
X..X...X
X.....XX
X....X.X
X.X...XX
.X...XX.
..XXXX..'''
T['water'] = '''........
.XX...XX
X..X.X..
........
........
.XX...XX
X..X.X..
........'''
T['bush'] = '''..XXXX..
.X.X.XX.
X.X.X.XX
XX.X.X.X
X.X.X.XX
XX.X.X.X
.XXXXXX.
........'''
T['door'] = '''XXXXXXXX
X......X
X.XXXX.X
X.X..X.X
X.XXXX.X
X..XX..X
X..XX..X
XXXXXXXX'''
T['wall'] = '''XXXXXXXX
X...X...
X...X...
XXXXXXXX
..X...X.
..X...X.
XXXXXXXX
X...X...'''
T['flowers'] = '''........
.X......
X.X..X..
.X..X.X.
.....X..
..X.....
.X.X....
..X.....'''
T['path'] = '''........
.X...X..
........
...X...X
........
.X...X..
........
...X...X'''
T['bridge'] = '''X......X
XXXXXXXX
X......X
XXXXXXXX
X......X
XXXXXXXX
X......X
XXXXXXXX'''
T['tallgrass'] = '''........
.X...X..
.X.X.X.X
...X...X
........
.X...X..
.X.X.X.X
...X...X'''
T['stairs'] = '''XXXXXXXX
X......X
XXXXXXXX
X......X
XXXXXXXX
X......X
XXXXXXXX
X......X'''
T['shrine'] = '''...XX...
..X..X..
.XXXXXX.
.X.XX.X.
.X.XX.X.
.XXXXXX.
...XX...
.XXXXXX.'''
T['pedestal'] = '''........
.XXXXXX.
X......X
XXXXXXXX
.X....X.
.X....X.
XXXXXXXX
XXXXXXXX'''

# ---------------------------------------------------------------- swamp
T['mud'] = '''
........
.X..X...
...X..X.
X.X.....
....X.X.
.X.X....
X.....X.
..X.X...'''
T['deepmud'] = '''
X.X.X.X.
.X...X..
X.X.X.X.
...X...X
X.X.X.X.
.X...X..
X.X.X.X.
...X...X'''
T['reeds'] = '''
.X...X..
.X..XX..
XX..X..X
.X.XX..X
.X.X..XX
.XXX..X.
..X..XX.
XXXXXXXX'''
T['lilypad'] = '''
........
.XX..XX.
XooXXooX
X.XX..XX
XXX..XXX
X..XX..X
.XXXXXX.
........'''
T['drum'] = '''
.XXXXXX.
X......X
XXXXXXXX
X.X..X.X
X..XX..X
X.X..X.X
XXXXXXXX
.X....X.'''
T['deadtree'] = '''
X.X..X.X
.X.XX.X.
..X.XX..
...XX...
...XX...
..XXX...
.XX.XX..
XXXXXXX.'''
T['boards'] = '''
XXXXXXXX
X..X...X
X..X...X
XXXXXXXX
X...X..X
X...X..X
XXXXXXXX
X..X...X'''
# ---------------------------------------------------------------- hills
T['ash'] = '''
........
...X....
........
......X.
.X......
........
....X...
........'''
T['cliff'] = '''
XXXXXXXX
X.X.X.XX
.X.X.X.X
XX.X.X.X
X.X.X.XX
.X.X.X.X
XXXXXXXX
X.X.X.X.'''
T['burnt'] = '''
..X..X..
X.X.XX.X
.XXXX.X.
..XXX...
...XX...
...XX...
..XXXX..
.XXXXXX.'''
T['lane'] = '''
X......X
X......X
X..X...X
X......X
X......X
X...X..X
X......X
X......X'''
T['crack'] = '''
XXXXXXXX
X..X...X
X.X.X..X
XX...X.X
X.....XX
X..X...X
X.X.X..X
XXXXXXXX'''
T['gong'] = '''
XXXXXXXX
X.XXXX.X
.XoooXX.
.XoXoXX.
.XooXoX.
.XXXXXX.
X.XXXX.X
XX....XX'''
T['vent'] = '''
........
.X.X.X..
..XXX...
.XX.XX..
.X...X..
.XX.XX..
..XXX...
........'''
# ---------------------------------------------------------------- snow
T['snow'] = '''
........
........
.....X..
........
........
.X......
........
........'''
T['ice'] = '''
........
.X......
..X.....
........
....X...
.....X..
......X.
........'''
T['drift'] = '''
...XX...
..X..XX.
.X.....X
X.......
X.......
X......X
.X....X.
..XXXX..'''
T['pine'] = '''
...X....
..XXX...
.X.X.X..
..XXX...
.XX.XX..
XXXXXXX.
...X....
..XXX...'''
T['icerock'] = '''
.XXXXXX.
X.X....X
X..X...X
X...X..X
X....X.X
X.....XX
X......X
.XXXXXX.'''
T['icewall'] = '''
XXXXXXXX
X.X.X.XX
XX.X.X.X
XXXXXXXX
.X.X.X.X
X.X.X.XX
XXXXXXXX
XX.XX.XX'''
# ---------------------------------------------------------------- clockwork
T['metal'] = '''
X.......
........
........
........
....X...
........
........
........'''
T['conv_d'] = '''
X......X
X.X..X.X
X..XX..X
X......X
X.X..X.X
X..XX..X
X......X
X......X'''
T['gear'] = '''
.X.XX.X.
XXXXXXXX
.XX..XX.
XX.XX.XX
XX.XX.XX
.XX..XX.
XXXXXXXX
.X.XX.X.'''
T['pipe'] = '''
XXXXXXXX
X......X
XXXXXXXX
.X.X..X.
.X.X..X.
XXXXXXXX
X......X
XXXXXXXX'''
T['gate_up'] = '''
XXXXXXXX
XX.XX.XX
XX.XX.XX
XX.XX.XX
XX.XX.XX
XX.XX.XX
XX.XX.XX
XXXXXXXX'''
T['gate_down'] = '''
XXXXXXXX
........
........
........
........
........
........
XXXXXXXX'''
T['lever'] = '''
XXXXXXXX
X.....XX
X....X.X
X...X..X
X..X...X
X.XXX..X
X.XXX..X
XXXXXXXX'''
T['crate'] = '''
XXXXXXXX
XX....XX
X.X..X.X
X..XX..X
X..XX..X
X.X..X.X
XX....XX
XXXXXXXX'''
# ---------------------------------------------------------------- library
T['planks'] = '''
........
........
........
X...X...
........
........
........
..X...X.'''
T['shelf'] = '''
XXXXXXXX
X.X.XX.X
X.X.XX.X
XXXXXXXX
XX.X.X.X
XX.X.X.X
XXXXXXXX
X......X'''
T['lamp'] = '''
...XX...
..X..X..
.X.XX.X.
.X.XX.X.
.X....X.
..X..X..
...XX...
..XXXX..'''
T['desk'] = '''
........
XXXXXXXX
X.X.X..X
XXXXXXXX
.X....X.
.X....X.
.X....X.
........'''
T['paperwall'] = '''
XXXXXXXX
X..X...X
X..X...X
XXXXXXXX
X...X..X
X...X..X
XXXXXXXX
X..X...X'''
T['tatami'] = '''
X.......
X.......
X.......
XXXXXXXX
....X...
....X...
....X...
....X...'''
# ---------------------------------------------------------------- spire
T['stone'] = '''
X.......
........
........
.......X
........
...X....
........
........'''
T['pit'] = '''
XXXXXXXX
X......X
XXXXXXXX
XXXXXXXX
XXXXXXXX
XXXXXXXX
XXXXXXXX
XXXXXXXX'''
T['rail'] = '''
XXXXXXXX
X......X
XXXXXXXX
.X..X..X
.X..X..X
.X..X..X
XXXXXXXX
X......X'''
T['roof'] = '''
X...X...
.X.X.X.X
..X...X.
X...X...
.X.X.X.X
..X...X.
X...X...
.X.X.X.X'''
T['cloud'] = '''
........
..XX....
.X..X.X.
X....X.X
........
........
...XX...
..X..X..'''
# ---------------------------------------------------------------- caverns
T['lava'] = '''
XXXXXXXX
X.XXX.XX
XXX.XXXX
XXXXXX.X
X.XXXXXX
XXXX.XXX
XX.XXXXX
XXXXXXXX'''
T['crust'] = '''
X......X
.X....X.
...XX...
..X..X..
.X....X.
X......X
........
...XX...'''
T['cavewall'] = '''
XXXXXXXX
XX.XXX.X
X.X.X.XX
XXXXXXXX
.XXX.XXX
X.X.X.XX
XXXXXXXX
XXX.XXXX'''
T['ember'] = '''
........
....X...
........
.X......
........
......X.
........
..X.....'''
T['magmarock'] = '''
..XXXX..
.X.XX.X.
X.XXXX.X
XXX..XXX
XX.XX.XX
X.XXXX.X
.XXXXXX.
..XXXX..'''
# ---------------------------------------------------------------- keep
T['flag'] = '''
XXXXXXXX
X.XXXX.X
X.X..X.X
X.XXXX.X
X.X..X.X
X.XXXX.X
X......X
XXXXXXXX'''
T['castlewall'] = '''
XXXXXXXX
X...X..X
X...X..X
XXXXXXXX
..X...X.
..X...X.
XXXXXXXX
XXXXXXXX'''
T['carpet'] = '''
X.X..X.X
.X....X.
X.X..X.X
........
X.X..X.X
.X....X.
X.X..X.X
........'''
T['pillar'] = '''
XXXXXXXX
.X....X.
.X.XX.X.
.X.XX.X.
.X.XX.X.
.X.XX.X.
.X....X.
XXXXXXXX'''

from art import vflip as _vf, mirror as _mi, rot as _rot
T['conv_u'] = _vf(T['conv_d'])
T['conv_l'] = _rot(T['conv_d'])
T['conv_r'] = _mi(T['conv_l'])

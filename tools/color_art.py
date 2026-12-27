"""All art of the color version (TI-84 Plus C Silver Edition).

Tiles and Jenkin are drawn here pixel by pixel; each letter is a color of
KEY and '.' is see-through. Enemies and oni lords keep the shapes of
tools/sprites.py and are painted row by row (see paint()).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import rows, mirror, vflip, rot
from sprites import S as MONO

KEY = dict(
    k='101018', K='3a3d4a', s='6b7280', S='a3adb8', w='f4f6f0', n='1b2350',
    b='2f62c8', B='6db4f0', c='c8ecf8', g='3f9b3a', G='7cc850', d='1f5a30',
    D='123a26', y='f7d848', Y='fdf0a0', o='f08a28', O='b8541c', r='d83030',
    R='7c1c28', p='f4a0a8', P='7a3fb0', V='3c2260', v='b890e8', t='d8b078',
    T='9a6436', u='5c3820', U='34201a', e='f2c090', m='7a5a34', M='5a6a34',
    a='8a8078', A='5a524e', q='2c8c8c', Q='6cd0c0', h='e6d6a8', H='4a5a70',
    j='8296ac', z='e6f0f8', Z='b4cce0', i='2e3a6a', l='ffc038', L='f0581c',
    x='2c2a3c', C='40e0e8', f='747a90', F='565c72', W='78b048', N='000008',
    J='2848a0', E='c89870')


def rgb(ch):
    v = KEY[ch]
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def rgb565(c):
    return (c[0] >> 3) << 11 | (c[1] >> 2) << 5 | c[2] >> 3


T = {}
def tile(name, art):
    r = rows(art)
    assert len(r) == 8, name
    for ch in ''.join(r):
        assert ch in KEY, (name, ch)
    T[name] = '\n'.join(r)

# ---------------------------------------------------------------- glade
tile('grass', '''
GGGGGGGG
GGWGGGGG
GGGGGGWG
GGGGGGGG
GWGGGGGG
GGGGGWGG
GGGGGGGG
GGGWGGGG''')
tile('tree', '''
GggggdGG
gGgggggd
gggGgggd
dggggdgd
ddgdgddd
GddddddW
WWduTdWW
GWuuTuWG''')
tile('rock', '''
GGSSSsGG
GSwSSssG
SwSSSSsK
SSSSsSsK
SSsSSssK
sSSSsssK
WsssssKW
GWKKKKWG''')
tile('water', '''
bbbbbbbb
bBBbbbBB
Bbbcbbbb
bbbbbbbb
bbbbbbbb
bbbBBbbb
bbBbbcbb
bbbbbbbb''')
tile('bush', '''
GGWgggGG
GgGgGggG
gGggggGd
ggGgGggd
gGggggdd
dggGgddd
WddddddW
GWWWWWWG''')
tile('door', '''
KsssssSK
sSSSSSSK
sSyyyySK
sSyKKySK
sSyyyySK
sSSKKSSK
sSSKKSSK
KKKKKKKK''')
tile('wall', '''
SSSsSSSS
sssKssss
sssKssss
KKKKKKKK
SsSSSSsS
sKssssKs
sKssssKs
KKKKKKKK''')
tile('flowers', '''
GGGGGGGG
GrGGGWGG
ryrGGyGG
GrGGywyG
GgGGGyGG
GGpGGgGG
GpypGGWG
GGpGGGGG''')
tile('path', '''
tttttttt
tEttttht
tttttttt
tthttEtt
tttttttt
tEttttth
ttttEttt
thtttttt''')
tile('bridge', '''
uTTTTTTu
uttttttu
uTTTTTTu
uUUUUUUu
uTTTTTTu
uttttttu
uTTTTTTu
uUUUUUUu''')
tile('tallgrass', '''
GGGGGGGG
GgGGGgGG
GgGgGgGg
WgWgWgWg
GGGGGGGG
GGGgGGGg
GgGgGgGg
WgWgWgWg''')
tile('stairs', '''
SSSSSSSS
ssssssss
SSSSSSSS
ssssssss
SSSSSSSS
ssssssss
SSSSSSSS
KKKKKKKK''')
tile('shrine', '''
GGGssGGG
GGssssGG
GssssssG
GGsyysGG
GGslysGG
GKKKKKKG
WGGssGGW
WKssssKW''')

# ---------------------------------------------------------------- swamp
tile('mud', '''
mmmmmmmm
mmummmTm
mmmmummm
mTmmmmmm
mmmmmumm
mummmmTm
mmmTmmmm
mmmmmmum''')
tile('reeds', '''
GTGGGTGG
GTdGGTdG
dgGdTgGd
dgddTgdd
dgGddggd
ddggdgdd
ddgdgddd
bdddddbb''')
tile('lilypad', '''
bbbbbbbb
bGGbbGGb
GWWGGWWG
GWGWWGWG
GWWGGWWG
GWWWWWWG
bGGGGGGb
bbdddbbb''')
tile('drum', '''
GrrrrrrG
rwwwwwwr
RrrrrrrR
ryrrrryr
rrryyrrr
ryrrrryr
RrrrrrrR
GKGGGGKG''')
tile('deadtree', '''
uGGTGGuG
GuGTuGuG
GGuuTuGG
GGGuTGGG
GGGuTGGW
GGuuTGWG
GuuGTuWG
uuWuuTuG''')

# ---------------------------------------------------------------- hills
tile('ash', '''
aaaaaaaa
aaaSaaaa
aaaaaaaa
aaaaaaAa
aAaaaaaa
aaaaaaaa
aaaaSaaa
aaaaaaaa''')
tile('cliff', '''
TtTTtTTt
OTTOTTOT
TOTTOTuT
uTOuTOuT
OuTuOTuO
uOuUuuUu
UuUUuUUu
UUUUUUUU''')
tile('burnt', '''
aakaakaa
kakakkak
akkkkaka
aakkOaaa
aaakkaaa
aaakkaaa
aakkkkaa
akkkkkka''')
tile('lane', '''
ATTTTTTA
ATTmTTTA
ATTTTTTA
ATTTTmTA
ATTTTTTA
ATmTTTTA
ATTTTTTA
ATTTmTTA''')
tile('crack', '''
aTTTTTTu
TTkTTTTu
TkTkTTku
TTTTkkTu
TTTkTTTu
TTkTkTTu
TkTTTkTu
uuuuuuuu''')
tile('gong', '''
RRRRRRRR
RayyyyaR
RyYyyooR
RyyooyoR
RyyoyooR
RyooyooR
RaooooaR
RAaaaaAR''')
tile('vent', '''
aaaaaaaa
aAAAAAaa
aAOLOAaa
aALlLAaa
aAOLOAaa
aAAAAAaa
aaaaaaaa
aaaaaSaa''')

# ---------------------------------------------------------------- snow
tile('snow', '''
zzzzzzzz
zzzzzzzz
zzzzzZzz
zzzzzzzz
zzzzzzzz
zZzzzzzz
zzzzzzzz
zzzzzzZz''')
tile('ice', '''
BBBBBBBB
BcBBBBBB
BBcBBBBB
BBBcBBBB
BBBBBBcB
BBBBBBBc
BcBBBBBB
BBBBBBBB''')
tile('drift', '''
zzwwwwzz
zwwwwwwz
wwwwwwwZ
wwwwwwZZ
wwwwwwZZ
wwwwwZZj
ZwwZZZjZ
zZjjjjZz''')
tile('pine', '''
zzzwzzzz
zzzgdzzz
zzwwgdzz
zzggdzzz
zwwggddz
wgggdddd
zZZuuZZz
zzZuuZzz''')
tile('icerock', '''
zBccccBz
BccwcccB
cwcccBcb
ccccBccb
cccBcccb
ccBcccBb
BccccBbb
zbbbbbbz''')
tile('icewall', '''
ccccBccc
BBBbBBBB
BBBbBBBB
bbbbbbbb
cBcccccB
BbBBBBBb
BbBBBBBb
JJJJJJJJ''')

# ---------------------------------------------------------------- clockwork
tile('metal', '''
HFFFFFFF
FFFFFFFF
FFFFFFFF
FFFFFFFF
FFFFFFFF
FFFFFFFF
FFFFFFFF
FFFFFFFH''')
tile('conv_d', '''
KTTTTTTK
KyTTTTyK
KTyTTyTK
KTTyyTTK
KyTTTTyK
KTyTTyTK
KTTyyTTK
KuuuuuuK''')
tile('gear', '''
xOoxxoOx
OooOOooo
xoOKKOox
oOKyyKOo
oOKyyKOo
xoOKKOox
oooOOooO
xOoxxoOx''')
tile('pipe', '''
KKKKKKKK
SwSSSSSS
ssssssss
KKKKKKKK
OooKOooo
OOOKOOOO
OOOKOOOO
KKKKKKKK''')
tile('gate_up', '''
KKKKKKKK
KSsKSsKK
KSsKSsKK
rrrrrrrr
KSsKSsKK
KSsKSsKK
KSsKSsKK
KKKKKKKK''')
tile('gate_down', '''
KKKKKKKK
FFFFFFFF
FFGFFGFF
FFFFFFFF
FFFFFFFF
FFGFFGFF
FFFFFFFF
KKKKKKKK''')
tile('lever', '''
KKKKKKKK
KFFFFrrK
KFFFFrrK
KFFFSFFK
KFFSFFFK
KFyyyFFK
KFOOOFFK
KKKKKKKK''')
tile('crate', '''
uTTTTTTu
TutttTuT
TtuttuTT
TttuuttT
TttuuttT
TtuttuTT
TuTTTTuT
uUUUUUUu''')
tile('rail', '''
SSSSSSSS
ssssssss
KKKKKKKK
KjKKjKKj
KjKKjKKj
KjKKjKKj
SSSSSSSS
ssssssss''')

# ---------------------------------------------------------------- library
tile('planks', '''
TTTTTTTT
TTTmTTTT
TTTTTTmT
uuuuuuuu
TTTTTTTT
TmTTTTTT
TTTTTmTT
uuuuuuuu''')
tile('shelf', '''
UuuuuuuU
urbygrPu
urbygrPu
UuuuuuuU
uyrPbbgu
uyrPbbgu
UuuuuuuU
UUUUUUUU''')
tile('lamp', '''
TTTkkTTT
TTrrrrTT
TrYYYYrT
TrYlYYrT
TrYYlYrT
TTrYYrTT
mTTkkTTm
mmkkkkmm''')
tile('desk', '''
TTTTTTTT
ttttwwtt
ttttwwtt
EEEEEEEE
uuuuuuuu
TuTTTTuT
TuTTTTuT
mUmmmmUm''')
tile('paperwall', '''
uuuuuuuu
uhhuhhhu
uYhuYhhu
uuuuuuuu
uhhhuhhu
uYhhuYhu
uuuuuuuu
UUUUUUUU''')
tile('tatami', '''
dhhhhhhh
dhhWhhhh
dhhhhhWh
dddddddd
hhhhdhhh
hhWhdhhW
hhhhdhhh
dddddddd''')

# ---------------------------------------------------------------- spire
tile('stone', '''
jfffffff
ffffffff
ffffffff
fffffffF
ffffffff
fffFffff
ffffffff
FffffffF''')
tile('pit', '''
xxxxxxxx
nnnnnnnn
nnnnnnnn
nniinnnn
nnnnnnnn
nnnnniin
nnnnnnnn
nnnnnnnn''')
tile('roof', '''
JbJJJbJJ
bBbJbBbJ
JbnbJbnb
nJJJnJJJ
JbJJJbJJ
bBbJbBbJ
JbnbJbnb
nJJJnJJJ''')
tile('pillar', '''
fSSSSSSf
fKsSSsKf
ffsSwsff
ffsSwsff
ffsSwsff
ffsSwsff
fSssssKf
KKKKKKKK''')

# ---------------------------------------------------------------- caverns
tile('lava', '''
LLLLLLLL
LlLLLoLL
LLLoLLLL
ooLLLLlL
LLLLLoLL
LLlLLLLL
LoLLLLoo
LLLLlLLL''')
tile('crust', '''
AAAALAAA
AAALAAAA
LAALAAAA
ALLALLAA
AAAAAALL
AAAALAAA
AAAALAAA
AAALAAAA''')
tile('cavewall', '''
uAAuuAAA
AaAAuAaA
AAAUAAAU
UUUUUUUU
AAuuAAAu
aAAuAaAA
AAUUAAUU
UUUUUUUU''')
tile('ember', '''
AAAAAAAA
AAAAOAAA
AAAAAAAA
AuAAAAAA
AAAAAAuA
AAAAAAAA
AAoAAAAA
AAAAAAAA''')
tile('magmarock', '''
AAUUUUAA
AUuLuuUA
UuLuuuuU
uuoLuLuU
uuuloLuU
UuuuLuuU
AUuuuLUA
AAUUUUAA''')

# ---------------------------------------------------------------- keep
tile('castlewall', '''
PPPVPPPP
PVVVPVVV
VVVxVVVV
xxxxxxxx
PVPPPPVP
VxPVVVxP
VxVVVVxV
xxxxxxxx''')
tile('carpet', '''
RrrrrrrR
rrryyrrr
rryrryrr
ryrrrryr
ryrrrryr
rryrryrr
rrryyrrr
RrrrrrrR''')

T['conv_u'] = vflip(T['conv_d'])
T['conv_l'] = rot(T['conv_d'])
T['conv_r'] = mirror(T['conv_l'])

# the same tile in another place: colors to swap, per stage
_murk = {'G': 'M', 'W': 'm', 'b': 'q', 'B': 'Q', 'c': 'Q', 'g': 'd', 'd': 'D'}
_ash = {'G': 'a', 'W': 'A', 'g': 'T', 'd': 'u', 't': 'E', 'h': 't', 'E': 'T', 'b': 'H', 'B': 'j', 'c': 'S'}
_snow = {'G': 'z', 'W': 'Z', 't': 'Z', 'h': 'z', 'E': 'j', 'S': 'c', 's': 'B', 'K': 'J'}
_clock = {'G': 'F', 'W': 'H'}
_lib = {'G': 'T', 'W': 'm'}
_spire = {'G': 'f', 'W': 'F'}
_cave = {'G': 'A', 'W': 'u', 't': 'A', 'h': 'a', 'E': 'u', 'f': 'A'}
_keep = {'G': 'i', 'W': 'x', 'f': 'i', 'F': 'x', 'j': 'P', 'T': 'i', 'm': 'x', 'A': 'x'}
SWAP = {
    2: {'*': _murk, 'lilypad': {'b': 'q', 'd': 'D'}, 'mud': {}, 'wall': {}, 'bridge': {}, 'path': {'t': 'M', 'h': 'W', 'E': 'm'}},
    3: {'*': _ash, 'ash': {}, 'cliff': {}, 'burnt': {}, 'lane': {}, 'crack': {}, 'gong': {}, 'vent': {}},
    4: {'*': _snow, 'pine': {}, 'icewall': {}, 'icerock': {}, 'snow': {}, 'ice': {}, 'drift': {},
        'water': {'b': 'J', 'B': 'b', 'c': 'B'}, 'door': {}, 'shrine': {'G': 'z', 'W': 'Z'}},
    5: {'*': _clock, 'gate_down': {}},
    6: {'*': _lib, 'tatami': {}},
    7: {'*': _spire},
    8: {'*': _cave, 'ember': {}, 'crust': {}, 'magmarock': {}, 'cavewall': {}},
    9: {'*': _keep, 'mud': {}, 'ice': {}, 'pit': {'x': 'N', 'n': 'N', 'i': 'n'}, 'crust': {'A': 'x'}, 'carpet': {}},
}


def tile_art(name, stage):
    if name == 'blank':
        return '\n'.join(['N' * 8] * 8)
    sw = SWAP.get(stage, {})
    sw = sw.get(name, sw.get('*', {}))
    return ''.join(sw.get(ch, ch) for ch in T[name])


# ================================================================ sprites
def paint(art, codes, edge=None, dots=()):
    """Color a black-and-white sprite. codes: per row two letters, the
    color of 'X' and of 'o'. edge: 'X' at the outline gets this color.
    dots: (x, y, color) for single pixels, y may be a tuple of rows."""
    w = len(rows(art, len(art.strip().splitlines()[0].strip()))[0])
    r = rows(art, w)
    codes = codes.split()
    if len(codes) < len(r):
        codes += [codes[-1]] * (len(r) - len(codes))
    out = []
    for y in range(len(r)):
        line = ''
        for x in range(w):
            ch = r[y][x]
            if ch == '.':
                line += '.'
                continue
            c = codes[y][0 if ch == 'X' else 1]
            if edge and ch == 'X' and any(
                    not (0 <= x + dx < w and 0 <= y + dy < len(r)) or r[y + dy][x + dx] == '.'
                    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0))):
                c = edge
            line += c
        out.append(line)
    for (x, y, c) in dots:
        for yy in (y if isinstance(y, tuple) else (y,)):
            if out[yy][x] != '.':
                out[yy] = out[yy][:x] + c + out[yy][x + 1:]
    return '\n'.join(out)


S = {}
def two(name, codes, edge=None, dots0=(), dots1=None):
    S[name + '0'] = paint(MONO[name + '0'], codes, edge, dots0)
    S[name + '1'] = paint(MONO[name + '1'], codes, edge, dots0 if dots1 is None else dots1)

two('kappa', 'gB gB kG kG yG gd dY gd', dots0=[(3, 4, 'o'), (4, 4, 'o')])
two('hitodama', 'cc Bc Bc bc bw bc ib ii')
two('ashigaru', 'ot oO ke ke RR RR Rs KK', dots0=[(7, (1, 2, 3, 4, 5), 'w'), (7, (6, 7), 'T')])
two('kitsune', 'oo ow ky ow ow oo ww Oo', dots0=[(7, (2, 3), 'w')])
two('wolf', 'ss ss sr sw sS sS KK KK')
two('puppet', 'Tt Tt kt Tt Tr by bb uu')
two('turret', 'yy oy Oo jr ss Kj ss KK')
two('scroll', 'Tt hY kY hY kY hY Tt rr')
two('tengu', 'kk kk Kr rw rr kO kk yy')
two('onisoldier', 'yy rr ky rr wR RR rr RR')
two('shadow', 'VV PP Pr VV PV vV VV VV', dots0=[(3, 2, 'y'), (4, 2, 'y')])
two('wisp', 'CC Cw Cw Cw Cw Cw CC CC')

two('thornback', 'dG dG dG gG gG gW Dy Dy DG gG gk gG dd uu uu', edge='D',
    dots0=[(3, 10, 'r'), (4, 10, 'r'), (11, 10, 'r'), (12, 10, 'r')])
two('numahebi', 'dq dq ry ry qQ qQ qQ qQ qQ qQ qQ qQ qQ qW dq dq', edge='D')
two('hinoushi', 'YY YY YY oO ky ky TO kO oO OT OT OT uO uu uu uu', edge='U')
two('kyubi', 'ow ow ow ow ow ry ow kw ow oY oY oY oY ow ow ow', edge='O')
two('daimyo', 'Kj Kj ry Kj Kj sj sy sj sj yR sj Kj Oo Oo Oo Oo', edge='k')
two('bunko', 'nn nn ii iC ii iw ii ib ib ib ii ii ii nn nn nn', edge='k')
two('kazekiri', 'kk ks ks kr kr ks sr sr Ks yr ry ry Ko yy yy yy', edge='k')
two('yomihebi', 'Ro Ro Ro kY kY oy oy oy oy oy oy oy ry ry Ro Ro', edge='R')
two('shogun', 'yy yy yR ye ke ew kr PV PV yV yV yV PV Vv KK KK', edge='k')

# 0 down 1 down 2 up 3 up 4 left 5 left 6 right 7 right
_hd = '''
...kk...
..kkkk..
.keeeek.
.kkeekk.
..keek..
JbbrrbbJ
.kJbbJk.
.nn..n..'''
_hu = '''
...kk...
..kkkk..
.kkkkkk.
.kkkkkk.
..kkkk..
JbbrrbbJ
.JJbbJJ.
.nn..n..'''
_hl = '''
....kk..
..kkkk..
.keekkk.
.kekkkk.
..eekk..
.Jbbrrbb
..JJbbJ.
..nn.nn.'''
PLAYER = [_hd, _hd.replace('.nn..n..', '..n..nn.'), _hu, _hu.replace('.nn..n..', '..n..nn.'),
          _hl, _hl.replace('..nn.nn.', '.nn..nn.'), mirror(_hl), mirror(_hl.replace('..nn.nn.', '.nn..nn.'))]
PLAYER = ['\n'.join(rows(p)) for p in PLAYER]

_su = '''
...w....
..wcS...
..wcS...
..wcS...
..wcS...
.yyyyy..
..RrR...
...R....'''
_sr = '''
........
........
.y......
RywwwwS.
rycccccw
RySSSSS.
.y......
........'''
_sul = '''
wS......
wcS.....
.wcS....
..wcS...
...wcSy.
....wyy.
....yyRr
......rR'''
SWORD = [vflip(_su), _su, mirror(_sr), _sr, _sul, mirror(_sul), vflip(_sul), vflip(mirror(_sul))]
SWORD = ['\n'.join(rows(p)) for p in SWORD]

ENG = dict(
 puff='''
.w...S..
...w...w
S.w.Y...
..Y.w.S.
.w.Y.w..
S...w.Y.
..w....S
.S..w...''', heart='''
........
.kk.kk..
kprkrrk.
krrrrrk.
.krrrk..
..krk...
...k....
........''', gem='''
...k....
..kCk...
.kCcqk..
kCcCqqk.
.kCqqk..
..kqk...
...k....
........''', key='''
..yyy...
.yk.ky..
.yk.ky..
..yyy...
...y....
...yo...
...y....
...yo...''', vessel='''
.kk..kk.
krrkkrrk
kwprrrrk
kprrrrrk
.krrrrk.
..krrk..
...kk...
........''', bell='''
Y..kk..Y
..kyyk..
.kYyyok.
.kYyyok.
.kYyyok.
kyyyyyyk
...ok...
Y..kk..Y''', shuri0='''
........
...w....
...Sw...
.wSkkSw.
..wSS...
...w....
........
........''', shuri1='''
........
..w..w..
...SS...
...kk...
...SS...
..w..w..
........
........''', orb0='''
........
...oo...
..oyyo..
.oywwyo.
.oywwyo.
..oyyo..
...oo...
........''', orb1='''
........
...rr...
..rook..
.rowwor.
.rowwor.
..roor..
...rr...
........''', boulder0='''
..kkkk..
.ktSssk.
ktssssKk
ksssKssk
kssKsssk
kssssKKk
.ksssKk.
..kkkk..''', boulder1='''
..kkkk..
.ksssSk.
kssKstsk
ksKssssk
kssssKsk
kKsssssk
.kKKssk.
..kkkk..''', stash='''
........
.uuuuuu.
uTttttTu
uuuuuuuu
uTTyyTTu
uTTooTTu
uuuuuuuu
........''', hud_full='''
.rr.rr..
rprrrrr.
rrrrrrr.
.rrrrr..
..rrr...
...r....
........
........''', hud_empty='''
.ss.ss..
s..s..s.
s.....s.
.s...s..
..s.s...
...s....
........
........''', windh='''
........
........
........
wwwwww..
........
..cccc..
........
........''', windv='''
...w....
...w.c..
...w.c..
...w.c..
...w.c..
...w....
........
........''')
ENG_ORDER = ['puff', 'heart', 'gem', 'key', 'vessel', 'bell', 'shuri0', 'shuri1', 'orb0', 'orb1',
             'boulder0', 'boulder1', 'stash', 'hud_full', 'hud_empty', 'windh', 'windv']
ENGINE = PLAYER + SWORD + ['\n'.join(rows(ENG[n])) for n in ENG_ORDER]


# ================================================================ palettes
def make_palette(arts, first=None, n=16):
    """The colors the arts use, at most n (close ones are merged).
    first: a fixed entry 0. Returns (rgb list, letter -> index)."""
    count = {}
    for a in arts:
        for ch in a:
            if ch not in '.\n':
                count[ch] = count.get(ch, 0) + 1
    groups = [[c] for c in sorted(count, key=lambda c: -count[c])]
    room = n - (1 if first else 0)

    def dist(a, b):
        ca, cb = rgb(a[0]), rgb(b[0])
        d = 2 * (ca[0] - cb[0]) ** 2 + 4 * (ca[1] - cb[1]) ** 2 + 3 * (ca[2] - cb[2]) ** 2
        return d * min(sum(count[c] for c in a), sum(count[c] for c in b)) ** 0.5
    while len(groups) > room:
        i, j = min(((i, j) for i in range(len(groups)) for j in range(i + 1, len(groups))),
                   key=lambda p: dist(groups[p[0]], groups[p[1]]))
        groups[i] += groups.pop(j)
    pal = ([first] if first else []) + [rgb(g[0]) for g in groups]
    off = 1 if first else 0
    idx = {c: i + off for i, g in enumerate(groups) for c in g}
    return pal + [(0, 0, 0)] * (n - len(pal)), idx


def pack4(art, idx):
    """4 bits a pixel, left pixel in the high half; see-through = 0."""
    out = []
    for r in art.split():
        v = [0 if ch == '.' else idx[ch] for ch in r]
        out += [v[i] << 4 | v[i + 1] for i in range(0, len(v), 2)]
    return out


def split16(art):
    r = art.split()
    return ['\n'.join(l[x:x + 8] for l in r[y:y + 8]) for y in (0, 8) for x in (0, 8)]


def pal_bytes(pal):
    out = []
    for c in pal:
        v = rgb565(c)
        out += [v & 255, v >> 8]
    return out


if __name__ == '__main__':
    # a look at everything: shots/color_sheet.png
    from PIL import Image
    import stages
    Z = 5
    img = Image.new('RGB', (16 * 9 * Z, 184 * Z), (60, 60, 60))
    def put(art, x, y, bg=(110, 140, 100)):
        for j, l in enumerate(art.split()):
            for i, ch in enumerate(l):
                c = bg if ch == '.' else rgb(ch)
                for a in range(Z):
                    for b in range(Z):
                        img.putpixel((x * Z + i * Z + a, y * Z + j * Z + b), c)
    for n in range(1, 10):
        st = stages.load(n)
        for k, (c, a, f) in enumerate(st.tiles):
            put(tile_art(a, n), k * 9, (n - 1) * 9)
    for k, a in enumerate(ENGINE):
        put(a, k % 16 * 9, 84 + k // 16 * 9)
    k = 0
    for name in S:
        if len(S[name].split()) == 8:
            put(S[name], k % 16 * 9, 112 + k // 16 * 9)
            k += 1
    k = 0
    for name in S:
        if len(S[name].split()) == 16:
            put(S[name], k % 8 * 17, 131 + k // 8 * 17)
            k += 1
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shots', 'color_sheet.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)

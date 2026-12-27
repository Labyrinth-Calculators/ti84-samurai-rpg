"""Packs a stage description (tools/stageN.py) into the bytes of its AppVar.

A stage is drawn as one big ASCII map, w*12 columns by h*7 rows (rooms may
be separated by a space column and a blank line for readability). Letters
are tiles from the stage's tile list; these mark things standing on floor:
  @ start   1-4 enemy kinds   B boss (top-left of 16x16)   K gate key
  V heart vessel   $ gem stash   O boulder   h heart   g gem
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import *
from tiles import T as TILE_ART
from sprites import S as SPR

MAXSTAGE = 3072
SH_SIZE = 66
NENTS = 10

# tile flags
SOLID, CUT, SLOW, ICE, HURT, DOOR, SHRINE, SWITCH = 1, 2, 4, 8, 16, 32, 64, 128
CONV = SLOW | ICE
# enemy behaviours / flags
HOP, FLOAT, WALK, CHARGE, TURRET, TELE, DIVE = range(7)
ARMOR, FLY, SHOOT = 1, 2, 4
# boss patterns / flags
STALK, BCHARGE, BSHOOT, RING, HIDE, SUMMON, LEAP, WAIT = range(8)
B_STUN, B_TRAIL, B_FLY = 1, 2, 4

ENT_CHARS = {'1': 1, '2': 2, '3': 3, '4': 4, 'B': 5, 'K': 9, 'V': 10,
             'O': 14, '$': 15, 'h': 7, 'g': 8}
WIND = {'down': 0, 'up': 1, 'left': 2, 'right': 3}


def parse_map(spec):
    w, h = spec['w'], spec['h']
    raw = [l.rstrip() for l in spec['map'].strip('\n').splitlines()]
    raw = [l.replace(' ', '') for l in raw if l.strip()]
    assert len(raw) == h * 7, ('map rows', len(raw), h * 7)
    for l in raw:
        assert len(l) == w * 12, ('map cols', l, len(l))
    return raw


class Stage:
    MAGIC, MAXSTAGE = 'O', MAXSTAGE

    def __init__(self, spec):
        self.spec = spec
        self.w, self.h = spec['w'], spec['h']
        self.n = self.w * self.h
        tiles = list(spec['tiles'])
        assert len(tiles) <= 15
        while len(tiles) < 15:
            tiles.append(('\0%d' % len(tiles), 'blank', SOLID))
        tiles.append(('\0out', 'blank', SOLID))
        self.tiles = tiles
        self.char2tile = {c: i for i, (c, a, f) in enumerate(tiles)}
        for c in self.char2tile:
            assert c not in ENT_CHARS and c != '@', ('tile char is also a thing', c)
        self.flags = [f for (c, a, f) in tiles]
        raw = parse_map(spec)
        under = spec.get('under', {})
        self.rooms = []        # [room][y][x] tile index
        self.ents = []         # [room] -> [(type, x, y)]
        self.start = None
        self.boss_room = None
        for r in range(self.n):
            rx, ry = r % self.w, r // self.w
            grid, ents = [], []
            for y in range(7):
                row = []
                for x in range(12):
                    ch = raw[ry * 7 + y][rx * 12 + x]
                    if ch in ENT_CHARS or ch == '@':
                        if ch == '@':
                            assert self.start is None
                            self.start = (r, x, y)
                        else:
                            t = ENT_CHARS[ch]
                            ents.append((t, x, y))
                            if t == 5:
                                assert self.boss_room is None
                                self.boss_room = r
                        row.append(self.char2tile[under.get((r, x, y), under.get(ch, tiles[0][0]))])
                    else:
                        assert ch in self.char2tile, ('unknown map char', ch, r, x, y)
                        row.append(self.char2tile[ch])
                grid.append(row)
            assert len(ents) <= NENTS - 3, ('too many things in room', r)
            self.rooms.append(grid)
            self.ents.append(ents)
        assert self.start is not None, 'no start'
        assert self.boss_room is not None, 'no boss'
        self.check_edges()

    def passable(self, t):
        f = self.flags[t]
        return bool((not f & SOLID) or (f & DOOR))

    def check_edges(self):
        w, h = self.w, self.h
        for r in range(self.n):
            rx, ry = r % w, r // w
            g = self.rooms[r]
            for y in range(7):
                a = self.passable(g[y][11])
                if rx == w - 1:
                    assert not a, ('open east edge of stage', r, y)
                else:
                    b = self.passable(self.rooms[r + 1][y][0])
                    assert a == b, ('east/west exits do not match', r, r + 1, y)
                if rx == 0:
                    assert not self.passable(g[y][0]), ('open west edge of stage', r, y)
            for x in range(12):
                a = self.passable(g[6][x])
                if ry == h - 1:
                    assert not a, ('open south edge of stage', r, x)
                else:
                    b = self.passable(self.rooms[r + w][0][x])
                    assert a == b, ('south/north exits do not match', r, r + w, x)
                if ry == 0:
                    assert not self.passable(g[0][x]), ('open north edge of stage', r, x)

    def props(self, r):
        g = self.rooms[r]
        p = 0
        if any(self.passable(t) for t in g[0]): p |= 1
        if any(self.passable(t) for t in g[6]): p |= 2
        if any(self.passable(g[y][0]) for y in range(7)): p |= 4
        if any(self.passable(g[y][11]) for y in range(7)): p |= 8
        if r in self.spec.get('dark', ()): p |= 16
        wd = self.spec.get('wind', {})
        if r in wd:
            p |= 32 | (WIND[wd[r]] << 6)
        return p

    def art(self):
        """Bytes of the tiles, the enemies and the boss (black and white;
        tools/build_color.py has its own)."""
        sp = self.spec
        tg = []
        for (c, a, f) in self.tiles:
            art = TILE_ART.get(a, a) if a != 'blank' else '\n'.join(['........'] * 8)
            tg += tile_bytes(art)
        eg = []
        for e in sp['enemies']:
            eg += sprite_bytes(SPR.get(e['art'][0], e['art'][0]))
            eg += sprite_bytes(SPR.get(e['art'][1], e['art'][1]))
        eg += [0] * (128 - len(eg))
        b = sp['boss']
        return tg, eg, (sprite16_bytes(SPR.get(b['art'][0], b['art'][0])) +
                        sprite16_bytes(SPR.get(b['art'][1], b['art'][1])))

    def pack(self):
        sp = self.spec
        sec = []                       # (name, bytes)
        rooms = []
        for r in range(self.n):
            flat = [t for row in self.rooms[r] for t in row]
            rooms += [(flat[j] << 4) | flat[j + 1] for j in range(0, 84, 2)]
            rooms.append(self.props(r))
        sec.append(rooms)
        ents = []
        for r in range(self.n):
            ents.append(len(self.ents[r]))
            for (t, x, y) in self.ents[r]:
                ents += [t, x, y]
        sec.append(ents)
        en, b = sp['enemies'], sp['boss']
        assert len(en) <= 4
        tg, eg, bg = self.art()
        sec += [tg, self.flags, eg, bg]
        scr = list(b['scripts']) + [b['scripts'][-1]] * (3 - len(b['scripts']))
        for s in scr:
            bb = []
            for (p, v) in s:
                bb += [p, v]
            sec.append(bb + [0xFF])
        for k in ('name', 'intro', 'boss_text', 'clear'):
            sec.append(enc(sp[k], maxw=23 if k != 'name' else 22))
        # header
        hd = [0] * SH_SIZE
        hd[0] = ord(self.MAGIC)
        hd[1] = sp['num']
        hd[2], hd[3], hd[4] = self.w, self.h, self.n
        r, x, y = self.start
        hd[5], hd[6], hd[7] = r, x * 8, y * 8 + 8
        hd[8] = self.boss_room
        hd[9] = self.char2tile[sp['shut']]
        assert self.flags[hd[9]] & SOLID
        hd[10] = sp.get('pulse', 0)
        hd[11] = b['hp']
        hd[12] = b.get('ph2', 0)
        hd[13] = b.get('ph3', 0)
        hd[14] = b.get('flags', 0)
        hd[15] = b.get('summon', 1)
        hd[16] = b.get('spd', 1)
        stepx = min(22, 88 // self.w)
        stepy = min(15, 44 // self.h)
        bw, bh = stepx - 4, stepy - 4
        hd[17] = (96 - (self.w * stepx - 4)) // 2
        hd[18] = 10 + (44 - (self.h * stepy - 4)) // 2
        hd[19], hd[20], hd[21], hd[22] = stepx, stepy, bw, bh
        for i, e in enumerate(en):
            hd[24 + i * 4:28 + i * 4] = [e['beh'], e['hp'], e.get('spd', 0), e.get('flags', 0)]
        off = SH_SIZE
        offs = []
        body = []
        for s in sec:
            offs.append(off)
            body += s
            off += len(s)
        assert len(offs) == 13
        for i, o in enumerate(offs):
            hd[40 + i * 2] = o & 0xFF
            hd[41 + i * 2] = o >> 8
        data = bytes(hd + body)
        assert len(data) <= self.MAXSTAGE, ('stage too big', len(data))
        return data


def load(n, cls=Stage):
    mod = __import__('stage%d' % n)
    return cls(mod.SPEC)


if __name__ == '__main__':
    for n in range(1, 10):
        try:
            s = load(n)
        except ImportError:
            continue
        print('stage', n, len(s.pack()), 'bytes')

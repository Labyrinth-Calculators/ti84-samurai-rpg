#!/usr/bin/env python3
"""Autoplayer: plays a stage in the emulator from its start to the bell.

It reads the game's RAM (room tiles, entities, Jenkin) and the stage's own
description (tools/stageN.py), finds paths with a breadth-first search over
the whole stage (ice slides and conveyors included), fights whatever comes
close and follows a short route list per stage (keys, switches, boss).

  python3 tools/autoplay.py 3            play stage 3, report
  python3 tools/autoplay.py 3 --gif      also record build/stage3.gif
  python3 tools/autoplay.py 3 --honest   no health top-ups
  python3 tools/autoplay.py 3 --color    play the color version (also with --gif)
"""
import os, sys, collections, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emu import Calc
import stages
from stages import SOLID, CUT, SLOW, ICE, HURT, DOOR, SHRINE, SWITCH

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DIRS = {'down': (0, 1), 'up': (0, -1), 'left': (-1, 0), 'right': (1, 0)}
DIRN = ['down', 'up', 'left', 'right']
ES = 10


class Stuck(Exception):
    pass


class Cleared(Exception):
    pass


class Player:
    def __init__(self, n, honest=False, record=False, save=None, log=print,
                 color=False):
        self.n = n
        self.st = stages.load(n)
        self.honest = honest
        self.log = log
        if save is None:
            save = self.fresh_save(n)
        if color:
            from emu_color import ColorCalc
            self.c = ColorCalc(save=save + bytes(40 - len(save)))
        else:
            self.c = Calc(save=save)
        if record:
            self.c.recording = []
        self.limit = 7_500_000 if color else 3_000_000
        self.title_ticks = 3_000_000 if color else 800_000
        self.damage = 0
        self.deaths = 0
        self.frames = 0
        self.last_hp = None
        self.flags = self.st.flags
        self.mask = self.st.spec.get('pulse', 0)

    @staticmethod
    def fresh_save(n):
        """A save that starts stage n from its beginning (with the upgrades a
        player would have by then, roughly)."""
        g = bytearray(35)
        g[0] = 1
        g[1] = n
        g[2] = n - 1
        g[3] = min(9, 3 + (n - 1) * 2 // 3)
        gems = [0, 12, 30, 50, 75, 100, 130, 160, 190][n - 1]
        g[4], g[5] = gems & 255, gems >> 8
        ms = sum(1 for t in (15, 35, 60, 90, 125, 165, 210) if gems >= t)
        g[8] = ms
        g[6] = sum(1 for i, r in enumerate((0, 1, 2, 1, 3, 1, 4)) if i < ms and r in (0, 3))
        g[7] = sum(1 for i, r in enumerate((0, 1, 2, 1, 3, 1, 4)) if i < ms and r in (2, 4))
        g[9] = 0xFF
        return bytes(g)

    # ---------------------------------------------------------------- RAM
    def peek(self, name, off=0):
        return self.c.peek(name, off)

    def poke(self, name, v, off=0):
        self.c.m.memory[self.c.syms[name] + off] = v & 0xFF

    def pos(self):
        return self.peek('px'), self.peek('py')

    def room_xy(self):
        return self.peek('roomx'), self.peek('roomy')

    def gtile(self):
        px, py = self.pos()
        rx, ry = self.room_xy()
        return rx * 12 + (px + 4) // 8, ry * 7 + (py + 4 - 8) // 8

    def ents(self):
        base = self.c.syms['ents']
        mem = self.c.m.memory
        out = []
        for i in range(10):
            e = mem[base + i * ES: base + i * ES + ES]
            if e[0]:
                out.append(list(e))
        return out

    # ---------------------------------------------------------------- frames
    def frame(self, keys=()):
        self.handle_msgs()
        c = self.c
        c.run_frames(1, list(keys), limit=self.limit)
        self.frames += 1
        self.handle_msgs()
        hp = self.peek('php')
        if self.last_hp is not None and hp < self.last_hp:
            self.damage += self.last_hp - hp
        if not self.honest and hp < self.peek('gs_maxhp'):
            self.poke('php', self.peek('gs_maxhp'))
            hp = self.peek('gs_maxhp')
        self.last_hp = hp
        if self.peek('gs_bells') >= self.n or self.c.exited:
            raise Cleared()

    def handle_msgs(self):
        c = self.c
        n = 0
        while c.msgs:
            c.msgs = 0
            c.run_ticks(150_000)
            if c.recording is not None:
                for _ in range(40):
                    c.recording.append(bytes(c.lcd))
            if self.peek('php') == 0 or self.peek('in_game') == 0:
                pass
            c.press('2nd', hold=200_000, after=200_000)
            n += 1
            if n > 30:
                raise Stuck('message loop')

    # ---------------------------------------------------------------- map
    def static_tile(self, gx, gy):
        rx, ry = gx // 12, gy // 7
        if not (0 <= rx < self.st.w and 0 <= ry < self.st.h):
            return 15
        r = ry * self.st.w + rx
        cur = self.peek('roomidx')
        if r == cur:
            return self.peek('room', (gy % 7) * 12 + gx % 12)
        t = self.st.rooms[r][gy % 7][gx % 12]
        if self.peek('gs_switch'):
            t = {13: 14, 14: 13}.get(t, t)
        if self.peek('pulse_st'):
            t = {11: 12, 12: 11}.get(t, t)
        if self.flags[t] & DOOR and self.bit('gs_doorbits', r):
            t = 0
        return t

    def bit(self, name, i):
        return (self.peek(name, i // 8) >> (i % 8)) & 1

    def walkable(self, t, keys):
        f = self.flags[t]
        if t in (11, 12) and self.mask:
            o = 23 - t
            return not (self.flags[t] & SOLID and self.flags[o] & SOLID) and \
                not (self.flags[t] & HURT and self.flags[o] & HURT)
        if f & DOOR:
            return keys > 0
        if f & CUT:
            return True
        return not (f & (SOLID | HURT))

    def kind(self, t):
        f = self.flags[t]
        if t in (11, 12) and self.mask:
            return 'pulse'
        if (f & CONV_) == CONV_:
            return 'conv'
        if f & ICE:
            return 'ice'
        return 'floor'

    def bfs(self, goal_fn, start=None, avoid_ice=False):
        """Path over global tiles. Returns list of (gx, gy, how) steps."""
        keys = self.peek('gs_keys')
        start = start or self.gtile()
        W, H = self.st.w * 12, self.st.h * 7
        prev = {start: None}
        q = collections.deque([start])
        cache = {}

        def tile(x, y):
            k = (x, y)
            if k not in cache:
                cache[k] = self.static_tile(x, y)
            return cache[k]

        def ok(x, y):
            return 0 <= x < W and 0 <= y < H and self.walkable(tile(x, y), keys)

        while q:
            cur = q.popleft()
            if goal_fn(*cur):
                path = []
                while cur != start:
                    path.append(cur)
                    cur = prev[cur][0]
                return [(x, y, how) for (x, y), how in
                        zip(reversed(path), [prev[p][1] for p in reversed(path)])]
            x, y = cur
            k = self.kind(tile(x, y))
            dirs = DIRN
            if k == 'conv':
                dirs = [DIRN[tile(x, y) & 3]]
            for d in dirs:
                dx, dy = DIRS[d]
                nx, ny = x + dx, y + dy
                if not ok(nx, ny):
                    continue
                how = d
                if self.kind(tile(nx, ny)) == 'ice' and not self.flags[tile(nx, ny)] & CUT:
                    # slide until blocked or off the ice
                    while self.kind(tile(nx, ny)) == 'ice' and ok(nx + dx, ny + dy):
                        nx, ny = nx + dx, ny + dy
                    how = 'slide-' + d
                if (nx, ny) not in prev:
                    prev[(nx, ny)] = (cur, how)
                    q.append((nx, ny))
        return None

    # ---------------------------------------------------------------- moving
    def target_px(self, gx, gy):
        return (gx % 12) * 8, (gy % 7) * 8 + 8

    def step_to(self, gx, gy, how, maxf=400):
        """Walk from the current tile to the adjacent (or slide-end) tile."""
        d = how.split('-')[-1]
        dx, dy = DIRS[d]
        slide = how.startswith('slide')
        start_room = self.peek('roomidx')
        troom = (gy // 7) * self.st.w + gx // 12
        t0 = self.gtile()
        for i in range(maxf):
            cur = self.peek('roomidx')
            if cur != start_room and cur != troom:
                return False            # pushed somewhere else: plan again
            if not slide and self.gtile() not in (t0, (gx, gy)):
                return False
            if self.fight():
                continue
            cx, cy = self.gtile()
            if (cx, cy) == (gx, gy):
                if not slide and self.kind(self.static_tile(gx, gy)) not in ('ice',):
                    # centre on it
                    tx, ty = self.target_px(gx, gy)
                    px, py = self.pos()
                    if (px, py) == (tx, ty) or self.peek('roomidx') != start_room or i > 60:
                        return True
                    k = None
                    if px != tx and dx:
                        k = 'right' if tx > px else 'left'
                    elif py != ty and dy:
                        k = 'down' if ty > py else 'up'
                    elif px != tx:
                        k = 'right' if tx > px else 'left'
                    elif py != ty:
                        k = 'down' if ty > py else 'up'
                    self.frame([k] if k else [])
                    continue
                if self.peek('pslide') == 0:
                    return True
                self.frame()
                continue
            if self.peek('pslide') or self.peek('pknock'):
                self.frame()
                continue
            px, py = self.pos()
            # line up across the direction of travel first
            sx, sy = self.target_px(cx, cy)
            key = None
            slack = 1 if self.kind(self.static_tile(cx, cy)) == 'ice' else 0
            if dx and abs(py - sy) > slack:
                key = 'down' if sy > py else 'up'
            elif dy and abs(px - sx) > slack:
                key = 'right' if sx > px else 'left'
            else:
                key = d
                nt = self.static_tile(cx + dx, cy + dy)
                if self.flags[nt] & CUT and not self.flags[nt] & SWITCH and self.peek('pdir') == DIRN.index(d):
                    if self.peek('patk') == 0:
                        self.frame(['2nd'])
                    else:
                        self.frame()
                    continue
                if not self.pulse_ok(cx, cy, dx, dy):
                    self.frame()
                    continue
            self.frame([key])
        raise Stuck('step_to %s %s %s from %s' % (gx, gy, how, self.gtile()))

    def pulse_ok(self, cx, cy, dx, dy):
        if not self.mask:
            return True
        k = 0
        x, y = cx + dx, cy + dy
        while self.kind(self.static_tile(x, y)) == 'pulse':
            if self.flags[self.static_tile(x, y)] & (HURT | SOLID):
                return False
            k += 1
            x, y = x + dx, y + dy
        if k == 0:
            return True
        need = k * 8 + 14
        left = (self.mask + 1) - (self.peek('frame') & self.mask)
        return left > need

    def goto(self, goal, maxsteps=400):
        """goal: (room, tx, ty) or a function of global tile."""
        if isinstance(goal, tuple):
            r, tx, ty = goal
            gx = (r % self.st.w) * 12 + tx
            gy = (r // self.st.w) * 7 + ty
            fn = lambda x, y: (x, y) == (gx, gy)
        else:
            fn = goal
        for _ in range(maxsteps):
            if fn(*self.gtile()):
                # finish centring
                path = []
                return True
            path = self.bfs(fn)
            if path is None:
                raise Stuck('no path to %s from %s (room %d)' % (goal, self.gtile(), self.peek('roomidx')))
            sx, sy, how = path[0]
            self.step_to(sx, sy, how)
        raise Stuck('goto %s' % (goal,))

    def goto_adjacent(self, r, tx, ty):
        gx = (r % self.st.w) * 12 + tx
        gy = (r // self.st.w) * 7 + ty
        def fn(x, y):
            return abs(x - gx) + abs(y - gy) == 1
        self.goto(fn)
        cx, cy = self.gtile()
        tx_, ty_ = self.target_px(cx, cy)
        for _ in range(30):
            px, py = self.pos()
            if (px, py) == (tx_, ty_):
                break
            k = 'right' if tx_ > px else 'left' if tx_ < px else 'down' if ty_ > py else 'up'
            self.frame([k])
        return gx - cx, gy - cy

    def face(self, dx, dy):
        d = {(0, 1): 'down', (0, -1): 'up', (-1, 0): 'left', (1, 0): 'right'}[(dx, dy)]
        for _ in range(3):
            if self.peek('pdir') == DIRN.index(d):
                return d
            self.frame([d])
        return d

    def strike(self, r, tx, ty):
        """Swing at a switch tile."""
        dx, dy = self.goto_adjacent(r, tx, ty)
        before = self.peek('gs_switch'), self.peek('dark')
        self.face(dx, dy)
        for _ in range(6):
            while self.peek('patk'):
                self.frame()
            self.frame(['2nd'])
            for _ in range(14):
                self.frame()
            if (self.peek('gs_switch'), self.peek('dark')) != before:
                break
            for _ in range(20):
                self.frame()
        self.log('  switch now', self.peek('gs_switch'))

    def throw(self, r, tx, ty, d):
        self.goto((r, tx, ty))
        self.face(*DIRS[d])
        before = self.peek('gs_switch')
        for _ in range(4):
            self.frame(['alpha'])
            for _ in range(40):
                self.frame()
            if self.peek('gs_switch') != before:
                break
        self.log('  switch now', self.peek('gs_switch'))

    # ---------------------------------------------------------------- fighting
    def fight(self):
        """Swing at enemies that come close. True if a frame was spent."""
        if self.peek('pknock'):
            self.frame()
            return True
        px, py = self.pos()
        best = None
        for e in self.ents():
            t = e[0]
            if not (1 <= t <= 5) or e[8] & 0x80:
                continue
            if t == 5 and (self.peek('b_hide') or not self.peek('f_shut')):
                continue
            ex, ey = e[1], e[2]
            if t == 5:
                ex, ey = ex + 4, ey + 4
            ddx, ddy = ex - px, ey - py
            dist = max(abs(ddx), abs(ddy))
            if dist < 13 and (best is None or dist < best[0]):
                best = (dist, ddx, ddy)
        if best is None:
            return False
        _, ddx, ddy = best
        if abs(ddx) > abs(ddy):
            d = 'right' if ddx > 0 else 'left'
        else:
            d = 'down' if ddy > 0 else 'up'
        if self.peek('patk'):
            self.frame()
            return True
        if self.peek('pdir') != DIRN.index(d):
            self.frame([d])
            return True
        self.frame(['2nd'])
        return True

    def boss_fight(self, maxf=6000):
        st = self.st
        br = st.boss_room
        self.log('  boss fight')
        f0 = self.frames
        still, last = 0, None
        last_bh, hp_f = None, self.frames
        while not self.peek('gs_boss'):
            bh = self.boss_hp()
            if bh != last_bh or self.peek('b_hide'):
                last_bh, hp_f = bh, self.frames
            elif self.frames - hp_f > 200:
                still, hp_f = 99, self.frames   # no damage for a while: move round
            if still > 25:
                # blocked by a rock with the boss behind it: step around
                side = ['up', 'down'] if self.peek('pdir') in (2, 3) else ['left', 'right']
                k = side[(self.frames // 200) % 2]
                for _ in range(24 if still == 99 else 14):
                    self.frame([k])
                still = 0
                continue
            if self.frames - f0 > maxf:
                raise Stuck('boss fight too long, hp %d' % self.boss_hp())
            if self.peek('roomidx') != br:
                raise Stuck('left the boss room')
            boss = [e for e in self.ents() if e[0] == 5]
            if not boss or self.peek('b_hide'):
                self.dodge()
                continue
            b = boss[0]
            bx, by = b[1] + 4, b[2] + 4
            px, py = self.pos()
            ddx, ddy = bx - px, by - py
            dist = max(abs(ddx), abs(ddy))
            stun_only = st.spec['boss'].get('flags', 0) & 1
            stunned = self.peek('b_stun')
            if dist < 5 and self.peek('pinv') and (py >= 47 or py <= 17 or px <= 9 or px >= 79):
                self.dodge(away=(ddx, ddy))     # pinned under it: get out
                continue
            if stun_only and not stunned and dist < 20:
                self.dodge(away=(ddx, ddy))
                continue
            if abs(ddx) > abs(ddy):
                d = 'right' if ddx > 0 else 'left'
            else:
                d = 'down' if ddy > 0 else 'up'
            aligned = abs(ddx) < 5 or abs(ddy) < 5
            if dist <= 12:
                if self.peek('pdir') != DIRN.index(d):
                    self.frame([d])
                elif self.peek('patk') == 0:
                    self.frame(['2nd'])
                else:
                    self.frame()
            elif aligned and dist < 60 and self.peek('pdir') == DIRN.index(d) and (stunned or not stun_only):
                self.frame(['alpha'])
                self.frame([d])
            else:
                p0 = self.pos()
                self.frame([d])
                still = still + 1 if self.pos() == p0 else 0
        self.log('  boss beaten after %d frames' % (self.frames - f0))

    def boss_hp(self):
        b = [e for e in self.ents() if e[0] == 5]
        return b[0][5] if b else 0

    def dodge(self, away=None):
        px, py = self.pos()
        if away:
            ddx, ddy = away
            k = 'left' if ddx > 0 else 'right'
            if abs(ddy) > abs(ddx):
                k = 'up' if ddy > 0 else 'down'
            if (k == 'left' and px < 12) or (k == 'right' and px > 76):
                k = 'up' if py > 32 else 'down'
            if (k == 'up' and py < 20) or (k == 'down' and py > 44):
                k = 'left' if px > 48 else 'right'
            self.frame([k])
        else:
            self.frame()

    def collect_bell(self):
        for _ in range(600):
            if self.peek('f_seal') or self.peek('gs_stage') != self.n:
                return True
            bells = [e for e in self.ents() if e[0] == 11]
            if not bells:
                self.frame()
                continue
            b = bells[0]
            px, py = self.pos()
            k = None
            if px != b[1]:
                k = 'right' if b[1] > px else 'left'
            elif py != b[2]:
                k = 'down' if b[2] > py else 'up'
            self.frame([k] if k else [])
        raise Stuck('bell')

    # ---------------------------------------------------------------- run
    def start(self):
        c = self.c
        c.run_ticks(self.title_ticks)
        c.msgs = 0
        c.press('2nd')                  # PLAY: the save starts stage n
        self.frame()
        for _ in range(5):
            self.frame()
        assert self.peek('in_game') == 1, 'not in game'
        self.log('stage %d start room %d at %s' % (self.n, self.peek('roomidx'), self.pos()))

    def run_route(self, route):
        for step in route:
            op = step[0]
            self.log(' ', step, 'hp', self.peek('php'), 'frame', self.frames)
            if op == 'go':
                self.goto(step[1])
            elif op == 'switch':
                self.strike(*step[1])
            elif op == 'throw':
                self.throw(*step[1])
            elif op == 'boss':
                r = self.st.boss_room
                bx, by = [(x, y) for (t, x, y) in self.st.ents[r] if t == 5][0]
                try:
                    self.goto(lambda x, y: (y // 7) * self.st.w + x // 12 == r and 2 <= x % 12 <= 9 and 2 <= y % 7 <= 4)
                except Stuck:
                    if not self.peek('f_shut'):
                        raise
                for _ in range(20):
                    self.frame()
                self.boss_fight()
                self.collect_bell()
                for _ in range(100):
                    self.frame()
            elif op == 'wait':
                for _ in range(step[1]):
                    self.frame()
            else:
                raise ValueError(op)


CONV_ = SLOW | ICE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage', type=int)
    ap.add_argument('--gif', action='store_true')
    ap.add_argument('--honest', action='store_true')
    ap.add_argument('--color', action='store_true')
    a = ap.parse_args()
    mod = __import__('stage%d' % a.stage)
    p = Player(a.stage, honest=a.honest, record=a.gif, color=a.color)
    p.start()
    try:
        p.run_route(mod.ROUTE)
        ok = False
        print('route ended without the bell')
    except Cleared:
        ok = True
    except Stuck as ex:
        print('STUCK:', ex, 'room', p.peek('roomidx'), 'pos', p.pos())
        ok = False
    p.c.shot(os.path.join(ROOT, 'shots', '%s_stage%d_end.png' % ('color' if a.color else 'auto', a.stage)))
    print('stage %d: %s, %d frames (%.0f s), damage taken %d, bells %d, gems %d' % (
        a.stage, 'CLEARED' if ok else 'FAILED', p.frames, p.frames / 22, p.damage,
        p.peek('gs_bells'), p.peek('gs_gems') + 256 * p.peek('gs_gems', 1)))
    if a.gif and p.c.recording:
        import record
        name = 'color/stage%d.gif' if a.color else 'stage%d.gif'
        record.save_gif(p.c, os.path.join(ROOT, 'build', name % a.stage), scale=1 if a.color else 3)
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)

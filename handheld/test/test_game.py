#!/usr/bin/env python3
"""Plays whole stages on the handheld's emulator and on the calculator one
(tools/emu_color.py) at the same time, and compares the picture and the
game's memory after every frame.

  python3 handheld/test/test_game.py            all nine stages
  python3 handheld/test/test_game.py 1 9        only these
  python3 handheld/test/test_game.py --record 1 7 9
                                                also write the buttons pressed to
                                                handheld/bench/keys.h, for the speed test

Needs build/color/obj (python3 tools/build_color.py) and handheld/src/game_files.h
(python3 tools/build_handheld.py).
"""
import ctypes as ct, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from core import library, KEYFUNC, HERE
import emu_color
from autoplay import Player, Cleared, Stuck

BENCH = os.path.join(HERE, '..', 'bench')
BITS = dict(down=1, left=2, right=4, up=8, alpha=32, graph=64, mode=128, enter=256, clear=512)
BITS['2nd'] = 16


class Twin(emu_color.ColorCalc):
    """The calculator, with a handheld doing the same beside it."""

    def __init__(self, **k):
        super().__init__(**k)
        s = self.syms
        self.lib = library()
        self.h = self.lib.hh_new()
        self.keylog, self.checked, self.steps, self.worst, self.quiet = [], 0, 0, 0, 0
        self.cb = KEYFUNC(self.next_keys)
        self.lib.hh_keys(self.cb)
        self.first_save = save = self.save_bytes()
        self.lib.hh_start(self.h, save, self.seed)
        self.ram = np.ctypeslib.as_array(self.lib.hh_ram(self.h), (0x8000,))
        self.screen = np.ctypeslib.as_array(self.lib.hh_screen(self.h), (240, 320))
        self.d0 = np.ctypeslib.as_array(self.lib.hh_dirty0(self.h), (30,))
        self.d1 = np.ctypeslib.as_array(self.lib.hh_dirty1(self.h), (30,))
        self.panel = self.screen.copy()             # what the firmware will have sent to the LCD
        self.stops = (ct.c_uint16 * 2)(s['lcd_copy'], 0x0100)
        # the first random seed comes from a register that counts instructions: make it the same
        self.m.r = self.seed
        self.seeded = False
        self.all_keys = []

    def inp(self, port):
        v = super().inp(port)
        if port & 0xFF == 1:
            self.keylog.append(sum(BITS[k] for k in self.pressed))
        return v

    def next_keys(self):
        self.key_at += 1
        if self.key_at > len(self.keylog):
            self.over = True
            return 0
        return self.keylog[self.key_at - 1]

    def _step(self):
        before = self.frames
        super()._step()
        if self.frames != before or self.exited:
            self.follow()

    def follow(self):
        """Bring the handheld to the same frame and compare."""
        s = self.syms
        self.key_at, self.over = 0, False
        n = self.lib.hh_until(self.h, self.stops, 2, 50_000_000)
        assert not self.lib.hh_bad(self.h), 'handheld stopped at %04X: %06X' % (
            self.lib.hh_pc(self.h), self.lib.hh_bad(self.h))
        assert n or self.exited, 'handheld got lost at %04X' % self.lib.hh_pc(self.h)
        if not self.seeded:
            for i in range(2):              # first frame of the title: nothing random was used yet
                self.m.memory[s['rng'] + i] = int(self.ram[s['rng'] + i - 0x8000])
            self.seeded = True
        assert not self.over and self.key_at == len(self.keylog), 'frame %d: keypad read %d times, not %d' % (
            self.frames, self.key_at, len(self.keylog))
        self.all_keys += self.keylog
        self.keylog.clear()
        if self.data:                               # the last box drawn: this machine still holds it back
            self.flush()
        for b in range(30):
            if self.d0[b] <= self.d1[b]:
                y, x = slice(b * 8, b * 8 + 8), slice(self.d0[b], self.d1[b] + 1)
                self.panel[y, x] = self.screen[y, x]
        self.lib.hh_drawn_reset(self.h)
        self.steps += n
        if n > self.worst:
            self.worst = n
        assert (self.screen == self.vram).all(), 'frame %d: different picture' % self.frames
        assert (self.panel == self.screen).all(), 'frame %d: drawn but not sent to the LCD' % self.frames
        mem = np.frombuffer(bytes(self.m.memory[0x8000:0x10000]), np.uint8)
        top = self.ram_ptr
        for a, z in ((s['PAL'], s['PAL'] + 256), (s['VARS'], s['VARS'] + 768), (s['DRAWCODE'], s['DRAWCODE'] + 768),
                     (s['OVL'], s['OVL'] + 531), (0xA609, top)):
            x, y = mem[a - 0x8000:z - 0x8000], self.ram[a - 0x8000:z - 0x8000]
            bad = np.nonzero(x != y)[0]
            assert not len(bad), 'frame %d: memory differs at %s' % (self.frames, [hex(a + int(i)) for i in bad[:8]])
        self.checked += 1

    def poke(self, addr, v):
        self.m.memory[addr] = v
        self.ram[addr - 0x8000] = v


class TwinPlayer(Player):
    def poke(self, name, v, off=0):
        self.c.poke(self.c.syms[name] + off, v & 0xFF)


def record(stages):
    '''Games without health top-ups, as button lists the speed test can repeat.'''
    out = '// Made by handheld/test/test_game.py --record; do not edit.\n#pragma once\n#include <stdint.h>\n\n'
    out += '// {times the keypad is read, buttons held}\n'
    names = []
    for n in stages:
        c, how = game(n, 0x55, honest=True)
        runs = []
        for k in c.all_keys:
            if runs and runs[-1][1] == k and runs[-1][0] < 65535:
                runs[-1][0] += 1
            else:
                runs.append([1, k])
        print('stage %d: %s, %d frames, %d button changes' % (n, how, c.checked, len(runs)))
        text = ['{%d,%d}' % tuple(r) for r in runs]
        out += 'static const uint16_t keys_%d[][2] = {\n%s\n};\n' % (
            n, ',\n'.join('  ' + ','.join(text[i:i + 12]) for i in range(0, len(text), 12)))
        names.append('  {%d, 0x55, {%s}, keys_%d, sizeof keys_%d / 4},' % (n, ','.join(map(str, c.first_save)), n, n))
    out += 'struct Game { int stage; uint8_t seed, save[40]; const uint16_t (*keys)[2]; unsigned n; };\n'
    out += 'static const Game games[] = {\n%s\n};\n' % '\n'.join(names)
    os.makedirs(BENCH, exist_ok=True)
    open(os.path.join(BENCH, 'keys.h'), 'w').write(out)


def play(n):
    # the scripted player isn't clever: with bad luck it walks into a wall for
    # ever. Other random numbers, another try
    for seed in (0x55, 0x2B, 0x13):
        out = play_seed(n, seed)
        if out[1] is not None:
            break
    return n, bool(out[1]), out[2]


def game(n, seed, honest=False):
    """One run of a stage: the machines and how it ended (None = with the bell)."""
    Twin.seed = seed
    emu_color.ColorCalc, keep = Twin, emu_color.ColorCalc
    try:
        p = TwinPlayer(n, honest=honest, log=lambda *a: None, color=True)
    finally:
        emu_color.ColorCalc = keep
    try:
        p.start()
        p.run_route(__import__('stage%d' % n).ROUTE)
        return p.c, 'the route ended without the bell'
    except Cleared:
        return p.c, None
    except Stuck as ex:
        return p.c, 'the scripted player got stuck (%s)' % ex


def play_seed(n, seed):
    t = time.time()
    c, how = game(n, seed)
    if how:                     # both machines agreed until then
        return n, None, '%s after %d equal frames' % (how, c.checked)
    for _ in range(6):                      # the clear text, the save, the next stage or the ending
        c.msgs = 0
        c.run_ticks(1_500_000)
        c.press('2nd')
    save = bytes(c.lib.hh_save(c.h)[:40])
    assert save == c.save_bytes() and save[1] == n + 1, 'save differs'
    return n, True, '%d frames the same, %.0f instructions a frame, %d in the longest (%.0f s)' % (
        c.checked, c.steps / c.checked, c.worst, time.time() - t)


if __name__ == '__main__':
    if '--record' in sys.argv:
        record([int(a) for a in sys.argv[1:] if a != '--record'])
        sys.exit()
    todo = [int(a) for a in sys.argv[1:]] or list(range(1, 10))
    ok = True
    with ProcessPoolExecutor(4) as pool:
        for n, good, what in pool.map(play, todo):
            print('stage %d %s: %s' % (n, 'OK' if good else 'FAILED', what), flush=True)
            ok &= good
    sys.exit(0 if ok else 1)

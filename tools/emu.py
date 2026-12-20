#!/usr/bin/env python3
"""Tiny TI-83+/84+ test harness: Z80 core + LCD (ports 10h/11h) + keypad (port 01h).

Runs build/ONIBLADE.bin with a scripted key sequence and saves LCD screenshots.
It has no ROM: the two OS calls the game makes on exit (rst 28h) are stubbed.
"""
import os, re, sys
import z80
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
KEYS = {  # name: (group mask, bit)
    'down': (0xFE, 0), 'left': (0xFE, 1), 'right': (0xFE, 2), 'up': (0xFE, 3),
    '2nd': (0xBF, 5), 'graph': (0xBF, 0), 'enter': (0xFD, 0), 'mode': (0xBF, 6), 'alpha': (0xDF, 7), 'clear': (0xFD, 6),
}


def load_syms():
    syms = {}
    for l in open(os.path.join(ROOT, 'build', 'ONIBLADE.sym')):
        m = re.match(r'(\S+)\s+EQU\s+0?([0-9A-Fa-f]+)H', l)
        if m:
            syms[m.group(1)] = int(m.group(2), 16)
    return syms


class Calc:
    def __init__(self):
        self.m = z80.Z80Machine()
        self.syms = load_syms()
        self.lcd = bytearray(12 * 64)
        self.row = 0
        self.col = 0
        self.mask = 0xFF
        self.pressed = set()
        self.frames = 0
        self.writes = 0
        m = self.m
        prog = open(os.path.join(ROOT, 'build', 'ONIBLADE.bin'), 'rb').read()
        m.set_memory_block(0x9D93, prog)
        m.set_memory_block(0x0028, bytes([0xE3, 0x23, 0x23, 0xE3, 0xC9]))  # bcall stub
        m.set_memory_block(0x0100, bytes([0x76]))                          # exit trap
        m.sp = 0xFFF0
        m.set_memory_block(0xFFF0, bytes([0x00, 0x01]))                    # ret -> 0100h
        m.sp = 0xFFF0
        m.iy = 0x89F0
        m.pc = 0x9D95
        m.set_input_callback(self.inp)
        m.set_output_callback(self.out)
        m.set_breakpoint(self.syms['lcd_copy'])
        m.set_breakpoint(0x0100)
        m.set_breakpoint(self.syms['msg_screen'])
        self.msgs = 0
        self.exited = False
        self.recording = None
        self.frame_ticks = []
        self.total = 0

    def inp(self, port):
        port &= 0xFF
        if port == 0x01:
            v = 0xFF
            for k in self.pressed:
                g, b = KEYS[k]
                if (~self.mask) & (~g) & 0xFF:
                    v &= ~(1 << b)
            return v & 0xFF
        if port == 0x10:
            return 0x00
        return 0xFF

    def out(self, port, val):
        port &= 0xFF
        if port == 0x01:
            self.mask = val
        elif port == 0x10:
            if 0x20 <= val <= 0x2B:
                self.col = val - 0x20
            elif 0x80 <= val <= 0xBF:
                self.row = val - 0x80
        elif port == 0x11:
            self.lcd[self.row * 12 + self.col] = val
            self.row = (self.row + 1) & 63
            self.writes += 1

    def _step(self):
        ev = self.m.run()
        if self.m.pc == 0x0100:
            self.exited = True
        elif ev & self.m._BREAKPOINT_HIT or self.m.pc in (self.syms['msg_screen'], self.syms['lcd_copy']):
            # also catches a stop for another event right on a breakpoint address
            if self.m.pc == self.syms['msg_screen']:
                self.msgs += 1
            if self.m.pc == self.syms['lcd_copy']:
                self.frames += 1
                if self.recording is not None:
                    self.recording.append(bytes(self.lcd))
                self.frame_ticks.append(self.total - self.m.ticks_to_stop)
            self.m.step_over_breakpoint()

    def run_ticks(self, n, keys=()):
        self.pressed = set(keys)
        self.m.ticks_to_stop = n
        self.total = n
        while self.m.ticks_to_stop > 0 and not self.exited:
            self._step()

    def run_frames(self, n, keys=(), limit=40_000_000):
        """Run until n more screen updates happened, holding the given keys."""
        self.pressed = set(keys)
        target = self.frames + n
        self.m.ticks_to_stop = limit
        self.total = limit
        while self.frames < target and not self.exited:
            if self.msgs:
                return
            if self.m.ticks_to_stop <= 0:
                # no screen update for a long time: the game is waiting on a
                # message screen (a missed breakpoint); report it as one
                self.msgs += 1
                return
                raise RuntimeError('no frame within limit, pc=%04X' % self.m.pc)
            self._step()

    def press(self, key, hold=300_000, after=300_000):
        self.run_ticks(hold, [key])
        self.run_ticks(after)

    def peek(self, name, off=0):
        return self.m.memory[self.syms[name] + off] if isinstance(name, str) else self.m.memory[name + off]

    def image(self, lcd=None, scale=4):
        lcd = self.lcd if lcd is None else lcd
        img = Image.new('L', (96, 64), 255)
        px = img.load()
        for y in range(64):
            for bx in range(12):
                v = lcd[y * 12 + bx]
                for k in range(8):
                    if v & (0x80 >> k):
                        px[bx * 8 + k, y] = 30
        return img.resize((96 * scale, 64 * scale), Image.NEAREST)

    def shot(self, path, scale=4):
        img = Image.new('L', (96, 64), 255)
        px = img.load()
        for y in range(64):
            for bx in range(12):
                v = self.lcd[y * 12 + bx]
                for k in range(8):
                    if v & (0x80 >> k):
                        px[bx * 8 + k, y] = 30
        img = img.resize((96 * scale, 64 * scale), Image.NEAREST)
        bg = Image.new('L', (96 * scale + 16, 64 * scale + 16), 170)
        bg.paste(img, (8, 8))
        bg.save(path)

#!/usr/bin/env python3
"""Tiny TI-83+/84+ test harness: Z80 core + LCD (ports 10h/11h) + keypad (port 01h).

Runs build/ONIBLADE.bin with a scripted key sequence and saves LCD screenshots.
It has no ROM. The OS calls the game makes (rst 28h) are done here in Python:
finding, making and deleting AppVars, with the stage AppVars either in RAM
or "archived" in a fake Flash that the game reads through port 6.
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


OP1 = 0x8478


class Calc:
    OP1 = OP1

    def __init__(self, save=None, archived=True, stages=range(1, 10), data=True):
        self.m = z80.Z80Machine()
        self.vars = {}           # name -> dict(addr | page/faddr, size)
        self.ram_ptr = 0xD000
        self.flash = {}
        self.page = 0
        self.bcalls = []
        self.syms = load_syms()
        self.home = []           # text the game left on the home screen
        self._make_vars(save, archived, stages, data)
        self.lcd = bytearray(12 * 64)
        self.row = 0
        self.col = 0
        self.mask = 0xFF
        self.pressed = set()
        self.frames = 0
        self.writes = 0
        m = self.m
        # Asm( copies only the program (the part before the split) to $9D95;
        # what lies behind it is junk until the game copies ONIDATA there
        prog = open(os.path.join(ROOT, 'build', 'ONIBLADE.bin'), 'rb').read()
        split = self.syms['SPLIT']
        m.set_memory_block(0x9D93, prog[:2 + split] + bytes([0xFF]) * (len(prog) - 2 - split))
        m.set_memory_block(0x89EC, (split + 2).to_bytes(2, 'little'))     # asm_prgm_size
        m.set_breakpoint(0x0028)                                           # bcalls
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

    # ---- fake OS: variables
    def _alloc(self, name, data):
        addr = self.ram_ptr
        self.m.set_memory_block(addr, len(data).to_bytes(2, 'little') + bytes(data))
        self.ram_ptr += len(data) + 2
        self.vars[name] = dict(addr=addr, size=len(data))
        return addr

    def _make_vars(self, save, archived, stages, with_data=True):
        if save is not None:
            self._alloc('ONISAVE', save)
        page, off = 0x08, 0x3F00          # first entry crosses a page boundary
        flat = bytearray()
        files = [('ONIDATA', 'ONIDATA.bin')] if with_data else []
        files += [('ONIST%d' % n, 'ONIST%d.bin' % n) for n in stages]
        for name, fn in files:
            f = os.path.join(ROOT, 'build', fn)
            if not os.path.exists(f):
                continue
            data = open(f, 'rb').read()
            if not archived:
                self._alloc(name, data)
                continue
            pos = off + len(flat)
            pg, ad = page + pos // 0x4000, 0x4000 + pos % 0x4000
            body = len(data).to_bytes(2, 'little') + data
            ent = bytes([0xFC]) + (len(body) + 7 + len(name)).to_bytes(2, 'little') + bytes(
                [0x15, 0, 0, 0, 0, 0, len(name)]) + name.encode() + body
            flat += ent
            self.vars[name] = dict(page=pg, faddr=ad, size=len(data))
        for i in range(0, len(flat)):
            pos = off + i
            pg = page + pos // 0x4000
            self.flash.setdefault(pg, bytearray(0x4000))[pos % 0x4000] = flat[i]

    def save_bytes(self):
        v = self.vars.get('ONISAVE')
        if not v:
            return None
        return bytes(self.m.memory[v['addr'] + 2:v['addr'] + 2 + v['size']])

    def _op1_name(self):
        mem = self.m.memory
        out = ''
        for i in range(8):
            c = mem[self.OP1 + 1 + i]
            if c == 0:
                break
            out += chr(c)
        return out

    def _set_carry(self, on):
        self.m.f = (self.m.f | 1) if on else (self.m.f & 0xFE)

    def _bcall(self):
        m = self.m
        sp = m.sp
        ret = m.memory[sp] | (m.memory[sp + 1] << 8)
        bid = m.memory[ret] | (m.memory[ret + 1] << 8)
        m.sp = sp + 2
        m.pc = (ret + 2) & 0xFFFF
        self.bcalls.append(bid)
        if bid == 0x42F1:                       # _ChkFindSym
            v = self.vars.get(self._op1_name())
            if v is None:
                self._set_carry(True)
                return
            m.hl = 0xFE00
            if 'addr' in v:
                m.de = v['addr']
                m.b = 0
            else:
                m.de = v['faddr']
                m.b = v['page']
            self._set_carry(False)
        elif bid == 0x4E6A:                     # _CreateAppVar
            name = self._op1_name()
            assert name not in self.vars, name
            m.de = self._alloc(name, bytes(m.hl))
            m.hl = 0xFE00
        elif bid == 0x4FC6:                     # _DelVarArc
            for k, v in list(self.vars.items()):
                if v.get('addr') == m.de:
                    del self.vars[k]
        elif bid == 0x42E5:                     # _MemChk
            m.hl = 0xF000 - self.ram_ptr
        elif bid == 0x42F7:                     # _InsertMem: must be right behind the program
            size = m.memory[0x89EC] | (m.memory[0x89ED] << 8)
            assert m.de == 0x9D95 + size, ('InsertMem at %04X, program ends %04X' % (m.de, 0x9D95 + size))
            self.inserted = m.hl
        elif bid == 0x450A:                     # _PutS
            a, t = m.hl, ''
            while m.memory[a]:
                t += chr(m.memory[a])
                a += 1
            self.home.append(t)
        # _GrBufClr, _ClrLCDFull, _HomeUp: nothing to do

    def inp(self, port):
        port &= 0xFF
        if port == 0x06:
            return self.page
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
        if port == 0x06:
            self.page = val
            self.m.set_memory_block(0x4000, bytes(self.flash.get(val, bytearray(0x4000))))
            return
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
        if self.m.pc == 0x0028:
            self._bcall()
            return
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

    def boxed(self, lcd):
        """Is this screen a message in its frame?"""
        return all(v == 0xFF for v in lcd[:12])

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

#!/usr/bin/env python3
"""Test harness for the color version: like tools/emu.py, but a TI-84 Plus C
Silver Edition: its OS calls and addresses, 256 Flash pages (ports 6 and
0Eh), crystal timer 1, a 15 MHz clock and the ILI9335 color LCD behind
ports 10h and 11h. There is no ROM; the OS calls are done in Python.
"""
import os, re
import numpy as np
import z80
from PIL import Image
from emu import Calc, KEYS, ROOT

OBJ = os.path.join(ROOT, 'build', 'color', 'obj')
HZ = 15_000_000
LCD_WAIT = 3                # extra T-states per LCD access (port 2Ah = 0Fh)
USERMEM = 0xA60B

# OS calls of the 84+C SE -> their numbers on the 84+, which Calc knows
BCALLS = {0x42E8: 0x42F1, 0x4E4F: 0x4E6A, 0x4FAB: 0x4FC6, 0x42DC: 0x42E5, 0x4501: 0x450A,
          0x4525: 0x452E, 0x453D: 0x4546, 0x454F: 0x4558, 0x54F4: 0x10001, 0x4A0B: 0x10002}


class ColorCalc(Calc):
    OP1 = 0x84AE

    def __init__(self, save=None, archived=True, stages=range(1, 10), data=True):
        self.m = m = z80.Z80Machine()
        self.syms = {}
        for l in open(os.path.join(OBJ, 'color.sym')):
            mm = re.match(r'(\S+)\s+EQU\s+0?([0-9A-Fa-f]+)H', l)
            if mm:
                self.syms[mm.group(1)] = int(mm.group(2), 16)
        prog = open(os.path.join(OBJ, 'ONICOLOR.bin'), 'rb').read()
        self.vars, self.flash, self.bcalls, self.home = {}, {}, [], []
        self.port6, self.port0e = 0, 0
        self.save_name = 'ONICSAVE'
        # user RAM: the running copy, then the program itself
        self.ram_ptr = USERMEM + 2 * len(prog) + 20
        self.ram_top = 0xFD9E - 600
        self._make_vars(save, archived, stages, data)
        self.vram = np.zeros((240, 320), np.uint16)
        self.regs = {0x03: 0x1038, 0x50: 0, 0x51: 239, 0x52: 0, 0x53: 319, 0x20: 0, 0x21: 0}
        self.reg, self.data = 0, bytearray()
        self.mask, self.pressed = 0xFF, set()
        self.frames = self.msgs = self.writes = self.waits = 0
        self.exited, self.recording = False, None
        self.frame_ticks, self.total = [], 0
        self.timer = None
        for a in range(0x8000, 0x10000, 256):       # nothing may count on zeros
            m.set_memory_block(a, bytes([0xA5]) * 256)
        for v in self.vars.values():
            if 'addr' in v:
                m.set_memory_block(v['addr'], v['blob'])
        m.set_memory_block(USERMEM - 2, prog)
        m.set_memory_block(0x0100, bytes([0x76]))
        m.sp = 0xFFF0
        m.set_memory_block(0xFFF0, bytes([0x00, 0x01]))
        m.iy = 0x8B26
        m.pc = USERMEM
        m.set_input_callback(self.inp)
        m.set_output_callback(self.out)
        m.set_breakpoint(0x0028)
        m.set_breakpoint(0x0100)
        m.set_breakpoint(self.syms['lcd_copy'])
        m.set_breakpoint(self.syms['msg_screen'])

    def _make_vars(self, save, archived, stages, with_data=True):
        if save is not None:
            self._alloc(self.save_name, save)
        base = 0x7F * 0x4000 + 0x3000       # ONICDATA crosses into page 80h
        flat = bytearray()
        for name in (['ONICDATA'] if with_data else []) + ['ONICST%d' % n for n in stages]:
            data = open(os.path.join(OBJ, name + '.bin'), 'rb').read()
            if not archived:
                self._alloc(name, data)
                continue
            pos = base + len(flat)
            body = len(data).to_bytes(2, 'little') + data
            flat += bytes([0xFC]) + (len(body) + 7 + len(name)).to_bytes(2, 'little') + bytes(
                [0x15, 0, 0, 0, 0, 0, len(name)]) + name.encode() + body
            self.vars[name] = dict(page=pos >> 14, faddr=0x4000 + (pos & 0x3FFF), size=len(data))
        for i, v in enumerate(flat):
            self.flash.setdefault((base + i) >> 14, bytearray(0x4000))[(base + i) & 0x3FFF] = v

    def _alloc(self, name, data):
        a = super()._alloc(name, data)
        assert self.ram_ptr < self.ram_top, 'out of RAM'
        self.vars[name]['blob'] = len(data).to_bytes(2, 'little') + bytes(data)
        return a

    def save_bytes(self):
        v = self.vars.get(self.save_name)
        return bytes(self.m.memory[v['addr'] + 2:v['addr'] + 2 + v['size']]) if v else None

    def _bcall(self):
        m = self.m
        ret = m.memory[m.sp] | m.memory[m.sp + 1] << 8
        bid = m.memory[ret] | m.memory[ret + 1] << 8
        assert bid in BCALLS, 'unknown OS call %04X from %04X' % (bid, ret)
        assert m.iy == 0x8B26, 'iy is not the flags'
        if bid == 0x42DC:                           # _MemChk
            m.sp += 2
            m.pc = ret + 2
            m.hl = self.ram_top - self.ram_ptr
            self.bcalls.append(bid)
            return
        old = BCALLS[bid]
        if old > 0xFFFF:
            m.sp += 2
            m.pc = ret + 2
        else:
            m.memory[ret], m.memory[ret + 1] = old & 255, old >> 8
            super()._bcall()
            m.memory[ret], m.memory[ret + 1] = bid & 255, bid >> 8

    def now(self):
        """T-states since the start of this run() call, LCD waits included."""
        return self.base_ticks + self.total - self.m.ticks_to_stop + self.waits

    base_ticks = 0

    def run_ticks(self, n, keys=()):
        n = n * 5 // 2                              # callers think in 6 MHz
        super().run_ticks(n, keys)
        self.base_ticks += n - self.m.ticks_to_stop

    def run_frames(self, n, keys=(), limit=40_000_000):
        super().run_frames(n, keys, limit)
        self.base_ticks += limit - self.m.ticks_to_stop
        self.total = self.m.ticks_to_stop

    def inp(self, port):
        port &= 0xFF
        if port == 0x06:
            return self.port6
        if port == 0x0E:
            return self.port0e
        if port == 0x04:
            return 32 if self.timer is not None and self.now() >= self.timer else 0
        assert port == 0x01, 'port %02X read' % port
        return super().inp(port)

    def out(self, port, val):
        port &= 0xFF
        if port == 0x11:
            self.waits += LCD_WAIT
            self.data.append(val)
        elif port == 0x10:
            self.waits += LCD_WAIT
            if self.data:
                self.flush()
            self.reg = val
        elif port in (0x06, 0x0E):
            if port == 0x06:
                self.port6 = val
            else:
                self.port0e = val
            page = (self.port6 & 0x7F) | (self.port0e & 1) << 7
            self.m.set_memory_block(0x4000, bytes(self.flash.get(page, bytearray(0x4000))))
        elif port == 0x01:
            self.mask = val
        elif port == 0x30:
            self.freq = val
            self.timer = None
        elif port == 0x31:
            pass
        elif port == 0x32:
            assert self.freq == 0x41
            self.timer = self.now() + val * 33 * HZ // 32768
        else:
            assert port == 0x20 and val == 1, 'port %02X written' % port

    def flush(self):
        d, self.data = self.data, bytearray()
        assert len(d) % 2 == 0, 'half a pixel or register'
        if self.reg != 0x22:
            assert len(d) == 2 and self.reg in self.regs, (hex(self.reg), len(d))
            self.regs[self.reg] = d[0] << 8 | d[1]
            return
        r = self.regs
        y0, y1, x0, x1 = r[0x50], r[0x51], r[0x52], r[0x53]
        assert 0 <= y0 <= y1 < 240 and 0 <= x0 <= x1 < 320 and r[0x03] == 0x1038, r
        assert (r[0x20], r[0x21]) == (y0, x0), 'cursor not at the corner'
        px = np.frombuffer(bytes(d), '>u2')
        w, h = x1 - x0 + 1, y1 - y0 + 1
        assert len(px) == w * h, ('window %dx%d got %d pixels' % (w, h, len(px)))
        self.vram[y0:y1 + 1, x0:x1 + 1] = px.reshape(h, w)
        self.writes += 1

    @property
    def lcd(self):
        return self.vram.tobytes()

    def boxed(self, lcd):
        """Is this screen a message in its gold frame?"""
        return bool((np.frombuffer(lcd, np.uint16).reshape(240, 320)[24, 16:304] == 0xFE27).all())

    def image(self, lcd=None, scale=1):
        v = self.vram if lcd is None else np.frombuffer(lcd, np.uint16).reshape(240, 320)
        r, g, b = v >> 11, v >> 5 & 63, v & 31
        img = Image.fromarray(np.dstack([r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2]).astype(np.uint8))
        return img if scale == 1 else img.resize((320 * scale, 240 * scale), Image.NEAREST)

    def shot(self, path, scale=2):
        self.image(scale=scale).save(path)

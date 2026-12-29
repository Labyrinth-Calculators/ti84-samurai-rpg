#!/usr/bin/env python3
"""Every instruction the handheld's Z80 knows, on random registers and memory,
against the `z80` Python package. Needs pip install z80.

  python3 handheld/test/test_z80.py [tries per instruction]
"""
import ctypes as ct, random, sys
import z80
from core import library

NAMES = ['af', 'bc', 'de', 'hl', 'ix', 'iy', 'alt_af', 'alt_bc', 'alt_de', 'alt_hl', 'sp', 'pc']
FLAGS = 0xD7            # the two flag bits without a meaning are not compared


class Regs(ct.Structure):
    _fields_ = [(n, ct.c_uint16) for n in NAMES] + [('bad', ct.c_uint32)]


def instructions():
    skip = {0x76, 0xCB, 0xDD, 0xED, 0xFD, 0xEF, 0xD3, 0xDB, 0xF3, 0xFB}      # halt, I/O, OS calls, prefixes
    skip |= {0xC7 + 8 * i for i in range(8)}                                # RST: only 28h is used
    yield from ([op] for op in range(256) if op not in skip)
    yield from ([0xCB, op] for op in range(256) if (op & 0xF8) != 0x30)
    for op in (0x42, 0x52, 0x62, 0x72, 0x4A, 0x5A, 0x6A, 0x7A, 0x43, 0x53, 0x63, 0x73, 0x4B, 0x5B, 0x6B, 0x7B, 0x44,
               0xA0, 0xA8, 0xA1, 0xA9, 0xB0, 0xB8, 0xB1, 0xB9):
        yield [0xED, op]
    ix = [0x09, 0x19, 0x29, 0x39, 0x21, 0x22, 0x2A, 0x23, 0x2B, 0xE1, 0xE5, 0xE3, 0xE9, 0xF9, 0x34, 0x35, 0x36]
    ix += [op for op in range(0x46, 0x7F, 8) if op != 0x76] + [op for op in range(0x70, 0x78) if op != 0x76]
    ix += list(range(0x86, 0xC0, 8))
    for p in (0xDD, 0xFD):
        yield from ([p, op] for op in ix)
        yield from ([p, 0xCB, None, op] for op in range(6, 256, 8) if op != 0x36)


def main():
    tries = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rnd = random.Random(9)
    lib = library()
    c = lib.hh_new()
    ram = lib.hh_ram(c)
    m = z80.Z80Machine()
    count = 0
    for code in instructions():
        repeat = code[0] == 0xED and code[1] >= 0xB0
        for _ in range(tries):
            blob = bytes(rnd.choices(range(256), k=0x8000))[:0x8000] if count % 500 == 0 else None
            if blob:
                ct.memmove(ram, blob, 0x8000)
                m.set_memory_block(0x8000, blob)
            r = Regs()
            for n in NAMES:
                setattr(r, n, rnd.choice([rnd.randrange(0x9000, 0xF000), rnd.randrange(0x9000, 0xF000),
                                          rnd.choice([0x8000 + 0x1000, 0xEFFF, 0xA0FF, 0xA100])]))
            r.af = rnd.randrange(65536)
            r.alt_af = rnd.randrange(65536)
            if rnd.random() < .3:
                r.bc, r.de, r.hl = (rnd.choice([0x90FF, 0xA000, 0xFF80 - 0x1000, 0xB07F, 0xC001]) for _ in range(3))
            r.pc = rnd.randrange(0x8800, 0x8F00)
            if repeat:
                r.bc = rnd.randrange(1, 40)
            ins = [rnd.randrange(256) if b is None else b for b in code] + [rnd.randrange(256) for _ in range(3)]
            if code[0] in (0x32, 0x22) or (code[0] == 0xED and code[1] in (0x43, 0x53, 0x63, 0x73)) or \
                    (code[0] in (0xDD, 0xFD) and code[1] == 0x22):
                ins[len(code) + 1] = rnd.randrange(0x90, 0xF0)      # don't write over the code
            if code[0] in (0x3A, 0x2A) or (len(code) > 1 and code[1] in (0x2A, 0x4B, 0x5B, 0x6B, 0x7B)):
                ins[len(code) + 1] = rnd.randrange(0x80, 0xFF)
            for i, b in enumerate(ins):
                ram[r.pc - 0x8000 + i] = b
            m.set_memory_block(r.pc, bytes(ins))
            for n in NAMES:
                setattr(m, n, getattr(r, n))
            before = {n: getattr(r, n) for n in NAMES}
            lib.hh_set(c, ct.byref(r))
            lib.hh_step(c, ct.byref(r))
            pc0 = m.pc
            while True:
                m.ticks_to_stop = 1
                m.run()
                prefix = code[0] in (0xDD, 0xFD) and m.pc == pc0 + 1        # it takes the prefix as a step
                if not (prefix or repeat and m.pc == pc0):
                    break
            a = [getattr(r, n) for n in NAMES]
            b = [getattr(m, n) for n in NAMES]
            a[0], b[0] = a[0] & 0xFF00 | a[0] & FLAGS, b[0] & 0xFF00 | b[0] & FLAGS
            what = ' '.join('%02X' % x for x in ins)
            assert not r.bad, 'does not know ' + what
            assert a == b, '%s\nbefore %s\nours   %s\nright  %s' % (
                what, {k: hex(v) for k, v in before.items()}, list(map(hex, a)), list(map(hex, b)))
            count += 1
        assert bytes(ram[:0x8000]) == bytes(m.memory[0x8000:0x10000]), 'memory differs after ' + str(code)
    print('Z80 OK: %d instructions, %d tries' % (len(list(instructions())), count))


if __name__ == '__main__':
    main()

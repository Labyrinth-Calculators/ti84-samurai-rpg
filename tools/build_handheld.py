#!/usr/bin/env python3
"""Pack the color version's files for the handheld console's firmware:
  build/color/ONICOLOR.8xp, ONICDATA.8xv, ONICST1..9.8xv -> handheld/src/game_files.h

The files lie in the header the way a calculator's archive keeps them, so the
game reads them through its usual Flash pages. Run it after build_color.py.
"""
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
COLOR = os.path.join(ROOT, 'build', 'color')
OUT = os.path.join(ROOT, 'handheld', 'src', 'game_files.h')
FIRST, START = 0x7F, 0x3000     # as in emu_color.py: ONICDATA crosses into page 80h
PAGE = 0x4000


def load(name):
    """The contents of a TI file, without its wrapping."""
    d = open(os.path.join(COLOR, name), 'rb').read()
    assert d[:8] == b'**TI83F*', name
    n = int.from_bytes(d[53:55], 'little')
    assert sum(d[55:55 + n]) & 0xFFFF == int.from_bytes(d[55 + n:57 + n], 'little'), name + ': bad checksum'
    head = int.from_bytes(d[55:57], 'little')
    data = d[57 + head + 2:55 + n]
    size = int.from_bytes(data[:2], 'little')
    assert size == len(data) - 2, name
    return data[2:]


def c_bytes(data):
    return ',\n'.join('  ' + ','.join(str(b) for b in data[i:i + 24]) for i in range(0, len(data), 24))


def main():
    prog = load('ONICOLOR.8xp')
    flat, files = bytearray(b'\xFF' * START), []
    for name in ['ONICDATA'] + ['ONICST%d' % n for n in range(1, 10)]:
        body = load(name + '.8xv')
        body = len(body).to_bytes(2, 'little') + body
        files.append((name, FIRST + len(flat) // PAGE, PAGE + len(flat) % PAGE))
        flat += b'\xFC' + (len(body) + 7 + len(name)).to_bytes(2, 'little')
        flat += bytes([0x15, 0, 0, 0, 0, 0, len(name)]) + name.encode() + body
    flat += b'\xFF' * (-len(flat) % PAGE)
    with open(OUT, 'w') as f:
        f.write('// Made by tools/build_handheld.py from build/color; do not edit.\n#pragma once\n#include <stdint.h>\n\n')
        f.write('enum { GAME_FLASH_PAGE = %d, GAME_FLASH_PAGES = %d };\n' % (FIRST, len(flat) // PAGE))
        f.write('struct GameFile { const char *name; uint8_t page; uint16_t addr; };\n')
        f.write('static const GameFile game_file_list[] = {\n')
        for x in files:
            f.write('  {"%s", %d, 0x%04X},\n' % x)
        f.write('};\nstatic const uint8_t game_program[] = {\n%s\n};\n' % c_bytes(prog))
        f.write('static const uint8_t game_flash[] = {\n%s\n};\n' % c_bytes(flat))
    print('program %d bytes, files %d bytes in %d pages' % (len(prog), len(flat) - START, len(flat) // PAGE))


if __name__ == '__main__':
    main()

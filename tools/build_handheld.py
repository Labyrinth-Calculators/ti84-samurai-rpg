#!/usr/bin/env python3
"""Pack the color version's files for the handheld console's firmware:
  build/color/ONICOLOR.8xp, ONICDATA.8xv, ONICST1..9.8xv -> handheld/src/game_files.h

The files lie in the header the way a calculator's archive keeps them, so the
game reads them through its usual Flash pages. Run it after build_color.py.

  python3 tools/build_handheld.py --packed FILE
writes a small version instead, unpacked in RAM when the chip starts. The
firmware project on the board's Cuprio page uses that one: it can only take
text files, and not large ones. Needs pip install zopfli.
"""
import base64, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
COLOR = os.path.join(ROOT, 'build', 'color')
OUT = os.path.join(ROOT, 'handheld', 'src', 'game_files.h')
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


def head(files, first, pages):
    out = '// Made by tools/build_handheld.py from build/color; do not edit.\n#pragma once\n#include <stdint.h>\n\n'
    out += 'enum { GAME_FLASH_PAGE = %d, GAME_FLASH_PAGES = %d };\n' % (first, pages)
    out += 'struct GameFile { const char *name; uint8_t page; uint16_t addr; };\n'
    out += 'static const GameFile game_file_list[] = {\n'
    return out + ''.join('  {"%s", %d, 0x%04X},\n' % x for x in files) + '};\n'


UNPACK = """
#include <esp_heap_caps.h>
#include <esp_rom_sys.h>
#include <miniz.h>
#include <stdlib.h>
#include <string.h>
static uint8_t game_program[%d], game_flash[GAME_FLASH_PAGES * 0x4000];

// 64 characters of base64 a line, then two letters that check the line
static const char *const game_packed[] = {
%s
};

static struct GameUnpack {
  static int six(char c) {
    return c >= 'a' ? c - 'a' + 26 : c >= 'A' ? c - 'A' : c >= '0' ? c - '0' + 52 : c == '+' ? 62 : c == '/' ? 63 : 0;
  }
  GameUnpack() {
    const size_t lines = sizeof game_packed / sizeof *game_packed, total = sizeof game_program + sizeof game_flash;
    uint8_t *in = (uint8_t *)malloc(lines * 48), *out = (uint8_t *)malloc(total), *p = in;
    tinfl_decompressor *t = (tinfl_decompressor *)malloc(sizeof *t);
    for (size_t n = 0; n < lines; n++) {
      const char *s = game_packed[n];
      unsigned sum = 0;
      for (int i = 0; i < 64; i++) sum = (sum * 31 + s[i]) %% 676;
      if (s[64] != (char)('A' + sum / 26) || s[65] != (char)('A' + sum %% 26)) esp_rom_printf("game file: line %%d is damaged\\n", (int)n + 1);
      for (int i = 0; i < 64; i += 4) {
        const uint32_t v = six(s[i]) << 18 | six(s[i + 1]) << 12 | six(s[i + 2]) << 6 | six(s[i + 3]);
        *p++ = v >> 16; *p++ = v >> 8; *p++ = v;
      }
    }
    size_t got = lines * 48, made = total;
    tinfl_init(t);
    const int how = tinfl_decompress(t, in, &got, out, out, &made, TINFL_FLAG_PARSE_ZLIB_HEADER | TINFL_FLAG_USING_NON_WRAPPING_OUTPUT_BUF | TINFL_FLAG_COMPUTE_ADLER32);
    if (how != TINFL_STATUS_DONE || made != total) esp_rom_printf("game file: damaged (%%d)\\n", how);
    memcpy(game_program, out, sizeof game_program);
    memcpy(game_flash, out + sizeof game_program, sizeof game_flash);
    free(t); free(out); free(in);
  }
} game_unpack;
"""


def packed(prog, flat):
    import zopfli.zlib
    text = base64.b64encode(zopfli.zlib.compress(prog + flat, numiterations=200)).decode().ljust(1)
    lines = []
    for i in range(0, len(text), 64):
        t, n = text[i:i + 64].ljust(64, '='), 0
        for c in t:
            n = (n * 31 + ord(c)) % 676
        lines.append('"%s%c%c",' % (t, 65 + n // 26, 65 + n % 26))
    return UNPACK % (len(prog), '\n'.join(lines))


def main():
    small = sys.argv[2] if sys.argv[1:2] == ['--packed'] else None
    FIRST, START = (8, 0) if small else (0x7F, 0x3000)  # as in emu_color.py: ONICDATA crosses into page 80h
    prog = load('ONICOLOR.8xp')
    flat, files = bytearray(b'\xFF' * START), []
    for name in ['ONICDATA'] + ['ONICST%d' % n for n in range(1, 10)]:
        body = load(name + '.8xv')
        body = len(body).to_bytes(2, 'little') + body
        files.append((name, FIRST + len(flat) // PAGE, PAGE + len(flat) % PAGE))
        flat += b'\xFC' + (len(body) + 7 + len(name)).to_bytes(2, 'little')
        flat += bytes([0x15, 0, 0, 0, 0, 0, len(name)]) + name.encode() + body
    flat += b'\xFF' * (-len(flat) % PAGE)
    with open(small or OUT, 'w') as f:
        f.write(head(files, FIRST, len(flat) // PAGE))
        if small:
            f.write(packed(prog, bytes(flat)))
        else:
            f.write('static const uint8_t game_program[] = {\n%s\n};\n' % c_bytes(prog))
            f.write('static const uint8_t game_flash[] = {\n%s\n};\n' % c_bytes(flat))
    print('program %d bytes, files %d bytes in %d pages' % (len(prog), len(flat) - START, len(flat) // PAGE))


if __name__ == '__main__':
    main()

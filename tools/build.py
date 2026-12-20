#!/usr/bin/env python3
"""Build ONIBLADE.8xp: generate data, assemble with pasmo, wrap as a TI-83+/84+ program."""
import os, subprocess, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'src')
BUILD = os.path.join(ROOT, 'build')
NAME = 'ONIBLADE'


def make_8xp(data, name, comment='Blade of the Nine Oni'):
    """Wrap raw program bytes in the .8xp file format (protected program, in RAM)."""
    name_b = name.encode('ascii')[:8].ljust(8, b'\0')
    body = len(data).to_bytes(2, 'little') + data          # variable data: size + bytes
    entry = (b'\x0D\x00' + len(body).to_bytes(2, 'little') + b'\x06' + name_b +
             b'\x00\x00' + len(body).to_bytes(2, 'little') + body)
    comment_b = comment.encode('ascii')[:42].ljust(42, b'\0')
    header = b'**TI83F*\x1A\x0A\x00' + comment_b + len(entry).to_bytes(2, 'little')
    checksum = (sum(entry) & 0xFFFF).to_bytes(2, 'little')
    return header + entry + checksum


def main():
    os.makedirs(BUILD, exist_ok=True)
    subprocess.check_call([sys.executable, os.path.join(ROOT, 'tools', 'gen.py')])
    binf = os.path.join(BUILD, NAME + '.bin')
    sym = os.path.join(BUILD, NAME + '.sym')
    subprocess.check_call(['pasmo', '--bin', '-I', SRC, os.path.join(SRC, 'oniblade.asm'), binf, sym])
    data = open(binf, 'rb').read()
    # Code must stay below $C000 (execution protection on the 83+/84+ family).
    end = 0x9D93 + len(data)
    print('program size: %d bytes, ends at $%04X' % (len(data), end))
    if end > 0xC000:
        sys.exit('program too large: past $C000')
    out = os.path.join(BUILD, NAME + '.8xp')
    open(out, 'wb').write(make_8xp(data, NAME))
    print('wrote', out)


if __name__ == '__main__':
    main()

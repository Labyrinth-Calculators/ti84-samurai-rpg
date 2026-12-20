#!/usr/bin/env python3
"""Build the game: generate data, assemble the engine with pasmo, pack the
stages, and wrap everything as TI-83+/84+ files:
  build/ONIBLADE.8xp      the program (keep it in RAM)
  build/ONIST1.8xv ...    one AppVar per stage (Archive is fine)
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'src')
BUILD = os.path.join(ROOT, 'build')
NAME = 'ONIBLADE'


def make_var(data, name, vtype, archived=False, comment='Blade of the Nine Oni'):
    """Wrap variable bytes in the .8xp/.8xv file format."""
    name_b = name.encode('ascii')[:8].ljust(8, b'\0')
    body = len(data).to_bytes(2, 'little') + data          # variable data: size + bytes
    entry = (b'\x0D\x00' + len(body).to_bytes(2, 'little') + bytes([vtype]) + name_b +
             b'\x00' + (b'\x80' if archived else b'\x00') + len(body).to_bytes(2, 'little') + body)
    comment_b = comment.encode('ascii')[:42].ljust(42, b'\0')
    header = b'**TI83F*\x1A\x0A\x00' + comment_b + len(entry).to_bytes(2, 'little')
    checksum = (sum(entry) & 0xFFFF).to_bytes(2, 'little')
    return header + entry + checksum


def sym_value(name):
    for l in open(os.path.join(BUILD, NAME + '.sym')):
        if l.split() and l.split()[0] == name:
            return int(l.split()[2].rstrip('H'), 16)


def code_end():
    return sym_value('code_end')


# Asm( refuses programs over 8 KB (internal size $2000, marker included).
ASM_LIMIT = 0x2000


def main():
    os.makedirs(BUILD, exist_ok=True)
    subprocess.check_call([sys.executable, os.path.join(ROOT, 'tools', 'gen.py')])
    binf = os.path.join(BUILD, NAME + '.bin')
    sym = os.path.join(BUILD, NAME + '.sym')
    subprocess.check_call(['pasmo', '--bin', '-I', SRC, os.path.join(SRC, 'oniblade.asm'), binf, sym])
    data = open(binf, 'rb').read()
    # Code must stay below $C000 (execution protection on the 83+/84+ family).
    end = 0x9D93 + len(data)
    ce = code_end()
    print('program size: %d bytes, code ends at $%04X, data ends at $%04X' % (len(data), ce, end))
    if ce > 0xC000:
        sys.exit('code too large: past $C000')
    split = sym_value('SPLIT')
    data_at = sym_value('DATA_AT')
    if ce > data_at:
        sys.exit('code reaches past the split: raise SPLIT')
    prog, extra = data[:2 + split], data[2 + split:]
    assert len(prog) <= ASM_LIMIT, len(prog)
    assert len(extra) == sym_value('DATA_LEN'), (len(extra), sym_value('DATA_LEN'))
    print('program %d bytes (limit %d), ONIDATA %d bytes' % (len(prog), ASM_LIMIT, len(extra)))
    open(os.path.join(BUILD, NAME + '.8xp'), 'wb').write(make_var(prog, NAME, 0x06))
    open(os.path.join(BUILD, 'ONIDATA.bin'), 'wb').write(extra)
    open(os.path.join(BUILD, 'ONIDATA.8xv'), 'wb').write(
        make_var(extra, 'ONIDATA', 0x15, archived=True, comment='Blade of the Nine Oni art and text'))
    import stages
    for n in range(1, 10):
        try:
            st = stages.load(n)
        except ImportError:
            continue
        sd = st.pack()
        open(os.path.join(BUILD, 'ONIST%d.bin' % n), 'wb').write(sd)
        open(os.path.join(BUILD, 'ONIST%d.8xv' % n), 'wb').write(
            make_var(sd, 'ONIST%d' % n, 0x15, archived=True, comment='Blade of the Nine Oni stage %d' % n))
        print('stage %d: %d bytes' % (n, len(sd)))


if __name__ == '__main__':
    main()

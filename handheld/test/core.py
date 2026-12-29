"""Builds the handheld's emulator for this computer and gives it to Python."""
import ctypes as ct, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'src')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))


def library():
    out = os.path.join(tempfile.mkdtemp(prefix='oniblade'), 'core.so')
    subprocess.check_call(['g++', '-std=gnu++17', '-O2', '-Wall', '-Wextra', '-fsanitize=undefined',
                           '-fno-sanitize-recover', '-static-libubsan', '-shared', '-fPIC', '-o', out,
                           os.path.join(HERE, 'host.cpp'), os.path.join(SRC, 'z80.cpp'), os.path.join(SRC, 'calc.cpp')])
    lib = ct.CDLL(out)
    P = ct.c_void_p
    for name, res, args in [
            ('new', P, []), ('free', None, [P]), ('start', None, [P, ct.c_char_p, ct.c_uint8]),
            ('ram', ct.POINTER(ct.c_uint8), [P]), ('screen', ct.POINTER(ct.c_uint16), [P]),
            ('dirty0', ct.POINTER(ct.c_int16), [P]), ('dirty1', ct.POINTER(ct.c_int16), [P]),
            ('drawn_reset', None, [P]), ('save', ct.POINTER(ct.c_uint8), [P]), ('message', ct.c_char_p, [P]),
            ('exited', ct.c_int, [P]), ('bad', ct.c_uint32, [P]), ('pc', ct.c_uint16, [P]), ('timers', ct.c_uint32, []),
            ('until', ct.c_uint64, [P, ct.POINTER(ct.c_uint16), ct.c_int, ct.c_uint64]),
            ('set', None, [P, P]), ('step', None, [P, P])]:
        f = getattr(lib, 'hh_' + name)
        f.restype, f.argtypes = res, args
    return lib


KEYFUNC = ct.CFUNCTYPE(ct.c_uint32)

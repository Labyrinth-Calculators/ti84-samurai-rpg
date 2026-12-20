"""Shared helpers for turning ASCII art into calculator bytes."""

def rows(art, w=8):
    r = [l.strip() for l in art.strip().splitlines()]
    for l in r:
        assert len(l) == w, (l, len(l))
    return r

def bits(row, on):
    v = 0
    for ch in row:
        v = (v << 1) | (1 if ch in on else 0)
    return v

def mirror(art):
    return '\n'.join(l[::-1] for l in rows(art))

def vflip(art):
    return '\n'.join(rows(art)[::-1])

def rot(art):
    """Rotate 90 degrees clockwise."""
    r = rows(art)
    return '\n'.join(''.join(r[7 - y][x] for y in range(8)) for x in range(8))

def halo(mask):
    """Grow a mask by one pixel in 8 directions: a white outline that keeps
    sprites readable over busy ground on the slow LCD."""
    out = []
    for y in range(8):
        v = 0
        for dy in (-1, 0, 1):
            if 0 <= y + dy < 8:
                m = mask[y + dy]
                v |= m | ((m << 1) & 0xFF) | (m >> 1)
        out.append(v)
    return out

def tile_bytes(art):
    return [bits(r, 'X') for r in rows(art)]

def sprite_bytes(art, outline=True):
    """8 mask bytes (1 = opaque) then 8 image bytes (1 = black)."""
    r = rows(art)
    mask = [bits(x, 'Xo') for x in r]
    return (halo(mask) if outline else mask) + [bits(x, 'X') for x in r]

def sprite16_bytes(art):
    r = rows(art, 16)
    solid = [[c in 'Xo' for c in row] for row in r]
    grown = [''.join('o' if any(0 <= y + dy < 16 and 0 <= x + dx < 16 and solid[y + dy][x + dx]
                                for dy in (-1, 0, 1) for dx in (-1, 0, 1)) else '.'
                     for x in range(16)) for y in range(16)]
    out = []
    for (ys, xs) in ((0, 0), (0, 8), (8, 0), (8, 8)):
        out += [bits(grown[y][xs:xs + 8], 'o') for y in range(ys, ys + 8)]
        out += [bits(r[y][xs:xs + 8], 'X') for y in range(ys, ys + 8)]
    return out

FONT = {
 'A': ['.X.', 'X.X', 'XXX', 'X.X', 'X.X'],
 'B': ['XX.', 'X.X', 'XX.', 'X.X', 'XX.'],
 'C': ['.XX', 'X..', 'X..', 'X..', '.XX'],
 'D': ['XX.', 'X.X', 'X.X', 'X.X', 'XX.'],
 'E': ['XXX', 'X..', 'XX.', 'X..', 'XXX'],
 'F': ['XXX', 'X..', 'XX.', 'X..', 'X..'],
 'G': ['.XX', 'X..', 'X.X', 'X.X', '.XX'],
 'H': ['X.X', 'X.X', 'XXX', 'X.X', 'X.X'],
 'I': ['XXX', '.X.', '.X.', '.X.', 'XXX'],
 'J': ['..X', '..X', '..X', 'X.X', '.X.'],
 'K': ['X.X', 'X.X', 'XX.', 'X.X', 'X.X'],
 'L': ['X..', 'X..', 'X..', 'X..', 'XXX'],
 'M': ['X.X', 'XXX', 'XXX', 'X.X', 'X.X'],
 'N': ['XX.', 'X.X', 'X.X', 'X.X', 'X.X'],
 'O': ['.X.', 'X.X', 'X.X', 'X.X', '.X.'],
 'P': ['XX.', 'X.X', 'XX.', 'X..', 'X..'],
 'Q': ['.X.', 'X.X', 'X.X', 'XX.', '.XX'],
 'R': ['XX.', 'X.X', 'XX.', 'X.X', 'X.X'],
 'S': ['.XX', 'X..', '.X.', '..X', 'XX.'],
 'T': ['XXX', '.X.', '.X.', '.X.', '.X.'],
 'U': ['X.X', 'X.X', 'X.X', 'X.X', 'XXX'],
 'V': ['X.X', 'X.X', 'X.X', 'X.X', '.X.'],
 'W': ['X.X', 'X.X', 'XXX', 'XXX', 'X.X'],
 'X': ['X.X', 'X.X', '.X.', 'X.X', 'X.X'],
 'Y': ['X.X', 'X.X', '.X.', '.X.', '.X.'],
 'Z': ['XXX', '..X', '.X.', 'X..', 'XXX'],
 '0': ['XXX', 'X.X', 'X.X', 'X.X', 'XXX'],
 '1': ['.X.', 'XX.', '.X.', '.X.', 'XXX'],
 '2': ['XX.', '..X', '.X.', 'X..', 'XXX'],
 '3': ['XX.', '..X', '.X.', '..X', 'XX.'],
 '4': ['X.X', 'X.X', 'XXX', '..X', '..X'],
 '5': ['XXX', 'X..', 'XX.', '..X', 'XX.'],
 '6': ['.XX', 'X..', 'XXX', 'X.X', 'XXX'],
 '7': ['XXX', '..X', '.X.', '.X.', '.X.'],
 '8': ['XXX', 'X.X', 'XXX', 'X.X', 'XXX'],
 '9': ['XXX', 'X.X', 'XXX', '..X', 'XX.'],
 ' ': ['...', '...', '...', '...', '...'],
 '!': ['.X.', '.X.', '.X.', '...', '.X.'],
 '.': ['...', '...', '...', '...', '.X.'],
 ',': ['...', '...', '...', '.X.', 'X..'],
 "'": ['.X.', '.X.', '...', '...', '...'],
 '-': ['...', '...', 'XXX', '...', '...'],
 ':': ['...', '.X.', '...', '.X.', '...'],
 '/': ['..X', '..X', '.X.', 'X..', 'X..'],
 '?': ['XX.', '..X', '.X.', '...', '.X.'],
 '>': ['X..', '.X.', '..X', '.X.', 'X..'],
}
FONTORDER = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 !.,\'-:/?>'

def enc(text, maxw=23, maxlines=7):
    lines = text.split('\n')
    assert len(lines) <= maxlines, ('too many lines', text)
    for ln in lines:
        assert len(ln) <= maxw, ('line too long', ln, len(ln))
    out = []
    for ch in text:
        out.append(0xFE if ch == '\n' else FONTORDER.index(ch))
    return out + [0xFF]

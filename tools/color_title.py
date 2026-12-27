"""The title picture of the color version: 160x120, 16 colors, shown twice
as large on the 320x240 screen. Drawn here, then packed as runs."""
import math
from art import FONT

W, H = 160, 120
PAL = [(0x10, 0x0c, 0x28),      # 0 ground, close (C_GROUND in color.asm)
       (0x1c, 0x1c, 0x4a), (0x38, 0x28, 0x68), (0x68, 0x34, 0x80), (0xa8, 0x44, 0x7c),
       (0xe0, 0x68, 0x60), (0xf8, 0x98, 0x50), (0xfc, 0xc8, 0x68),      # 1-7 sky
       (0xe8, 0x30, 0x30), (0xfc, 0x60, 0x40),                          # 8, 9 sun, red
       (0x40, 0x20, 0x50), (0x28, 0x14, 0x3c),                          # 10, 11 hills
       (0xf4, 0xf6, 0xf0), (0xa8, 0xb8, 0xd0),                          # 12, 13 steel
       (0xf8, 0xd0, 0x30), (0xa0, 0x18, 0x28)]                          # 14 gold, 15 dark red

HERO = '''
.....kkkk.......
....kkkkkk......
...kkkkkkkk.....
....kkkkkk......
.....rkkkrrrr...
....bbkkbb..rr..
...bbbbbbbb.....
..bbbbbbbbbb....
..bbkbbbbkbbb...
..bb.bbbb.bbb...
.....rrrr..b....
....bbbbbb......
....bbbbbbb.....
...bbbb.bbbb....
...bbb...bbb....
...bbb...bbb....
...kk.....kk....
..kkk.....kkk...'''


def draw():
    img = [[0] * W for _ in range(H)]

    def rect(x, y, w, h, c):
        for j in range(max(0, y), min(H, y + h)):
            for i in range(max(0, x), min(W, x + w)):
                img[j][i] = c
    # sky: bands with a dithered line between them
    bands = [(0, 1), (20, 2), (34, 3), (46, 4), (56, 5), (64, 6), (71, 7)]
    for y in range(84):
        k = max(i for i, b in enumerate(bands) if b[0] <= y)
        for x in range(W):
            c = bands[k][1]
            if k + 1 < len(bands):
                d = bands[k + 1][0] - y
                if (d == 1 and x % 2 == 0) or (d == 3 and x % 4 == 1):
                    c = bands[k + 1][1]
            img[y][x] = c
    for x, y in ((9, 5), (31, 14), (52, 3), (148, 8), (133, 19), (17, 27), (104, 2), (120, 11), (152, 30)):
        img[y][x] = 12
    # the sun, cut by thin clouds
    cx, cy, r = 112, 60, 23
    for y in range(H):
        for x in range(W):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r and y < 84:
                img[y][x] = 9 if y > cy + 4 else 8
    for (x, y, w, c) in ((84, 66, 26, 5), (100, 72, 40, 6), (90, 78, 34, 7), (118, 58, 26, 4)):
        rect(x, y, w, 1, c)
    # far and near hills
    for x in range(W):
        h1 = 74 - int(9 * math.exp(-((x - 30) / 17.0) ** 2) * 1.9 + 4 * math.sin(x / 13.0) + 2 * math.sin(x / 5.0))
        for y in range(max(0, h1), 84):
            img[y][x] = 10
        h2 = 79 - int(3 * math.sin(x / 19.0 + 2) + 1.5 * math.sin(x / 6.0))
        for y in range(h2, 88):
            img[y][x] = 11
    # torii gate before the sun
    gx, gy = 88, 42
    rect(gx - 3, gy + 1, 54, 3, 15)
    rect(gx - 5, gy, 6, 2, 15); rect(gx + 47, gy, 6, 2, 15)
    rect(gx - 2, gy + 4, 52, 1, 0)
    rect(gx + 3, gy + 12, 42, 2, 15)
    rect(gx + 22, gy + 5, 4, 7, 14)
    for px in (gx + 8, gx + 36):
        rect(px, gy + 5, 4, 40, 15)
        rect(px, gy + 5, 1, 40, 8)
        rect(px - 1, gy + 41, 6, 4, 0)
    rect(0, 85, W, H - 85, 0)
    for x in range(W):          # grass on the ridge
        for y in range(85 - (x * 7 % 5) % 3, 85):
            img[y][x] = 0
    # Jenkin on the ridge, sword on his back
    hero = HERO.strip().split()
    hx, hy = 46, 85 - len(hero)
    for i in range(17):
        img[hy + 13 - i // 1 + 1][hx - 2 + i] = 13 if i > 3 else 14
    for j, l in enumerate(hero):
        for i, ch in enumerate(l):
            if ch != '.':
                img[hy + j][hx + i] = {'k': 0, 'b': 1, 'r': 8}[ch]
    # the logo
    def text(s, x, y, k, top, bot, shadow):
        for (dx, dy, sh) in ((max(1, k // 3), max(1, k // 3), True), (0, 0, False)):
            xx = x
            for ch in s:
                g = FONT[ch]
                for gy_, row in enumerate(g):
                    for gx_, c in enumerate(row):
                        if c == 'X':
                            for a in range(k):
                                for b in range(k):
                                    yy = y + gy_ * k + a
                                    img[yy + dy][xx + gx_ * k + b + dx] = shadow if sh else (
                                        top if gy_ * k + a < 5 * k // 2 else bot)
                xx += 4 * k
    text('BLADE', 9, 5, 5, 12, 13, 0)
    text('OF THE NINE ONI', 10, 34, 1, 14, 14, 0)
    return img


def runs(img):
    out = []
    flat = [c for row in img for c in row]
    i = 0
    while i < len(flat):
        n = 1
        while n < 16 and i + n < len(flat) and flat[i + n] == flat[i]:
            n += 1
        out.append((n - 1) << 4 | flat[i])
        i += n
    return bytes(out)


if __name__ == '__main__':
    from PIL import Image
    im = draw()
    p = Image.new('RGB', (W, H))
    p.putdata([PAL[c] for r in im for c in r])
    p.resize((W * 4, H * 4), 0).save('shots/title_pic.png')
    print(len(runs(im)), 'bytes')

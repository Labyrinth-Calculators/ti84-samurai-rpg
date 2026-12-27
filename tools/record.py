"""Turn a recorded run (Calc.recording, one LCD image per frame) into a GIF."""
import os
import numpy as np
from PIL import Image


def one_palette(imgs):
    """Images with the same exact palette (no dithering), so that the GIF
    only has to store what changes from frame to frame."""
    if imgs[0].mode == 'L':
        return [i.convert('P') for i in imgs]
    flat = [np.asarray(i).astype(np.uint32) @ np.array([65536, 256, 1], np.uint32) for i in imgs]
    cols = np.unique(np.concatenate([np.unique(f) for f in flat]))
    assert len(cols) <= 256, 'too many colors for one GIF'
    pal = [int(v) for c in cols for v in (c >> 16, c >> 8 & 255, c & 255)]
    res = []
    for f in flat:
        i = Image.fromarray(np.searchsorted(cols, f).astype(np.uint8), 'P')
        i.putpalette(pal)
        res.append(i)
    return res


def save_gif(c, path, skip=2, scale=3, hold=48):
    """Keep every `skip`-th frame (shown at real speed); boxed message
    screens are held for about 2 seconds; repeats are dropped."""
    out = []
    frames = c.recording + [bytes(c.lcd)]
    i = 0
    for k, f in enumerate(frames):
        if not any(f):
            continue
        boxed = c.boxed(f)
        if out and f == out[-1][0]:
            continue
        if boxed:
            out.append((f, 45 * hold))
            continue
        i += 1
        if i % skip:
            continue
        out.append((f, 45 * skip))
    imgs = one_palette([c.image(f, scale=scale) for f, d in out])
    durs = [d for f, d in out]
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=durs, loop=0, optimize=False)
    print('gif: %d frames, %.0f s, %d KB -> %s' % (len(imgs), sum(durs) / 1000, os.path.getsize(path) // 1024, path))

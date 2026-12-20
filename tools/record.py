"""Turn a recorded run (Calc.recording, one LCD image per frame) into a GIF."""
import os


def save_gif(c, path, skip=2, scale=3, hold=48):
    """Keep every `skip`-th frame (shown at real speed); boxed message
    screens are held for about 2 seconds; repeats are dropped."""
    out = []
    frames = c.recording + [bytes(c.lcd)]
    i = 0
    for k, f in enumerate(frames):
        if not any(f):
            continue
        boxed = all(v == 0xFF for v in f[:12])
        if out and f == out[-1][0]:
            continue
        if boxed:
            out.append((f, 45 * hold))
            continue
        i += 1
        if i % skip:
            continue
        out.append((f, 45 * skip))
    imgs = [c.image(f, scale=scale).convert('P') for f, d in out]
    durs = [d for f, d in out]
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=durs, loop=0, optimize=False)
    print('gif: %d frames, %.0f s, %d KB -> %s' % (len(imgs), sum(durs) / 1000, os.path.getsize(path) // 1024, path))

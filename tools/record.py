"""Record the scripted Stage 1 playthrough as an animated GIF (build/stage1.gif).

The auto-player is given endless health (life is topped back up to 3 hearts)
so the run always finishes; everything else is the real game.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'playtest.py')).read()
src = src.replace("c = Calc()\n", "c = Calc()\nc.recording = []\n")
# hold each message screen on the recording for ~2.5 s
src = src.replace("c.m.memory[c.syms['php']] = 9; c.m.memory[c.syms['pmaxhp']] = 9",
                  "c.m.memory[c.syms['php']] = 3")
src = src.replace("if c.peek('php') < 3: cheat()", "if c.peek('php') < 2: cheat()")
src = src.replace("goto(sx, sy, 'xy', 200)", "c.recording += [bytes(c.lcd)] * 20; goto(sx, sy, 'xy', 200)")
exec(compile(src, 'playtest', 'exec'))

# hold the title and every boxed message screen for ~2.5 s, and drop
# long runs of identical frames (waiting on a key)
out = []
for f in c.recording + [bytes(c.lcd)]:
    if not any(f):
        continue
    boxed = all(v == 0xFF for v in f[:12])
    if out and f == out[-1]:
        continue
    out += [f] * (64 if boxed else 1)
imgs = [c.image(f, scale=3).convert('P') for f in out]
path = os.path.join(HERE, '..', 'build', 'stage1.gif')
imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=38, loop=0, optimize=False)
print('frames', len(imgs), 'seconds', round(len(imgs) * 0.038, 1), path)
# also an MP4 (sharper and smaller) when ffmpeg is available
import shutil, subprocess, tempfile
if shutil.which('ffmpeg'):
    with tempfile.TemporaryDirectory() as tmp:
        for i, f in enumerate(out):
            c.image(f, scale=6).save(os.path.join(tmp, '%05d.png' % i))
        mp4 = os.path.join(HERE, '..', 'build', 'stage1.mp4')
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '26',
                               '-i', os.path.join(tmp, '%05d.png'), '-c:v', 'libx264',
                               '-pix_fmt', 'yuv420p', '-crf', '18', mp4])
        print('wrote', mp4)

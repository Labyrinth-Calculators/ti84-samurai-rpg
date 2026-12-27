"""Quit mid-stage with CLEAR, start again and check Jenkin is back on the
same spot; also checks an old 35-byte save is grown and kept, and saves a
map screenshot (shots/map_resume.png).

  python3 tools/test_resume.py
  python3 tools/test_resume.py --color       # the color version
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from autoplay import Player, ROOT

color = '--color' in sys.argv
old = Player.fresh_save(2)                 # 35 bytes: the old save size
assert len(old) == 35
p = Player(2, save=old, log=lambda *a: None, color=color)
p.start()
assert len(p.c.save_bytes()) == 40 and p.c.save_bytes()[:3] == old[:3], 'old save not grown'
p.goto((9, 2, 4))                          # walk somewhere away from the lantern
for _ in range(7):
    p.frame(['right'])
where = (p.peek('roomidx'), p.pos(), p.peek('php'))
p.c.run_ticks(300_000, ['clear'])
p.c.run_ticks(300_000)
save = p.c.save_bytes()
print('quit at', where, 'exited', p.c.exited, 'save tail', list(save[35:]))
q = Player(2, save=save, log=lambda *a: None, color=color)
q.start()
back = (q.peek('roomidx'), q.pos(), q.peek('php'))
print('back at', back)
assert back == where, 'not the same spot'
q.c.run_frames(1, ['graph'])
q.c.run_ticks(600_000)
q.c.shot(os.path.join(ROOT, 'shots', 'color_map_resume.png' if color else 'map_resume.png'))
print('RESUME OK')

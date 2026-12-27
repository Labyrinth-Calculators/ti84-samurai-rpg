"""Clears a stage with the autoplayer, then checks what follows: the clear
text, the save written to ONISAVE, the next stage (or the ending), and that
a fresh calculator holding that save continues from the right stage.

  python3 tools/test_chain.py 1      # stage 1 -> stage 2
  python3 tools/test_chain.py 9      # stage 9 -> the ending
  python3 tools/test_chain.py 1 --color      # the same in the color version
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from autoplay import Player, Cleared, ROOT

n = int(sys.argv[1])
color = '--color' in sys.argv
mod = __import__('stage%d' % n)
p = Player(n, log=lambda *a: None, color=color)
p.start()
try:
    p.run_route(mod.ROUTE)
    sys.exit('route ended without the bell')
except Cleared:
    pass
shots = os.path.join(ROOT, 'shots')
c = p.c
# let the bell, the clear text and any later screens play out
for i in range(8):
    c.msgs = 0
    c.run_ticks(1_500_000)
    c.shot(os.path.join(shots, '%schain%d_%d.png' % ('color_' if color else '', n, i)))
    c.press('2nd')
save = c.save_bytes()
print('save after stage %d: valid %d stage %d bells %d maxhp %d gems %d cproom %d keys %d' % (
    n, save[0], save[1], save[2], save[3], save[4] + 256 * save[5], save[9], save[12]))
assert save[1] == n + 1 and save[2] == n, 'save not advanced'
assert save[12] == 0 and save[13] == 0, 'stage part not reset'
if n < 9:
    print('in game after clear:', c.peek('in_game'), 'stage loaded:', c.peek('stg'))
    # a fresh calculator with that save continues from stage n+1
    q = Player(n + 1, save=save, log=print, color=color)
    q.start()
    print('continue OK: in stage', q.peek('gs_stage'), 'room', q.peek('roomidx'))
    assert q.peek('gs_stage') == n + 1
else:
    print('ending: see shots/chain9_*.png')
print('CHAIN OK')

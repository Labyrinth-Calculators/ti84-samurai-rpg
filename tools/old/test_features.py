"""Checks shuriken, status screen, game over / checkpoint and save-and-quit."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'playtest.py')).read().split("c.run_ticks(500_000)")[0])
mem = c.m.memory
c.run_ticks(500_000)
for i in range(4): c.press('2nd')
c.run_frames(2); c.msgs = 0
E = c.syms['ents']
def ents(): return [list(mem[E+i*8:E+i*8+8]) for i in range(8) if mem[E+i*8]]
print('ents', ents())
# shuriken toward the slime: walk to its row and throw
goto(40, 40, 'y'); step('right')
mem[E+1] = 76; mem[E+2] = 40; mem[E+4] = 100   # park the slime in the throw line
c.run_frames(1, ['alpha']); step(None, 3); snap('11_shuriken')
print('after throw', ents())
step(None, 20); print('later', ents())
# status screen
c.run_frames(1, ['mode']); c.run_ticks(300_000); snap('12_status'); c.press('2nd'); c.msgs = 0
# game over: set hp 1 and walk into an enemy repeatedly
mem[c.syms['php']] = 0
c.msgs = 0
c.run_ticks(600_000); snap('13_gameover'); c.press('2nd'); c.msgs = 0
c.run_frames(3); print('respawned', st())
# save and quit
c.run_frames(1, ['clear']); c.run_ticks(500_000)
print('exited', c.exited, 'save_valid', c.peek('save_valid'), 'save_room', c.peek('save_room'))

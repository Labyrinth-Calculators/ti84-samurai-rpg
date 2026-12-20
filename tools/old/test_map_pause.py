"""Checks the map (GRAPH) and pause (ENTER) screens."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'playtest.py')).read().split("c.run_ticks(500_000)")[0])
c.run_ticks(500_000)
c.press('2nd'); c.press('2nd'); snap('20_intro2'); c.press('2nd'); snap('21_intro3'); c.press('2nd')
c.run_frames(2); c.msgs = 0
cheat()
walk('up'); goto(40, 24, 'y'); goto(64, 24); goto(64, 32, 'y'); walk('right')
goto(32, 32); goto(32, 24, 'y'); goto(40, 24); walk('up')
goto(40, 44, 'y')
print('room', c.peek('roomidx'), 'visited', list(c.m.memory[c.syms['visited']:c.syms['visited'] + 9]))
# pause: game must freeze until ENTER is pressed again
f = c.frames; e = c.syms['ents']; before = bytes(c.m.memory[e:e + 64])
c.press('enter'); c.run_ticks(2_000_000); snap('22_pause')
assert c.frames - f <= 2, 'game kept running while paused'
assert bytes(c.m.memory[e:e + 64]) == before, 'enemies moved while paused'
c.press('enter'); c.run_frames(5); print('resumed, frames', c.frames - f)
# map
c.press('graph'); c.run_ticks(500_000); snap('23_map')
c.press('graph'); c.run_frames(5); print('map closed ok')

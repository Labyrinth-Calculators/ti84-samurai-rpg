"""Scripted playthrough of Stage 1 in the test harness (screenshots go to shots/)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emu import Calc

c = Calc()
shots = []
def snap(name):
    c.shot('shots/%s.png' % name); shots.append(name)
def st():
    return dict(px=c.peek('px'), py=c.peek('py'), hp=c.peek('php'), room=c.peek('roomidx'),
                keys=c.peek('pkeys'), gems=c.peek('pgems'))
def handle_msg(name=None):
    while c.msgs:
        c.msgs = 0
        c.run_ticks(200_000)
        snap(name or 'msg%d' % c.frames)
        c.press('2nd')
def cheat():
    c.m.memory[c.syms['php']] = 9; c.m.memory[c.syms['pmaxhp']] = 9
def step(key, n=1):
    for _ in range(n):
        c.run_frames(1, [key] if key else [], limit=3_000_000)
        handle_msg()
def goto(x, y, order='xy', maxf=300):
    room = c.peek('roomidx')
    for _ in range(maxf):
        s = st()
        if s['room'] != room: return
        if c.peek('pknock'): step(None); continue
        key = None
        for ax in order:
            if ax == 'x' and s['px'] != x: key = 'right' if x > s['px'] else 'left'; break
            if ax == 'y' and s['py'] != y: key = 'down' if y > s['py'] else 'up'; break
        if key is None: return
        step(key)
def walk(key, maxf=200):
    room = c.peek('roomidx')
    for _ in range(maxf):
        if c.peek('roomidx') != room: return
        step(key)
    print('walk did not change room', st())

c.run_ticks(500_000); snap('01_title')
c.press('2nd'); c.press('2nd'); c.press('2nd'); c.press('2nd')
c.run_frames(2); snap('02_start')
cheat()
walk('up'); print('room4', st())
goto(40, 24, 'y'); goto(64, 24); goto(64, 32, 'y'); walk('right'); print('room5', st())
goto(32, 32); goto(32, 24, 'y'); goto(40, 24); walk('up'); print('room2', st())
snap('03_keyroom')
goto(40, 48, 'y'); step('up'); step('2nd'); step(None, 12)
snap('04_cut')
goto(40, 32, 'y', 60); step(None, 3); print('key?', st())
goto(40, 56, 'y'); walk('down'); print(st())
goto(40, 24, 'y'); goto(32, 24); goto(32, 32, 'y'); walk('left'); print('room4', st())
goto(64, 32); goto(64, 24, 'y'); goto(40, 24); goto(40, 15, 'y', 40); step('up', 3); print('door', st(), 'f_door', c.peek('f_door'))
snap('05_gate')
walk('up'); print('room1', st())
goto(40, 40, 'y'); step(None, 3); snap('06_arena')
# fight: face Thornback and swing
ents = c.syms['ents']
for i in range(1500):
    if c.peek('f_boss'): break
    bx, by = c.m.memory[ents + 1] + 8, c.m.memory[ents + 2] + 8
    s = st(); px, py = s['px'] + 4, s['py'] + 4
    dx, dy = bx - px, by - py
    if abs(dx) > abs(dy):
        want = 'right' if dx > 0 else 'left'
    else:
        want = 'down' if dy > 0 else 'up'
    dist = max(abs(dx), abs(dy))
    if dist < 18 and c.peek('patk') == 0:
        step(want); step('2nd')
    else:
        step(want if dist > 14 else None)
    if i == 40: snap('07_fight')
    if c.peek('php') < 3: cheat()
print('boss beaten', c.peek('f_boss'), 'frames', i, st())
def advance(n):
    for _ in range(n):
        if c.msgs:
            handle_msg()
        else:
            c.run_ticks(250_000)
step(None, 2); snap('08_seal')
for e in range(8):
    if c.m.memory[ents + e * 8] == 9:
        sx, sy = c.m.memory[ents + e * 8 + 1], c.m.memory[ents + e * 8 + 2]
        print('seal at', sx, sy)
        goto(sx, sy, 'xy', 200); goto(sx, sy, 'yx', 200)
advance(20)
print('f_seal', c.peek('f_seal'), 'save_seals', c.peek('save_seals'))
snap('10_title_after')
ft = c.frame_ticks
print(shots)

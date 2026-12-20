# Blade of the Nine Oni (TI-84 Plus / Silver Edition)

Original top-down samurai action adventure in Z80 assembly. Jenkin, a wandering samurai, hunts nine oni lords to win back the stolen shrine bells. Stage 1 (Mossy Glade) is playable.

## Install with TI Connect CE
1. Install TI Connect CE (free, education.ti.com) and connect the calculator by USB (mini-USB cable).
2. Open TI Connect CE, choose the Calculator Explorer view and wait for the calculator to appear.
3. Drag ONIBLADE.8xp onto the calculator (or Actions > Send to Calculators). Send it to RAM, not Archive.
4. On the calculator: 2nd > CATALOG, pick Asm( , then PRGM, pick ONIBLADE, ENTER. The screen shows Asm(prgmONIBLADE). Press ENTER.

Keep the program in RAM: the game saves inside itself. Back up your calculator first if it holds things you care about;
assembly programs can crash and clear RAM.

## Controls
Arrows walk, 2nd swings the katana, ALPHA throws a shuriken, GRAPH opens the map, ENTER pauses, MODE shows status, CLEAR saves and quits.

## Building
Needs pasmo and Python 3: `python3 tools/build.py` writes build/ONIBLADE.8xp.
`python3 tools/playtest.py` plays Stage 1 in the bundled test harness (needs `pip install z80 pillow`).

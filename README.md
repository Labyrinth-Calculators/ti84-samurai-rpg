# Blade of the Nine Oni (TI-84 Plus / Silver Edition)

Original top-down samurai action adventure in Z80 assembly. Jenkin, a wandering samurai, hunts nine oni lords to win back the stolen shrine bells. All nine stages are playable, each ending in a boss.

## Files to send
- `ONIBLADE.8xp`: the game program. Send it to **RAM**.
- `ONIST1.8xv` ... `ONIST9.8xv`: the nine stages. They can go to **Archive** to save RAM: pick Archive in the send dialog.
- The save, `ONISAVE`, is made by the game the first time it runs.

The game needs about 3.5 KB of free RAM while it runs (it makes a work file, `ONITMP`, and deletes it when you quit).

## Install with TI Connect CE
1. Install TI Connect CE (free, education.ti.com) and connect the calculator by USB.
2. Open TI Connect CE, choose the Calculator Explorer view and wait for the calculator to appear.
3. Drag `ONIBLADE.8xp` and all nine `ONISTn.8xv` files onto the calculator. Send the program to RAM; the stage files may go to Archive.
4. On the calculator: 2nd > CATALOG, pick Asm( , then PRGM, pick ONIBLADE, ENTER. The screen shows Asm(prgmONIBLADE). Press ENTER.

Back up your calculator first if it holds things you care about; assembly programs can crash and clear RAM.

## Controls
Arrows walk, 2nd swings the katana, ALPHA throws a shuriken, GRAPH opens the map, ENTER pauses, MODE shows status, CLEAR saves and quits.

## Gems and upgrades
Gems are a running score. Reaching a total unlocks an upgrade:
15 katana (2 damage), 35 extra heart, 60 steel shuriken (faster, pierces), 90 extra heart,
125 moon katana (3 damage), 165 extra heart, 210 twin shuriken.

## Stages
1 Mossy Glade, 2 Sunken Mire (mud, drum switches), 3 Ashen Hills (boulders, gong), 4 Frost Hollow (ice),
5 Clockworks (conveyors, timed gates, levers), 6 Whispering Library (dark rooms, lamps), 7 Storm Spire (wind, drops),
8 Ember Caverns (rising lava), 9 Umbral Keep (everything, two gates, the Oni Shogun).
Stone lanterns are checkpoints. The game saves after every boss.

## Building and testing
Needs pasmo and Python 3 (`pip install z80 pillow`).
- `python3 tools/build.py` writes `build/ONIBLADE.8xp` and `build/ONISTn.8xv`.
- `python3 tools/autoplay.py N [--gif] [--honest]` plays stage N in the bundled emulator with a scripted player.
- `python3 tools/test_chain.py N` clears stage N and checks the save, the next stage (or the ending) and continuing from the save.

Stage maps live in `tools/stageN.py`; tile art in `tools/tiles.py`, sprites in `tools/sprites.py`.

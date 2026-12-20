# Blade of the Nine Oni (TI-84 Plus / Silver Edition)

Original top-down samurai action adventure in Z80 assembly. Jenkin, a wandering samurai, hunts nine oni lords to win back the stolen shrine bells. All nine stages are playable, each ending in a boss.

| | | |
|:-:|:-:|:-:|
| ![Stage 1](build/stage1.gif)<br>1 Mossy Glade | ![Stage 2](build/stage2.gif)<br>2 Sunken Mire | ![Stage 3](build/stage3.gif)<br>3 Ashen Hills |
| ![Stage 4](build/stage4.gif)<br>4 Frost Hollow | ![Stage 5](build/stage5.gif)<br>5 Clockworks | ![Stage 6](build/stage6.gif)<br>6 Whispering Library |
| ![Stage 7](build/stage7.gif)<br>7 Storm Spire | ![Stage 8](build/stage8.gif)<br>8 Ember Caverns | ![Stage 9](build/stage9.gif)<br>9 Umbral Keep |

Each GIF is a full run of the stage, boss included, played by the scripted test player in the bundled emulator.

## Files to send
- `ONIBLADE.8xp`: the game program. Send it to **RAM**.
- `ONIDATA.8xv`: the game's art and text. It can go to **Archive**. (`Asm(` only runs programs up to 8 KB, so this part is loaded when the game starts.)
- `ONIST1.8xv` ... `ONIST9.8xv`: the nine stages. They can go to **Archive** (that is the default and saves RAM).
- The save, `ONISAVE`, is made by the game the first time it runs.

The game needs about 14 KB of free RAM to start (2nd, MEM, 2: Mem Management shows it). Asm( makes a running copy of the program, and the game adds its art and a work file, `ONITMP`; all of it is given back when you quit.

## Install with TI Connect CE
1. Install TI Connect CE (free, education.ti.com) and connect the calculator by USB.
2. Open TI Connect CE, choose the Calculator Explorer view and wait for the calculator to appear.
3. Unzip the download first, then drag `ONIBLADE.8xp`, `ONIDATA.8xv` and all nine `ONISTn.8xv` files onto the calculator. Send the program to RAM; the stage files may go to Archive.
4. On the calculator: 2nd > CATALOG, pick Asm( , then PRGM, pick ONIBLADE, ENTER. The screen shows Asm(prgmONIBLADE). Press ENTER.

Back up your calculator first if it holds things you care about; assembly programs can crash and clear RAM.

## Controls
Arrows walk, 2nd swings the katana, ALPHA throws a shuriken, GRAPH opens the map, ENTER pauses, MODE shows status, CLEAR saves and quits; next time PLAY puts you back on the same spot (inside a shut boss arena it uses the last stone lantern instead).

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
- `python3 tools/build.py` writes `build/ONIBLADE.8xp`, `build/ONIDATA.8xv` and `build/ONISTn.8xv`.
- `python3 tools/autoplay.py N [--gif] [--honest]` plays stage N in the bundled emulator with a scripted player.
- `python3 tools/test_chain.py N` clears stage N and checks the save, the next stage (or the ending) and continuing from the save.

Stage maps live in `tools/stageN.py`; tile art in `tools/tiles.py`, sprites in `tools/sprites.py`.

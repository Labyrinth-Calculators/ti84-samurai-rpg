# Blade of the Nine Oni (TI-84 Plus / Silver Edition, and a color version for the TI-84 Plus C Silver Edition)

Original top-down samurai action adventure in Z80 assembly. Jenkin, a wandering samurai, hunts nine oni lords to win back the stolen shrine bells. All nine stages are playable, each ending in a boss.

| | | |
|:-:|:-:|:-:|
| ![Stage 1](build/stage1.gif)<br>1 Mossy Glade | ![Stage 2](build/stage2.gif)<br>2 Sunken Mire | ![Stage 3](build/stage3.gif)<br>3 Ashen Hills |
| ![Stage 4](build/stage4.gif)<br>4 Frost Hollow | ![Stage 5](build/stage5.gif)<br>5 Clockworks | ![Stage 6](build/stage6.gif)<br>6 Whispering Library |
| ![Stage 7](build/stage7.gif)<br>7 Storm Spire | ![Stage 8](build/stage8.gif)<br>8 Ember Caverns | ![Stage 9](build/stage9.gif)<br>9 Umbral Keep |

Each GIF is a full run of the stage, boss included, played by the scripted test player in the bundled emulator.

**Have a TI-84 Plus C Silver Edition (the color one)? Go to [the color version](#color-version-ti-84-plus-c-silver-edition).** The files just below are for the black and white TI-84 Plus and TI-84 Plus Silver Edition only.

## Color version (TI-84 Plus C Silver Edition)

| | | |
|:-:|:-:|:-:|
| ![Color stage 1](build/color/stage1.gif)<br>1 Mossy Glade | ![Color stage 2](build/color/stage2.gif)<br>2 Sunken Mire | ![Color stage 3](build/color/stage3.gif)<br>3 Ashen Hills |
| ![Color stage 4](build/color/stage4.gif)<br>4 Frost Hollow | ![Color stage 5](build/color/stage5.gif)<br>5 Clockworks | ![Color stage 6](build/color/stage6.gif)<br>6 Whispering Library |
| ![Color stage 7](build/color/stage7.gif)<br>7 Storm Spire | ![Color stage 8](build/color/stage8.gif)<br>8 Ember Caverns | ![Color stage 9](build/color/stage9.gif)<br>9 Umbral Keep |

The same nine stages, rules, controls and upgrades, drawn in color. It runs only on the TI-84 Plus **C Silver Edition**, not on the TI-84 Plus CE and not on the black and white models.

It has been played through in the bundled simulated calculator, which has none of TI's own software in it. **It has not been tried on a real calculator yet**, so back up your calculator before the first run.

Files, all in `build/color/`:
- `ONICOLOR.8xp`: the game program. Send it to **RAM**.
- `ONICDATA.8xv`: art, text and the title picture. Send it to **Archive**; there is not enough RAM for it.
- `ONICST1.8xv` ... `ONICST9.8xv`: the nine stages. Send them to **Archive** too.
- The save, `ONICSAVE`, is made by the game. Keep it in RAM.

Install it like the black and white version (below), with TI Connect CE or TI Connect. Then on the calculator: 2nd > CATALOG, pick Asm( , then PRGM, pick ONICOLOR, ENTER, ENTER.

The game needs about 11 KB of free RAM once `ONICOLOR` is on the calculator. If it says NEED MORE FREE RAM, archive or delete some programs. It uses the memory of the graph screen and of the last statistics results while it runs, so those are cleared.

## Files to send (black and white version)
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
Needs pasmo and Python 3 (`pip install z80 pillow numpy`).
- `python3 tools/build.py` writes `build/ONIBLADE.8xp`, `build/ONIDATA.8xv` and `build/ONISTn.8xv`.
- `python3 tools/build_color.py` writes the color version to `build/color/`.
- `python3 tools/build_handheld.py` packs the color version for the handheld console; see [handheld/README.md](handheld/README.md).
- `python3 tools/autoplay.py N [--gif] [--honest] [--color]` plays stage N in the bundled emulator with a scripted player.
- `python3 tools/test_chain.py N` clears stage N and checks the save, the next stage (or the ending) and continuing from the save (`--color` for the color version).

Stage maps live in `tools/stageN.py`; tile art in `tools/tiles.py`, sprites in `tools/sprites.py`. The color version has its own art in `tools/color_art.py` and `tools/color_title.py`; `src/color.asm` is its program, and both versions share the game rules in `src/*.inc`.

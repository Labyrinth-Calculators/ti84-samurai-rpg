# OniBlade on the handheld

Firmware for the OniBlade handheld board (ESP32-S3-WROOM-1-N16, 320x240 ST7789 screen). It runs the color
version of the game, unchanged, in a small emulated TI-84 Plus C Silver Edition. There is no TI software in it.

**It has not run on a real board yet**; none has been built. See "What is tested" below.

## Buttons
| Button | In the game |
|---|---|
| D-pad | walk |
| A | swing the katana, continue |
| B | throw a shuriken |
| X | map |
| Y | status; new game on the title screen |
| START | pause |
| SELECT | save and quit to the title |

The save is kept in the chip's Flash. It is written after every boss, at the start of a stage and on SELECT, so
press SELECT before switching off.

Held while switching on, LEFT turns the picture upside down and X inverts its colors. Both are remembered. The
screen's datasheet doesn't say which way it is mounted, so the first board may need one of them, once.

## Files
- `src/z80.cpp`: the processor. `src/calc.cpp`: the calculator around it (memory, keypad, timer, LCD, OS calls).
- `src/main.cpp`: the board (screen, buttons, save). `src/pins.h`: its connections, from the Cuprio schematic.
- `src/game_files.h`: the game. Made by `python3 tools/build_handheld.py` from `build/color`; run it after
  `tools/build_color.py`.
- `bench/`: speed test with recorded games.

## Build and flash
With [PlatformIO](https://platformio.org), in this folder: `pio run -t upload`, with the board on USB-C.
If the board isn't found, hold BOOT, tap RESET, let go of BOOT and try again.

The same code is on the board's Cuprio page, under Firmware, where it can be read, run on a simulated board and
flashed. It is a copy: after a change here, paste the changed files there, and replace its `src/game_files.h`
with the one from `python3 tools/build_handheld.py --packed FILE`.

## What is tested
- `python3 handheld/test/test_z80.py`: every instruction against the `z80` Python package, on random values.
- `python3 handheld/test/test_game.py`: whole stages on this emulator and on the calculator one
  (`tools/emu_color.py`) side by side; picture and game memory must be equal after every frame. Needs
  `tools/build_color.py` to have run.
- `pio run -e bench -t upload` times recorded games on any ESP32-S3. In QEMU (`-e bench_qemu`, `-icount shift=2`)
  it counts the chip's instructions instead; that isn't a cycle count.
- On the board's Cuprio page the firmware runs on a simulated ESP32-S3 wired like the board: title, new game,
  walking, throwing, map, saving and going on from the save.

## Speed
The game wants a new frame every 47 ms. Three recorded games (stages 1, 7 and 9, 5,847 frames) in QEMU, at one
clock cycle per instruction, the best a 240 MHz chip could do: 3 to 5 ms a frame on average, about 25 ms (and 12 ms to send the
picture) when the room changes, and 104 ms for the title picture. A real chip needs more cycles; how many isn't
measured. Even at three per instruction the average frame (9 to 14 ms) would fit and beat the calculator's (13 to
21 ms in `tools/emu_color.py`); a room change would then take about 90 ms, a short hitch.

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
- `../library.json` lets the board's Cuprio project fetch this firmware from GitHub.

## Build and flash
With [PlatformIO](https://platformio.org), in this folder: `pio run -t upload`, with the board on USB-C.
If the board isn't found, hold BOOT, tap RESET, let go of BOOT and try again.

## What is tested
- `python3 handheld/test/test_z80.py`: every instruction against the `z80` Python package, on random values.
- `python3 handheld/test/test_game.py`: whole stages on this emulator and on the calculator one
  (`tools/emu_color.py`) side by side; picture and game memory must be equal after every frame. Needs
  `tools/build_color.py` to have run.
- `pio run -e bench -t upload` times recorded games on any ESP32-S3. In QEMU (`-e bench_qemu`, `-icount shift=2`)
  it counts the chip's instructions instead; that isn't a cycle count.

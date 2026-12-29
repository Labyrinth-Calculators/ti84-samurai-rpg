// The parts of a TI-84 Plus C Silver Edition that OniBlade uses: memory, Flash
// pages, keypad, crystal timer, the color LCD's window registers and ten OS
// calls. It holds none of TI's software. tools/emu_color.py is the same
// machine in Python; handheld/test checks the two against each other.
#pragma once
#include "z80.h"

enum { LCD_W = 320, LCD_H = 240, BAND = 8, BANDS = LCD_H / BAND, SAVE_SIZE = 40 };

// buttons, as bits for calc_keys
enum {
  KEY_DOWN = 1, KEY_LEFT = 2, KEY_RIGHT = 4, KEY_UP = 8, KEY_2ND = 16, KEY_ALPHA = 32,
  KEY_GRAPH = 64, KEY_MODE = 128, KEY_ENTER = 256, KEY_CLEAR = 512
};

struct Calc {
  Z80 cpu;
  uint8_t ram[0x8000];
  uint16_t screen[LCD_W * LCD_H];     // RRRRRGGGGGGBBBBB
  // columns of each band of 8 rows drawn since calc_drawn_reset (x0 > x1: none)
  int16_t dirty0[BANDS], dirty1[BANDS];
  char message[32];                   // text the game left for the home screen
};

// put the game in memory, ready to run; save = SAVE_SIZE bytes or null.
// seed: starts the game's random numbers (a real calculator's R register)
void calc_start(Calc &c, const uint8_t *save, uint8_t seed);
// the save file as the game last wrote it, or null
const uint8_t *calc_save(const Calc &c);
void calc_drawn_reset(Calc &c);

// ---- given by whoever runs the machine
uint32_t calc_keys(Calc &c);           // the buttons held down now
void calc_timer_start(Calc &c, uint32_t microseconds);
void calc_timer_wait(Calc &c);         // the game has nothing to do until it runs out

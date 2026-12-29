#include "calc.h"
#include "game_files.h"
#include <stddef.h>
#include <string.h>

#ifdef ESP_PLATFORM
#include <esp_attr.h>
#define FAST IRAM_ATTR
#else
#define FAST
#endif

enum { USERMEM = 0xA60B, OP1 = 0x84AE, FLAGS = 0x8B26, STACK = 0xFFF0, RAM_TOP = 0xFD9E - 600, VARS = 4 };

static struct Var { char name[9]; uint16_t addr, size; } vars[VARS];   // files in RAM
static uint16_t ram_ptr;

static uint8_t port6, port0e, keymask;
// the LCD: chosen register, its first byte, and where the next pixel goes
static uint8_t lcd_reg;
static uint16_t win_x0, win_x1, win_y0, win_y1, cur_x, cur_y;
LcdPort lcd_port;

static inline Calc &calc(Z80 &z) { return *(Calc *)((char *)&z - offsetof(Calc, cpu)); }

void calc_drawn_reset(Calc &c) {
  for (int i = 0; i < BANDS; i++) { c.dirty0[i] = LCD_W; c.dirty1[i] = -1; }
}

static void set_page(Z80 &z) {
  int page = ((port6 & 0x7F) | (port0e & 1) << 7) - GAME_FLASH_PAGE;
  z.bank = game_flash + 0x4000 * (page >= 0 && page < GAME_FLASH_PAGES ? page : 0);
}

// ---- files
static Var *find_ram(const char *name) {
  for (Var &v : vars) if (v.addr && !strcmp(v.name, name)) return &v;
  return nullptr;
}
static uint16_t create(Calc &c, const char *name, uint16_t size) {
  for (Var &v : vars) if (!v.addr) {
    if (ram_ptr + size + 2 >= RAM_TOP) break;
    strncpy(v.name, name, 8);
    v.name[8] = 0;
    v.addr = ram_ptr;
    v.size = size;
    uint8_t *p = c.ram + (ram_ptr & 0x7FFF);
    p[0] = size;
    p[1] = size >> 8;
    memset(p + 2, 0, size);
    ram_ptr += size + 2;
    return v.addr;
  }
  return 0;
}
const uint8_t *calc_save(const Calc &c) {
  Var *v = find_ram("ONICSAVE");
  return v ? c.ram + ((v->addr + 2) & 0x7FFF) : nullptr;
}

void calc_start(Calc &c, const uint8_t *save, uint8_t seed) {
  z80_init();
  memset(&c.cpu, 0, sizeof c.cpu);
  memset(c.ram, 0xA5, sizeof c.ram);         // nothing may count on zeros
  memset(c.screen, 0, sizeof c.screen);
  memset(vars, 0, sizeof vars);
  c.message[0] = 0;
  calc_drawn_reset(c);
  port6 = port0e = 0;
  keymask = 0xFF;
  lcd_reg = 0;
  lcd_port = {};
  win_x0 = win_y0 = cur_x = cur_y = 0;
  win_x1 = LCD_W - 1;
  win_y1 = LCD_H - 1;
  Z80 &z = c.cpu;
  z.ram = c.ram;
  set_page(z);
  // user RAM: the running copy of the program, the program itself, the files
  ram_ptr = USERMEM + 2 * sizeof game_program + 20;
  if (save) memcpy(c.ram + ((create(c, "ONICSAVE", SAVE_SIZE) + 2) & 0x7FFF), save, SAVE_SIZE);
  memcpy(c.ram + ((USERMEM - 2) & 0x7FFF), game_program, sizeof game_program);
  c.ram[STACK & 0x7FFF] = Z80_EXIT & 0xFF;
  c.ram[(STACK + 1) & 0x7FFF] = Z80_EXIT >> 8;
  z.sp = STACK;
  z.iy.w = FLAGS;
  z.pc = USERMEM;
  z.r = seed;
}

void os_call(Z80 &z, uint16_t id) {
  Calc &c = calc(z);
  char name[9];
  memcpy(name, c.ram + ((OP1 + 1) & 0x7FFF), 8);
  name[8] = 0;
  switch (id) {
    case 0x42E8: {                                  // _ChkFindSym
      z.af.b.l |= 1;                                // carry: not there
      if (Var *v = find_ram(name)) {
        z.de.w = v->addr;
        z.bc.b.h = 0;
      } else {
        const GameFile *f = nullptr;
        for (const GameFile &g : game_file_list) if (!strcmp(g.name, name)) f = &g;
        if (!f) return;
        z.de.w = f->addr;
        z.bc.b.h = f->page;
      }
      z.hl.w = 0xFE00;
      z.af.b.l &= ~1;
      return;
    }
    case 0x4E4F:                                    // _CreateAppVar
      z.de.w = create(c, name, z.hl.w);
      z.hl.w = 0xFE00;
      if (!z.de.w) { z.bad = 0xEF0000 | id; z.stop = true; }
      return;
    case 0x4FAB:                                    // _DelVarArc
      for (Var &v : vars) if (v.addr == z.de.w) v.addr = 0;
      return;
    case 0x42DC: z.hl.w = RAM_TOP - ram_ptr; return;  // _MemChk
    case 0x4501: {                                  // _PutS
      unsigned i = 0;
      for (uint16_t a = z.hl.w; i < sizeof c.message - 1 && (a & 0x8000) && c.ram[a & 0x7FFF]; a++)
        c.message[i++] = c.ram[a & 0x7FFF];
      c.message[i] = 0;
      return;
    }
    // _ClrScrnFull, _HomeUp, _NewLine, _DrawStatusBar, _DelRes: nothing to show
    case 0x453D: case 0x454F: case 0x4525: case 0x54F4: case 0x4A0B: return;
  }
  z.bad = 0xEF0000 | id;
  z.stop = true;
}

// ---- keypad: a group of keys is chosen by a 0 bit, a key held reads as 0
static uint8_t keypad(Calc &c) {
  uint32_t k = calc_keys(c);
  uint8_t v = 0;
  if (!(keymask & 0x01)) v |= k & 15;
  if (!(keymask & 0x02)) v |= (k & KEY_ENTER ? 0x01 : 0) | (k & KEY_CLEAR ? 0x40 : 0);
  if (!(keymask & 0x20)) v |= k & KEY_ALPHA ? 0x80 : 0;
  if (!(keymask & 0x40)) v |= (k & KEY_2ND ? 0x20 : 0) | (k & KEY_MODE ? 0x40 : 0) | (k & KEY_GRAPH ? 0x01 : 0);
  return ~v;
}

uint8_t port_in(Z80 &z, uint8_t port) {
  switch (port) {
    case 0x01: return keypad(calc(z));
    case 0x04: calc_timer_wait(calc(z)); return 32;   // "the timer ran out"
    case 0x06: return port6;
    case 0x0E: return port0e;
  }
  z.bad = 0xDB00 | port;
  z.stop = true;
  return 0xFF;
}

void lcd_slow(Z80 &, uint16_t v) {
  switch (lcd_reg) {
    case 0x20: cur_y = v < LCD_H ? v : 0; break;
    case 0x21: cur_x = v < LCD_W ? v : 0; break;
    case 0x50: win_y0 = v < LCD_H ? v : 0; break;
    case 0x51: win_y1 = v < LCD_H ? v : LCD_H - 1; break;
    case 0x52: win_x0 = v < LCD_W ? v : 0; break;
    case 0x53: win_x1 = v < LCD_W ? v : LCD_W - 1; break;
  }
}

// the window is about to be filled: all of it counts as drawn
static void lcd_begin(Calc &c) {
  if (win_x0 > win_x1) win_x0 = win_x1;                   // never outside the screen
  if (win_y0 > win_y1) win_y0 = win_y1;
  if (cur_x < win_x0 || cur_x > win_x1) cur_x = win_x0;
  if (cur_y < win_y0 || cur_y > win_y1) cur_y = win_y0;
  lcd_port.cur = c.screen + cur_y * LCD_W + cur_x;
  lcd_port.row_end = c.screen + cur_y * LCD_W + win_x1 + 1;
  for (int b = win_y0 / BAND; b <= win_y1 / BAND && b < BANDS; b++) {
    if (win_x0 < c.dirty0[b]) c.dirty0[b] = win_x0;
    if (win_x1 > c.dirty1[b]) c.dirty1[b] = win_x1;
  }
}

void FAST lcd_next_row(Z80 &z) {
  cur_y = cur_y >= win_y1 ? win_y0 : cur_y + 1;
  lcd_port.cur = calc(z).screen + cur_y * LCD_W + win_x0;
  lcd_port.row_end = lcd_port.cur + (win_x1 - win_x0 + 1);
}

void FAST port_out(Z80 &z, uint8_t port, uint8_t v) {
  if (port == 0x11) return lcd_data(z, v);
  switch (port) {
    case 0x10:                                        // sent as two bytes, 0 first
      lcd_reg = v;
      lcd_port.half = false;
      lcd_port.cur = nullptr;
      if (v == 0x22) lcd_begin(calc(z));
      return;
    case 0x01: keymask = v; return;
    case 0x06: port6 = v; set_page(z); return;
    case 0x0E: port0e = v; set_page(z); return;
    case 0x20: case 0x30: case 0x31: return;          // CPU speed; the timer's rate
    case 0x32: calc_timer_start(calc(z), v * 33u * 1000000u / 32768u); return;
  }
  z.bad = 0xD300 | port;
  z.stop = true;
}

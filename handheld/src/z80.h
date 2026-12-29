// A small Z80 for the OniBlade handheld. Plain C++: the same file runs on the
// ESP32-S3 and, for the tests, on a computer (built as a library).
//
// It knows every documented instruction except the ones a TI-84 game has no
// use for (block I/O, interrupts, RLD/RRD); meeting one of those stops it with
// `bad` set. It doesn't count clock cycles: the game times itself with the
// calculator's crystal timer, so it only has to be fast enough.
#pragma once
#include <stdint.h>

union Z80Pair {
  uint16_t w;
  struct { uint8_t l, h; } b;  // both the ESP32 and PCs are little endian
};

struct Z80 {
  Z80Pair af, bc, de, hl, ix, iy, af2, bc2, de2, hl2;
  uint16_t sp, pc;
  uint8_t r;          // what LD A,R gives; it doesn't count
  bool stop;          // set by a callback, a bad instruction or the end
  bool exited;        // the program returned to the "OS"
  uint32_t bad;       // the instruction it didn't know (0 = none)
  uint8_t *ram;       // 32 KB, $8000-$FFFF
  const uint8_t *bank;  // 16 KB of Flash, seen at $4000-$7FFF
};

static const uint16_t Z80_EXIT = 0x0100;  // the return address of the program

void z80_init();
void z80_run(Z80 &z);             // until z.stop
void z80_step(Z80 &z);            // one instruction (tests)

// The LCD's data port gets half a million bytes when a screen is drawn, so the
// Z80 stores pixels itself; everything else about the LCD is in calc.cpp.
struct LcdPort {
  uint16_t *cur, *row_end;  // where the next pixel goes; null while a register is being set
  uint8_t hi;               // the first byte of the pair
  bool half;                // it has come
};
extern LcdPort lcd_port;
void lcd_slow(Z80 &z, uint16_t v);     // a register's value
void lcd_next_row(Z80 &z);

static inline __attribute__((always_inline)) void lcd_data(Z80 &z, uint8_t v) {
  LcdPort &p = lcd_port;
  if (!p.half) {
    p.hi = v;
    p.half = true;
    return;
  }
  p.half = false;
  const uint16_t w = p.hi << 8 | v;
  if (!p.cur) return lcd_slow(z, w);
  *p.cur++ = w;
  if (p.cur == p.row_end) lcd_next_row(z);
}

// the machine around it (calc.cpp)
uint8_t port_in(Z80 &z, uint8_t port);
void port_out(Z80 &z, uint8_t port, uint8_t v);
void os_call(Z80 &z, uint16_t id);

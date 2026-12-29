// The handheld's emulator as a library for the Python tests (see core.py).
#include "../src/calc.h"
#include <stdlib.h>
#include <string.h>

static uint32_t (*keys_cb)();
static uint32_t timers, waits;
uint32_t calc_keys(Calc &) { return keys_cb ? keys_cb() : 0; }
void calc_timer_start(Calc &, uint32_t) { timers++; }
void calc_timer_wait(Calc &) { waits++; }

struct Regs { uint16_t af, bc, de, hl, ix, iy, af2, bc2, de2, hl2, sp, pc; uint32_t bad; };

extern "C" {
Calc *hh_new() { return (Calc *)calloc(1, sizeof(Calc)); }
void hh_free(Calc *c) { free(c); }
void hh_start(Calc *c, const uint8_t *save, uint8_t seed) { calc_start(*c, save, seed); }
void hh_keys(uint32_t (*cb)()) { keys_cb = cb; }
uint8_t *hh_ram(Calc *c) { return c->ram; }
uint16_t *hh_screen(Calc *c) { return c->screen; }
int16_t *hh_dirty0(Calc *c) { return c->dirty0; }
int16_t *hh_dirty1(Calc *c) { return c->dirty1; }
void hh_drawn_reset(Calc *c) { calc_drawn_reset(*c); }
const uint8_t *hh_save(Calc *c) { return calc_save(*c); }
const char *hh_message(Calc *c) { return c->message; }
int hh_exited(Calc *c) { return c->cpu.exited; }
uint32_t hh_bad(Calc *c) { return c->cpu.bad; }
uint16_t hh_pc(Calc *c) { return c->cpu.pc; }
uint32_t hh_timers() { return timers; }
// run at least one instruction, until pc is one of the addresses; gives the
// number of instructions, or 0 if it stopped or took more than limit
uint64_t hh_until(Calc *c, const uint16_t *at, int n, uint64_t limit) {
  static uint8_t mark[65536];
  for (int i = 0; i < n; i++) mark[at[i]] = 1;
  uint64_t k = 0;
  bool found = false;
  while (!c->cpu.stop && k < limit && !found) {
    z80_step(c->cpu);
    k++;
    found = mark[c->cpu.pc];
  }
  for (int i = 0; i < n; i++) mark[at[i]] = 0;
  return found ? k : 0;
}
void hh_set(Calc *c, const Regs *r) {
  z80_init();
  Z80 &z = c->cpu;
  z.ram = c->ram;
  z.af.w = r->af; z.bc.w = r->bc; z.de.w = r->de; z.hl.w = r->hl; z.ix.w = r->ix; z.iy.w = r->iy;
  z.af2.w = r->af2; z.bc2.w = r->bc2; z.de2.w = r->de2; z.hl2.w = r->hl2;
  z.sp = r->sp; z.pc = r->pc; z.bad = 0; z.stop = z.exited = false;
}
void hh_step(Calc *c, Regs *r) {
  Z80 &z = c->cpu;
  z80_step(z);
  *r = {z.af.w, z.bc.w, z.de.w, z.hl.w, z.ix.w, z.iy.w, z.af2.w, z.bc2.w, z.de2.w, z.hl2.w, z.sp, z.pc, z.bad};
}
}

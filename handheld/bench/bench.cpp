// Speed test: whole recorded games (keys.h) on the real emulator, timed on the
// chip. It needs no screen and no buttons, so any ESP32-S3 will do, or QEMU.
//   pio run -e bench -t upload     then open the serial monitor
#include <Arduino.h>
#include "../src/calc.h"
#include "keys.h"

static const uint32_t FRAME_US = 47 * 33 * 1000000u / 32768, LCD_MHZ = 40;
#ifndef LIST
#define LIST 0              // print each frame that takes longer than this many us
#endif
static Calc calc;
static const Game *game;
static unsigned at, left;
static uint32_t from, frames, late, emu_max, lcd_max, both_max, slow[4];
static uint64_t emu_sum, lcd_sum;

uint32_t calc_keys(Calc &c) {
  if (!left) {
    if (++at >= game->n) { c.cpu.stop = true; return 0; }
    left = game->keys[at][0];
  }
  left--;
  return game->keys[at][1];
}

void calc_timer_start(Calc &, uint32_t) { from = micros(); }

void calc_timer_wait(Calc &) {
  const uint32_t us = micros() - from;
  uint32_t pixels = 0;
  for (int b = 0; b < BANDS; b++) if (calc.dirty0[b] <= calc.dirty1[b]) pixels += (calc.dirty1[b] - calc.dirty0[b] + 1) * BAND;
  calc_drawn_reset(calc);
  const uint32_t lcd = pixels * 16 / LCD_MHZ, both = us + lcd;      // at the full speed of the wire
  frames++;
  emu_sum += us;
  lcd_sum += lcd;
  if (us > emu_max) emu_max = us;
  if (lcd > lcd_max) lcd_max = lcd;
  if (both > both_max) both_max = both;
  if (both > FRAME_US) late++;
  for (int i = 0; i < 4; i++) if (us > 5000u << i) slow[i]++;
  if (LIST && us > LIST) Serial.printf("  frame %u: game %u lcd %u\n", (unsigned)frames, (unsigned)us, (unsigned)lcd);
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.printf("cpu %u MHz\n", (unsigned)getCpuFrequencyMhz());
  for (const Game &g : games) {
    game = &g;
    at = 0;
    left = g.keys[0][0];
    frames = late = emu_max = lcd_max = both_max = 0;
    emu_sum = lcd_sum = 0;
    memset(slow, 0, sizeof slow);
    calc_start(calc, g.save, g.seed);
    from = micros();
    z80_run(calc.cpu);
    Serial.printf("stage %d: %u frames, bad %06X | game avg %u max %u us | lcd avg %u max %u us | both max %u of %u us, "
                  "late %u | game over 5/10/20/40 ms: %u %u %u %u\n", g.stage, (unsigned)frames, (unsigned)calc.cpu.bad,
                  (unsigned)(emu_sum / frames), (unsigned)emu_max, (unsigned)(lcd_sum / frames), (unsigned)lcd_max,
                  (unsigned)both_max, (unsigned)FRAME_US, (unsigned)late, (unsigned)slow[0], (unsigned)slow[1],
                  (unsigned)slow[2], (unsigned)slow[3]);
  }
  Serial.println("done");
}
void loop() { delay(1000); }

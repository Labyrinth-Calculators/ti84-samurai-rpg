// OniBlade Handheld: runs the TI-84 Plus C Silver Edition version of Blade of
// the Nine Oni on the ESP32-S3, in a small emulated calculator (calc.cpp).
//
// The game waits 47 ms between frames. That wait is where this program does its
// own work: it sends what changed to the LCD, stores the save, then sleeps.
//
// Held while switching on:  LEFT turns the picture upside down, X inverts the
// colors. Both are remembered. (The LCD module's datasheet doesn't settle them.)
// Typing `s` on the USB serial port prints how long the frames take.
#include <Arduino.h>
#include <Preferences.h>
#include <SPI.h>
#include <esp_random.h>
#include "calc.h"
#include "pins.h"

static const uint32_t LCD_HZ = 40000000;
static const uint32_t FRAME_US = 47 * 33 * 1000000u / 32768;   // the game's own frame time
static const uint32_t STATS_EVERY = 100;                       // frames

static Calc calc;                       // 32 KB of RAM and a 150 KB picture
static Preferences store;
static uint8_t saved[SAVE_SIZE];
static bool have_save, flipped, inverted, lit;

// ---------------------------------------------------------------- the LCD
static void lcd_cmd(uint8_t cmd, const uint8_t *data = nullptr, int n = 0) {
  digitalWrite(PIN_LCD_CS, LOW);
  digitalWrite(PIN_LCD_DC, LOW);
  SPI.write(cmd);
  digitalWrite(PIN_LCD_DC, HIGH);
  if (n) SPI.writeBytes(data, n);
  digitalWrite(PIN_LCD_CS, HIGH);
}

static void lcd_window(int x0, int y0, int x1, int y1) {
  const uint8_t col[4] = {(uint8_t)(x0 >> 8), (uint8_t)x0, (uint8_t)(x1 >> 8), (uint8_t)x1};
  const uint8_t row[4] = {(uint8_t)(y0 >> 8), (uint8_t)y0, (uint8_t)(y1 >> 8), (uint8_t)y1};
  lcd_cmd(0x2A, col, 4);
  lcd_cmd(0x2B, row, 4);
}

static void lcd_begin() {
  SPI.beginTransaction(SPISettings(LCD_HZ, MSBFIRST, SPI_MODE0));
  lcd_cmd(0x01);                        // software reset
  delay(150);
  lcd_cmd(0x11);                        // out of sleep
  delay(120);
  const uint8_t rgb565 = 0x55;
  lcd_cmd(0x3A, &rgb565, 1);
  const uint8_t landscape = flipped ? 0xA0 : 0x60;
  lcd_cmd(0x36, &landscape, 1);
  lcd_cmd(inverted ? 0x21 : 0x20);
  lcd_cmd(0x13);                        // normal mode
  lcd_cmd(0x29);                        // display on
}

// send what the game drew since the last time. Bands of 8 rows with the same
// columns go out together
static void lcd_send() {
  for (int b = 0; b < BANDS;) {
    const int x0 = calc.dirty0[b], x1 = calc.dirty1[b];
    if (x0 > x1) { b++; continue; }
    int e = b + 1;
    while (e < BANDS && calc.dirty0[e] == x0 && calc.dirty1[e] == x1) e++;
    lcd_window(x0, b * BAND, x1, e * BAND - 1);
    digitalWrite(PIN_LCD_CS, LOW);
    digitalWrite(PIN_LCD_DC, LOW);
    SPI.write(0x2C);
    digitalWrite(PIN_LCD_DC, HIGH);
    for (int y = b * BAND; y < e * BAND; y++) SPI.writePixels(calc.screen + y * LCD_W + x0, (x1 - x0 + 1) * 2);
    digitalWrite(PIN_LCD_CS, HIGH);
    b = e;
  }
  calc_drawn_reset(calc);
  if (!lit) {                           // no light before the first picture
    lit = true;
    digitalWrite(PIN_LCD_BL_N, LOW);
  }
}

// ---------------------------------------------------------------- the save
static void save_check() {
  const uint8_t *now = calc_save(calc);
  if (!now || !now[0] || (have_save && !memcmp(now, saved, SAVE_SIZE))) return;   // byte 0: a game was begun
  memcpy(saved, now, SAVE_SIZE);
  have_save = store.putBytes("save", saved, SAVE_SIZE) == SAVE_SIZE;
  Serial.println(have_save ? "saved" : "SAVING FAILED");
}

// ---------------------------------------------------------------- the calculator's outside
static const struct { uint8_t pin; uint16_t key; } BUTTONS[] = {
  {PIN_BTN_UP, KEY_UP}, {PIN_BTN_DOWN, KEY_DOWN}, {PIN_BTN_LEFT, KEY_LEFT}, {PIN_BTN_RIGHT, KEY_RIGHT},
  {PIN_BTN_A, KEY_2ND}, {PIN_BTN_B, KEY_ALPHA}, {PIN_BTN_X, KEY_GRAPH}, {PIN_BTN_Y, KEY_MODE},
  {PIN_BTN_START, KEY_ENTER}, {PIN_BTN_SELECT, KEY_CLEAR},
};

uint32_t calc_keys(Calc &) {
  uint32_t k = 0;
  for (auto &b : BUTTONS) if (digitalRead(b.pin) == LOW) k |= b.key;
  return k;
}

static uint32_t timer_from, timer_long;       // when the frame's time began, and how long it is
static uint32_t frames, late, emu_sum, emu_max, lcd_sum, lcd_max;

static void stats_print() {
  Serial.printf("frames %u late %u | game avg %u max %u us | lcd avg %u max %u us | of %u us\n", (unsigned)frames,
                (unsigned)late, (unsigned)(emu_sum / frames), (unsigned)emu_max, (unsigned)(lcd_sum / frames),
                (unsigned)lcd_max, (unsigned)FRAME_US);
  frames = late = emu_sum = emu_max = lcd_sum = lcd_max = 0;
}

void calc_timer_start(Calc &, uint32_t us) {
  timer_from = micros();
  timer_long = us;
}

void calc_timer_wait(Calc &) {
  static bool talk = false;
  const uint32_t t0 = micros();
  lcd_send();
  const uint32_t t1 = micros();
  save_check();
  const uint32_t game = t0 - timer_from, lcd = t1 - t0;
  frames++;
  emu_sum += game;
  lcd_sum += lcd;
  if (game > emu_max) emu_max = game;
  if (lcd > lcd_max) lcd_max = lcd;
  if (t1 - timer_from > timer_long) late++;
  while (Serial.available()) talk |= Serial.read() == 's';
  if (talk && frames >= STATS_EVERY) stats_print();
  // sleep off the rest; delay() lets the chip idle
  uint32_t gone = micros() - timer_from;
  if (gone + 1500 < timer_long) delay((timer_long - gone) / 1000);
  while (micros() - timer_from < timer_long) {}
}

// ---------------------------------------------------------------- start
static void board_begin() {
  digitalWrite(PIN_LCD_BL_N, HIGH);     // no light yet
  pinMode(PIN_LCD_BL_N, OUTPUT);
  for (auto &b : BUTTONS) pinMode(b.pin, INPUT_PULLUP);
  digitalWrite(PIN_LCD_CS, HIGH);
  pinMode(PIN_LCD_CS, OUTPUT);
  pinMode(PIN_LCD_DC, OUTPUT);
  pinMode(PIN_LCD_RST, OUTPUT);
  digitalWrite(PIN_LCD_RST, LOW);
  delay(5);
  digitalWrite(PIN_LCD_RST, HIGH);
  delay(120);
  SPI.begin(PIN_LCD_SCK, PIN_LCD_MISO, PIN_LCD_MOSI, -1);
}

void setup() {
  setCpuFrequencyMhz(240);
  Serial.begin(115200);
  board_begin();
  store.begin("oniblade");
  flipped = store.getBool("flip", false);
  inverted = store.getBool("invert", true);
  if (digitalRead(PIN_BTN_LEFT) == LOW) store.putBool("flip", flipped = !flipped);
  if (digitalRead(PIN_BTN_X) == LOW) store.putBool("invert", inverted = !inverted);
  have_save = store.getBytes("save", saved, SAVE_SIZE) == SAVE_SIZE;
  lcd_begin();
  Serial.printf("OniBlade ready, save %s, %u MHz\n", have_save ? "found" : "none", (unsigned)getCpuFrequencyMhz());
}

// one run of the game, from the title to SELECT; then the title again
void loop() {
  calc_start(calc, have_save ? saved : nullptr, esp_random());
  timer_from = micros();
  timer_long = 0;
  z80_run(calc.cpu);
  save_check();
  if (calc.cpu.bad) {                   // never seen in the tests; start again rather than freeze
    Serial.printf("stopped: %06X at %04X\n", (unsigned)calc.cpu.bad, calc.cpu.pc);
    delay(1000);
  }
  if (calc.message[0]) Serial.println(calc.message);
}

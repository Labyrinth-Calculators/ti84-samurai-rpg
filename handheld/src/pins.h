// The handheld board's connections, from its schematic in Cuprio (revision 15).
#pragma once
enum {
  // buttons: they connect the pin to ground
  PIN_BTN_UP = 4, PIN_BTN_DOWN = 5, PIN_BTN_LEFT = 6, PIN_BTN_RIGHT = 7,
  PIN_BTN_A = 15, PIN_BTN_B = 16, PIN_BTN_X = 17, PIN_BTN_Y = 18, PIN_BTN_START = 8, PIN_BTN_SELECT = 9,
  // the ST7789 LCD
  PIN_LCD_CS = 10, PIN_LCD_MOSI = 11, PIN_LCD_SCK = 12, PIN_LCD_MISO = 13, PIN_LCD_DC = 14, PIN_LCD_RST = 21,
  PIN_LCD_BL_N = 47,   // backlight, on when low
};

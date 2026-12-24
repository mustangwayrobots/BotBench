// Joystick: push it to move a dot around the screen

#include <BotBench.h>
#include <U8g2lib.h>

// The screen
U8G2_SH1106_128X64_NONAME_F_HW_I2C screen(U8G2_R0, U8X8_PIN_NONE, BB_SCL, BB_SDA);

// Show a title and up to two lines of text on the screen
void show(const char *title, const String &line1, const String &line2 = "") {
  screen.clearBuffer();
  screen.setFont(u8g2_font_helvB12_tr);
  screen.drawStr(0, 14, title);
  screen.setFont(u8g2_font_6x12_tr);
  screen.drawStr(0, 36, line1.c_str());
  screen.drawStr(0, 54, line2.c_str());
  screen.sendBuffer();
}

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: joystick");
  screen.begin();
}

void loop() {
  // Each direction gives a number from 0 to 4095, with the middle near 2048
  int x = map(analogRead(BB_JOY_X), 0, 4095, 4, 123);
  int y = map(analogRead(BB_JOY_Y), 0, 4095, 4, 59);
  screen.clearBuffer();
  screen.drawFrame(0, 0, 128, 64);
  screen.drawDisc(x, y, 4);
  screen.sendBuffer();
  delay(15);
}

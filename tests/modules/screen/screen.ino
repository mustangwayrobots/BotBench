// Screen: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>
#include <U8g2lib.h>
U8G2_SH1106_128X64_NONAME_F_HW_I2C screen(U8G2_R0, U8X8_PIN_NONE, BB_SCL, BB_SDA);

void setup() {
  Serial.begin(115200);
  screen.begin(); screen.clearBuffer(); screen.setFont(u8g2_font_6x10_tr); screen.drawStr(0, 10, "Hi"); screen.sendBuffer();
}

void loop() {
  delay(5);
}

// Hello: the screen says hello and the board plays two notes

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
  Serial.println("Demo started: hello");
  screen.begin();
  show("Hello!", "I'm your BotBench.", "It works!");
  tone(BB_BUZZER, 880, 120);
  delay(180);
  tone(BB_BUZZER, 1320, 120);
}

void loop() {
}

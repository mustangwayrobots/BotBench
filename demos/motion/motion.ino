// Motion (PIR): beeps when somebody moves in front of the board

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
  Serial.println("Demo started: motion");
  screen.begin();
  pinMode(BB_PIR, INPUT);
  // This sensor needs half a minute to settle after power-up
  for (int s = 30; s > 0; s--) {
    show("Motion (PIR)", "Settling: " + String(s) + " s", "Please hold still");
    delay(1000);
  }
  show("Motion (PIR)", "Nobody moving");
}

void loop() {
  static bool moving = false;
  bool now = digitalRead(BB_PIR) == HIGH;
  if (now != moving) {
    moving = now;
    Serial.println(moving ? "Motion!" : "Quiet again");
    show("Motion (PIR)", moving ? "I saw you move!" : "Nobody moving");
    if (moving) tone(BB_BUZZER, 1500, 150);
  }
  delay(20);
}

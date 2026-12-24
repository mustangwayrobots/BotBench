// Servo: sweeps slowly from side to side (needs MOTOR POWER on)

#include <BotBench.h>
#include <U8g2lib.h>
#include <ESP32Servo.h>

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

Servo servo;

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: servo");
  screen.begin();
  show("Servo", "Dark or still? Turn", "on MOTOR POWER");
  servo.attach(BB_SERVO);
}

void loop() {
  // Go from 30 to 150 degrees and back, one degree at a time
  for (int angle = 30; angle <= 150; angle++) { servo.write(angle); delay(15); }
  delay(500);
  for (int angle = 150; angle >= 30; angle--) { servo.write(angle); delay(15); }
  delay(500);
}

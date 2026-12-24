// DC motor: forward, stop, back, stop (needs MOTOR POWER on)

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

// Speed from -255 (full back) to 255 (full forward). 0 stops.
void drive(int speed) {
  analogWrite(BB_MOTOR_A, speed > 0 ? speed : 0);
  analogWrite(BB_MOTOR_B, speed < 0 ? -speed : 0);
}

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: dc-motor");
  screen.begin();
  show("DC motor", "Dark or still? Turn", "on MOTOR POWER");
  drive(0);
}

void loop() {
  drive(180);
  delay(1500);
  drive(0);
  delay(1000);
  drive(-180);
  delay(1500);
  drive(0);
  delay(1000);
}

// Tilt: a bubble level, tip the board to move the bubble

#include <BotBench.h>
#include <U8g2lib.h>
#include <Wire.h>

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

// Ask the sensor which way is down. 1.0 means the full pull of gravity.
// This talks to the chip directly, so look-alike chips work too.
bool readTilt(float &x, float &y) {
  Wire.beginTransmission(BB_IMU_ADDR);
  Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((int)BB_IMU_ADDR, 4) != 4) return false;
  int16_t raw[2];
  for (int i = 0; i < 2; i++) {
    int high = Wire.read();
    int low = Wire.read();
    raw[i] = (int16_t)((high << 8) | low);
  }
  x = raw[0] / 16384.0;
  y = raw[1] / 16384.0;
  return true;
}

// The sensor starts asleep
void wakeSensor() {
  Wire.beginTransmission(BB_IMU_ADDR);
  Wire.write(0x6B);
  Wire.write(0);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: tilt");
  screen.begin();
  wakeSensor();
}

void loop() {
  float x, y;
  if (!readTilt(x, y)) {
    Serial.println("Tilt sensor not found");
    show("Tilt", "Sensor not found.", "Tell a club helper.");
    delay(1000);
    wakeSensor();
    return;
  }
  screen.clearBuffer();
  screen.drawCircle(64, 32, 10);
  screen.drawDisc(constrain(64 + (int)(x * 60), 5, 122), constrain(32 + (int)(y * 30), 5, 58), 5);
  screen.sendBuffer();
  delay(20);
}

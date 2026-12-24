// Distance: shows how far away your hand is, and beeps faster as it gets closer

#include <BotBench.h>
#include <U8g2lib.h>
#include <Wire.h>
#include <VL53L0X.h>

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

VL53L0X sensor;
bool found = false;

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: distance");
  screen.begin();
  sensor.setTimeout(500);
  found = sensor.init();
  if (found) sensor.startContinuous();
  else { Serial.println("Distance sensor not found"); show("Distance", "Sensor not found.", "Tell a club helper."); }
}

void loop() {
  if (!found) { delay(1000); return; }
  static unsigned long lastBeep = 0;
  int mm = sensor.readRangeContinuousMillimeters();
  bool near = !sensor.timeoutOccurred() && mm < 1200;  // it can see about 120 cm
  show("Distance", near ? String(mm / 10) + " cm" : String("Nothing close"), "Move your hand");
  // The closer your hand, the shorter the wait between beeps
  if (near && millis() - lastBeep > (unsigned long)mm + 60) {
    lastBeep = millis();
    tone(BB_BUZZER, 1000, 40);
  }
}

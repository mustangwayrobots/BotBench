// LED ring: a moving rainbow (needs MOTOR POWER on)

#include <BotBench.h>
#include <U8g2lib.h>
#include <Adafruit_NeoPixel.h>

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

Adafruit_NeoPixel ring(BB_RING_COUNT, BB_RING, NEO_GRB + NEO_KHZ800);

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: led-ring");
  screen.begin();
  show("LED ring", "Dark or still? Turn", "on MOTOR POWER");
  ring.begin();
  ring.setBrightness(40);  // gentle: 40 out of 255
}

void loop() {
  // Shift the rainbow a little each time round
  static uint16_t shift = 0;
  shift += 400;
  for (int i = 0; i < BB_RING_COUNT; i++) {
    ring.setPixelColor(i, ring.ColorHSV(shift + i * 65536L / BB_RING_COUNT));
  }
  ring.show();
  delay(20);
}

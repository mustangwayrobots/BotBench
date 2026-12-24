// hello: the first BotBench S3 project.
// Shows a welcome on the screen, lights the LED ring in a rainbow, and beeps.
// Press Button 1 to beep again. The ring needs the battery and the MOTOR POWER switch on.

#include <BotBench.h>
#include <U8g2lib.h>
#include <Adafruit_NeoPixel.h>

// The screen: 1.3 inch SH1106 on the I2C bus
U8G2_SH1106_128X64_NONAME_F_HW_I2C screen(U8G2_R0, U8X8_PIN_NONE, BB_SCL, BB_SDA);

// The LED ring: 12 colour LEDs
Adafruit_NeoPixel ring(BB_RING_COUNT, BB_RING, NEO_GRB + NEO_KHZ800);

void setup() {
  Serial.begin(115200);
  Serial.println("Hello from BotBench S3!");

  // Button 1 reads LOW when pressed
  pinMode(BB_BTN1, INPUT_PULLUP);

  // Write a welcome on the screen
  screen.begin();
  screen.clearBuffer();
  screen.setFont(u8g2_font_ncenB14_tr);
  screen.drawStr(8, 28, "BotBench");
  screen.setFont(u8g2_font_6x10_tr);
  screen.drawStr(8, 50, "Press Button 1");
  screen.sendBuffer();

  // Light the ring in a rainbow, gently (brightness 40 of 255)
  ring.begin();
  ring.setBrightness(40);
  for (int i = 0; i < BB_RING_COUNT; i++) {
    ring.setPixelColor(i, ring.ColorHSV(i * 65536L / BB_RING_COUNT));
  }

  // Two short beeps
  tone(BB_BUZZER, 880, 120);
  delay(180);
  tone(BB_BUZZER, 1320, 120);
}

void loop() {
  // Send the colors again every half second, so the ring lights up even if
  // MOTOR POWER is switched on after the program starts
  static unsigned long lastRing = 0;
  if (millis() - lastRing > 500) {
    lastRing = millis();
    ring.show();
  }

  if (digitalRead(BB_BTN1) == LOW) {
    Serial.println("Button 1 pressed: beep!");
    tone(BB_BUZZER, 1000, 100);
    delay(250);  // wait so one press makes one beep
  }
}

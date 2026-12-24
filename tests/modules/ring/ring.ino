// LED ring: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>
#include <Adafruit_NeoPixel.h>
Adafruit_NeoPixel ring(BB_RING_COUNT, BB_RING, NEO_GRB + NEO_KHZ800);

void setup() {
  Serial.begin(115200);
  ring.begin(); ring.setBrightness(BB_RING_MAX_BRIGHTNESS); ring.fill(ring.Color(0, 80, 0)); ring.show();
}

void loop() {
  delay(5);
}

// Presence radar: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>

void setup() {
  Serial.begin(115200);
  Serial1.begin(BB_RADAR_BAUD, SERIAL_8N1, BB_RADAR_RX, BB_RADAR_TX);
}

void loop() {
  while (Serial1.available()) Serial.write(Serial1.read());
  delay(5);
}

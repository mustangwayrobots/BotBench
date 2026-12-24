// Distance sensor: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>
#include <Wire.h>
#include <VL53L0X.h>
VL53L0X distance;

void setup() {
  Serial.begin(115200);
  Wire.begin(BB_SDA, BB_SCL); distance.init(); distance.startContinuous();
}

void loop() {
  Serial.println(distance.readRangeContinuousMillimeters());
  delay(5);
}

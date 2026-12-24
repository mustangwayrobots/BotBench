// Tilt sensor: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
Adafruit_MPU6050 tilt;

void setup() {
  Serial.begin(115200);
  Wire.begin(BB_SDA, BB_SCL); tilt.begin(BB_IMU_ADDR, &Wire);
}

void loop() {
  sensors_event_t a, g, t; tilt.getEvent(&a, &g, &t); Serial.println(a.acceleration.x);
  delay(5);
}

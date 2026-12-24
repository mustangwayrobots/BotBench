// Servo: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>
#include <ESP32Servo.h>
Servo servo;

void setup() {
  Serial.begin(115200);
  servo.attach(BB_SERVO); servo.write(35);
}

void loop() {
  delay(5);
}

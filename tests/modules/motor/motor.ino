// DC motor: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>

void setup() {
  Serial.begin(115200);
  pinMode(BB_MOTOR_A, OUTPUT); pinMode(BB_MOTOR_B, OUTPUT); analogWrite(BB_MOTOR_A, 120); digitalWrite(BB_MOTOR_B, LOW);
}

void loop() {
  delay(5);
}

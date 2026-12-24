// Buttons, joystick, knob, touch pads, motion sensor and buzzer: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>

void setup() {
  Serial.begin(115200);
  for (int p : {BB_BTN1, BB_BTN2, BB_BUMP, BB_KNOB_SW, BB_KNOB_CLK, BB_KNOB_DT}) pinMode(p, INPUT_PULLUP);
  pinMode(BB_PIR, INPUT); tone(BB_BUZZER, 880, 100);
}

void loop() {
  Serial.println(analogRead(BB_JOY_X) + analogRead(BB_JOY_Y) + touchRead(BB_TOUCH1) + touchRead(BB_TOUCH2) + digitalRead(BB_PIR));
  delay(5);
}

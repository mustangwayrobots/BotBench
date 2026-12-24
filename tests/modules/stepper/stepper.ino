// Stepper: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>
#include <AccelStepper.h>
AccelStepper stepper(AccelStepper::HALF4WIRE, BB_STEP_IN1, BB_STEP_IN3, BB_STEP_IN2, BB_STEP_IN4);

void setup() {
  Serial.begin(115200);
  stepper.setMaxSpeed(1000); stepper.setAcceleration(500); stepper.moveTo(BB_STEPS_PER_TURN);
}

void loop() {
  if (!stepper.run()) stepper.disableOutputs();
  delay(5);
}

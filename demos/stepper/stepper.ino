// Stepper: turns once around, waits, and turns back (needs MOTOR POWER on)

#include <BotBench.h>
#include <U8g2lib.h>
#include <AccelStepper.h>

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

// The order IN1, IN3, IN2, IN4 is on purpose: this motor needs it
AccelStepper stepper(AccelStepper::HALF4WIRE, BB_STEP_IN1, BB_STEP_IN3, BB_STEP_IN2, BB_STEP_IN4);

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: stepper");
  screen.begin();
  show("Stepper", "Dark or still? Turn", "on MOTOR POWER");
  stepper.setMaxSpeed(1000);
  stepper.setAcceleration(500);
}

void turnTo(long where) {
  stepper.enableOutputs();
  stepper.runToNewPosition(where);
  stepper.disableOutputs();  // no power while it waits, so it stays cool
  delay(2000);
}

void loop() {
  turnTo(BB_STEPS_PER_TURN);
  turnTo(0);
}

// Robot: the motor runs until your hand is close, then stops and beeps (needs MOTOR POWER on)

#include <BotBench.h>
#include <Wire.h>
#include <U8g2lib.h>
#include <VL53L0X.h>
#include <ESP32Servo.h>
#include <Adafruit_NeoPixel.h>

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

Adafruit_NeoPixel ring(BB_RING_COUNT, BB_RING, NEO_GRB + NEO_KHZ800);
VL53L0X sensor;
Servo servo;

const unsigned long RUN_MS = 30000;   // rest after 30 seconds, so the motor doesn't run all day
unsigned long startedAt = 0;
unsigned long lastServo = 0;
unsigned long lastDraw = 0;
bool found = false;
bool wasBlocked = false;
int angle = 90;
int turn = 1;

// Speed from -255 (full back) to 255 (full forward). 0 stops.
void drive(int speed) {
  analogWrite(BB_MOTOR_A, speed > 0 ? speed : 0);
  analogWrite(BB_MOTOR_B, speed < 0 ? -speed : 0);
}

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: robot");
  drive(0);
  pinMode(BB_BTN1, INPUT_PULLUP);
  screen.begin();
  ring.begin();
  ring.setBrightness(40);
  servo.attach(BB_SERVO);
  sensor.setTimeout(100);
  found = sensor.init();
  if (found) sensor.startContinuous();
  else Serial.println("Distance sensor not found");
  startedAt = millis();
}

void loop() {
  // Button 1 starts another 30 seconds
  if (digitalRead(BB_BTN1) == LOW) startedAt = millis();
  bool resting = millis() - startedAt > RUN_MS;

  // No sensor means stop: a robot must never drive blind
  int mm = found ? sensor.readRangeContinuousMillimeters() : 0;
  if (found && sensor.timeoutOccurred()) found = false;
  bool blocked = !found || mm < 200;
  drive(blocked || resting ? 0 : 180);
  if (blocked && !wasBlocked && !resting) tone(BB_BUZZER, 1500, 100);   // one beep when it stops
  wasBlocked = blocked;

  // The servo looks left and right
  if (!resting && millis() - lastServo >= 20) {
    lastServo = millis();
    angle += turn;
    if (angle >= 130 || angle <= 50) turn = -turn;
    servo.write(angle);
  }

  // Update the screen and the ring 5 times a second
  if (millis() - lastDraw >= 200) {
    lastDraw = millis();
    if (!found) show("Robot", "Distance sensor", "not found. Stopped.");
    else if (resting) show("Robot", "Resting.", "Button 1: go again");
    else show("Robot", blocked ? "Stop! Too close" : "Go", "Dark? MOTOR POWER on");
    ring.fill(resting ? ring.Color(0, 0, 255) : blocked ? ring.Color(255, 0, 0) : ring.Color(0, 255, 0));
    ring.show();
  }
}

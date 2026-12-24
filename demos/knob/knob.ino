// Knob: turn it to change the number, push it to go back to zero

#include <BotBench.h>
#include <U8g2lib.h>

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

// The knob makes 4 small changes for each click you feel
volatile int changes = 0;
volatile int before = 0;

// Runs by itself each time the knob moves, so no turn is missed while the screen is busy
void IRAM_ATTR knobMoved() {
  static const int8_t step[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};
  int now = digitalRead(BB_KNOB_CLK) * 2 + digitalRead(BB_KNOB_DT);
  changes = changes + step[before * 4 + now];
  before = now;
}

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: knob");
  screen.begin();
  pinMode(BB_KNOB_CLK, INPUT_PULLUP);
  pinMode(BB_KNOB_DT, INPUT_PULLUP);
  pinMode(BB_KNOB_SW, INPUT_PULLUP);
  before = digitalRead(BB_KNOB_CLK) * 2 + digitalRead(BB_KNOB_DT);
  attachInterrupt(digitalPinToInterrupt(BB_KNOB_CLK), knobMoved, CHANGE);
  attachInterrupt(digitalPinToInterrupt(BB_KNOB_DT), knobMoved, CHANGE);
  show("Knob", "Turn me: 0", "Push me for zero");
}

void loop() {
  static int shown = 0;
  if (digitalRead(BB_KNOB_SW) == LOW) changes = 0;
  int number = changes / 4;
  if (number != shown) {
    shown = number;
    Serial.println(number);
    show("Knob", "Turn me: " + String(number), "Push me for zero");
  }
  delay(10);
}

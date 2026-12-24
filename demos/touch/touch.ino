// Touch pads: touch T1 or T2 to play a note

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

// What each pad reads when nobody is touching it
float quiet1, quiet2;

// The average of 20 readings
float average(int pin) {
  uint32_t sum = 0;
  for (int i = 0; i < 20; i++) { sum += touchRead(pin); delay(10); }
  return sum / 20.0;
}

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: touch");
  screen.begin();
  show("Touch pads", "Hands off for", "one second...");
  delay(800);
  quiet1 = average(BB_TOUCH1);
  quiet2 = average(BB_TOUCH2);
  Serial.printf("Not touched: T1 %.0f, T2 %.0f\n", quiet1, quiet2);
  show("Touch pads", "Touch T1 or T2");
}

void loop() {
  static int playing = 0;
  // A finger makes the reading go up by a lot more than 30%
  int now = 0;
  if (touchRead(BB_TOUCH1) > quiet1 * 1.3) now = 1;
  else if (touchRead(BB_TOUCH2) > quiet2 * 1.3) now = 2;
  if (now != playing) {
    playing = now;
    if (now == 0) { noTone(BB_BUZZER); show("Touch pads", "Touch T1 or T2"); }
    else { tone(BB_BUZZER, now == 1 ? 523 : 784); show("Touch pads", now == 1 ? "T1" : "T2"); }
  }
  delay(20);
}

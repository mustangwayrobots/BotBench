// Buttons and sound: each button and the bump switch plays its own note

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

// The three switches, the note each one plays, and whether it was pressed last time
struct Switch { int pin; const char *name; int note; bool wasDown; };
Switch switches[] = {
  { BB_BTN1, "Button 1", 523, false },
  { BB_BTN2, "Button 2", 659, false },
  { BB_BUMP, "Bump switch", 784, false },
};

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: buttons");
  screen.begin();
  // These read LOW when pressed
  for (auto &sw : switches) pinMode(sw.pin, INPUT_PULLUP);
  show("Buttons", "Press Button 1,", "Button 2 or Bump");
}

void loop() {
  for (auto &sw : switches) {
    bool down = digitalRead(sw.pin) == LOW;
    if (down && !sw.wasDown) {
      Serial.println(sw.name);
      tone(BB_BUZZER, sw.note, 150);
      show("Buttons", "You pressed", sw.name);
    }
    sw.wasDown = down;
  }
  delay(20);  // ignores the tiny flicker when a switch closes
}

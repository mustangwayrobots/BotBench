// Buzzer: plays a short tune when you press Button 1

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

// The tune. 0 means silence.
int notes[] = { 523, 587, 659, 698, 784, 0, 784, 1047 };
const int NOTE_COUNT = 8;
int current = -1;               // -1 means not playing
unsigned long nextNoteAt = 0;

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: buzzer");
  pinMode(BB_BTN1, INPUT_PULLUP);
  screen.begin();
  show("Buzzer", "Press Button 1");
}

void loop() {
  // Button 1 starts the tune
  if (current == -1 && digitalRead(BB_BTN1) == LOW) {
    Serial.println("Playing");
    current = 0;
    nextNoteAt = millis();
  }
  // Move to the next note every 180 ms, without stopping the rest of the program
  if (current >= 0 && millis() >= nextNoteAt) {
    if (current == NOTE_COUNT) {
      noTone(BB_BUZZER);
      current = -1;
    } else {
      if (notes[current] > 0) tone(BB_BUZZER, notes[current]);
      else noTone(BB_BUZZER);
      current++;
      nextNoteAt = millis() + 180;
    }
  }
}

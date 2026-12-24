// Load cell: push gently on PRESS HERE and watch the number change

#include <BotBench.h>
#include <U8g2lib.h>
#include <HX711.h>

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

HX711 scale;
bool found = false;

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: load-cell");
  screen.begin();
  scale.begin(BB_LOAD_DT, BB_LOAD_SCK);
  show("Load cell", "Hands off for", "two seconds...");
  found = scale.wait_ready_timeout(2000);
  if (found) scale.tare();  // call this weight zero
  else { Serial.println("Load cell not found"); show("Load cell", "Not found.", "Tell a club helper."); }
}

void loop() {
  if (!found) { delay(1000); return; }
  if (!scale.wait_ready_timeout(1000)) return;
  // The raw number isn't grams yet. The AI can teach it grams with a known weight.
  long push = scale.get_value(3) / 1000;
  Serial.println(push);
  show("Load cell", "Push: " + String(push), "Press gently");
}
